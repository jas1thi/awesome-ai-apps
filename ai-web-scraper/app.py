"""
AI-Powered Web Scraper Agent
Inspired by awesome-llm-apps.

Enter a URL and describe what data you want - the AI intelligently
extracts structured data using GPT-4o.
"""

import json
import os
import sys
import time
from io import StringIO

import markdownify
import pandas as pd
import requests
import streamlit as st
from bs4 import BeautifulSoup
from openai import OpenAI

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from shared_theme import inject_theme, app_header

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

DEFAULT_USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
    "AppleWebKit/537.36 (KHTML, like Gecko) "
    "Chrome/124.0.0.0 Safari/537.36"
)

EXTRACTION_MODES = {
    "Custom Query": "Extract exactly what the user asks for.",
    "Table Extract": "Find and extract all HTML tables on the page. Return each table as an array of row-objects.",
    "List Extract": "Extract all ordered and unordered lists, bullet points, and enumerated items.",
    "Contact Info": "Extract every email address, phone number, and physical address found on the page.",
    "Links & Navigation": "Extract every hyperlink with its anchor text, href URL, and a short description of where it leads.",
    "Full Page Summary": "Provide a comprehensive summary of the entire page content, key topics, and any structured data found.",
}

# ---------------------------------------------------------------------------
# Helpers - Fetching & Parsing
# ---------------------------------------------------------------------------


def fetch_page(url: str, timeout: int = 15, user_agent: str = DEFAULT_USER_AGENT) -> requests.Response:
    """Fetch a URL and return the Response object."""
    headers = {"User-Agent": user_agent, "Accept-Language": "en-US,en;q=0.9"}
    response = requests.get(url, headers=headers, timeout=timeout, allow_redirects=True)
    response.raise_for_status()
    return response


def parse_html(html: str) -> BeautifulSoup:
    """Return a BeautifulSoup tree from raw HTML."""
    return BeautifulSoup(html, "html.parser")


def clean_html(soup: BeautifulSoup) -> str:
    """Strip scripts, styles, and other noise; return the cleaned HTML string."""
    for tag in soup(["script", "style", "noscript", "iframe", "svg", "head"]):
        tag.decompose()
    return str(soup)


def html_to_markdown(html: str) -> str:
    """Convert HTML to readable Markdown text."""
    return markdownify.markdownify(html, strip=["img", "video", "audio"])


def page_metadata(soup: BeautifulSoup, html: str) -> dict:
    """Extract basic page metadata for the preview panel."""
    title_tag = soup.find("title")
    title = title_tag.get_text(strip=True) if title_tag else "(no title)"
    meta_desc = ""
    meta_tag = soup.find("meta", attrs={"name": "description"})
    if meta_tag and meta_tag.get("content"):
        meta_desc = meta_tag["content"]
    text = soup.get_text(separator=" ", strip=True)
    word_count = len(text.split())
    link_count = len(soup.find_all("a", href=True))
    preview = text[:500]
    return {
        "title": title,
        "meta_description": meta_desc,
        "word_count": word_count,
        "link_count": link_count,
        "preview": preview,
    }


# ---------------------------------------------------------------------------
# Helpers - AI Extraction
# ---------------------------------------------------------------------------

SYSTEM_PROMPT = """You are an expert web-scraping assistant. You receive cleaned HTML
(or Markdown) content of a web page and a user instruction describing what data to extract.

Rules:
1. Respond in valid JSON. Always return valid JSON. No markdown fences, no commentary outside JSON.
2. Return an object with two keys:
   - "columns": a list of column-name strings
   - "data": a list of row-arrays, each array matching the columns order
3. If you cannot find the requested data, return {"columns": ["info"], "data": [["No matching data found on this page."]]}
4. Keep values concise but accurate. Prefer raw text over HTML.
5. For Full Page Summary mode, use columns ["section", "content"] and break the summary into logical sections.
"""


def extract_with_ai(
    client: OpenAI,
    page_content: str,
    mode: str,
    custom_query: str,
    model: str = "anthropic/claude-sonnet-4.6",
) -> dict:
    """Send the page content + extraction instructions to the LLM and return parsed JSON."""
    mode_instruction = EXTRACTION_MODES.get(mode, "")
    if mode == "Custom Query":
        user_message = f"{mode_instruction}\n\nUser query: {custom_query}\n\n---PAGE CONTENT---\n{page_content}"
    else:
        user_message = f"{mode_instruction}\n\n---PAGE CONTENT---\n{page_content}"

    # Truncate to ~120k characters to stay within context limits
    max_chars = 120_000
    if len(user_message) > max_chars:
        user_message = user_message[:max_chars] + "\n...[content truncated]"

    response = client.chat.completions.create(
        model=model,
        temperature=0,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_message},
        ],
    )
    raw = response.choices[0].message.content
    return json.loads(raw)


def ai_result_to_dataframe(result: dict) -> pd.DataFrame:
    """Convert the AI JSON result into a pandas DataFrame."""
    columns = result.get("columns", [])
    data = result.get("data", [])
    if not columns or not data:
        return pd.DataFrame({"info": ["No data extracted."]})
    return pd.DataFrame(data, columns=columns)


# ---------------------------------------------------------------------------
# Streamlit UI
# ---------------------------------------------------------------------------

def init_session_state():
    """Initialise session-state keys."""
    defaults = {
        "history": [],          # list of dicts: {url, mode, query, df_json, ts}
        "last_df": None,
        "last_json": None,
        "last_markdown": None,
        "last_metadata": None,
    }
    for k, v in defaults.items():
        if k not in st.session_state:
            st.session_state[k] = v


def sidebar():
    """Render the sidebar and return config values."""
    st.sidebar.title("Settings")

    api_key = st.sidebar.text_input("OpenRouter API Key", type="password", help="Your OpenRouter API key (openrouter.ai)")
    model = st.sidebar.selectbox("Model", ["anthropic/claude-sonnet-4.6", "anthropic/claude-opus-4.6", "openai/gpt-5.4", "openai/gpt-5.4-mini", "google/gemini-3-flash-preview"], index=0)

    st.sidebar.markdown("---")
    st.sidebar.subheader("Scraping Options")
    timeout = st.sidebar.slider("Request Timeout (s)", 5, 60, 15)
    user_agent = st.sidebar.text_input("User-Agent", value=DEFAULT_USER_AGENT)

    st.sidebar.markdown("---")
    st.sidebar.subheader("History")
    if st.session_state.get("history"):
        for i, entry in enumerate(reversed(st.session_state["history"])):
            label = f"{entry['url'][:40]}... | {entry['mode']}"
            st.sidebar.caption(f"**{i+1}.** {label}")
    else:
        st.sidebar.caption("No scraping history yet.")

    if st.sidebar.button("Clear History"):
        st.session_state["history"] = []

    return api_key, model, timeout, user_agent


def render_page_preview(metadata: dict):
    """Display the page preview panel."""
    if not metadata:
        return
    st.subheader("Page Preview")
    col1, col2, col3 = st.columns(3)
    col1.metric("Words", f"{metadata['word_count']:,}")
    col2.metric("Links", f"{metadata['link_count']:,}")
    col3.metric("Title Length", len(metadata["title"]))

    st.markdown(f"**Title:** {metadata['title']}")
    if metadata["meta_description"]:
        st.markdown(f"**Meta Description:** {metadata['meta_description']}")
    with st.expander("Content Preview (first 500 chars)"):
        st.text(metadata["preview"])


def render_results(df: pd.DataFrame, raw_json: dict, markdown_text: str):
    """Display extraction results with export options."""
    if df is None or df.empty:
        st.info("No results to display.")
        return

    tab_table, tab_json, tab_md = st.tabs(["Table", "JSON", "Markdown"])

    with tab_table:
        st.dataframe(df, use_container_width=True, hide_index=True)
        csv_data = df.to_csv(index=False)
        st.download_button(
            label="Download CSV",
            data=csv_data,
            file_name="extracted_data.csv",
            mime="text/csv",
        )

    with tab_json:
        json_str = json.dumps(raw_json, indent=2, ensure_ascii=False)
        st.code(json_str, language="json")
        st.download_button(
            label="Download JSON",
            data=json_str,
            file_name="extracted_data.json",
            mime="application/json",
        )

    with tab_md:
        md_output = df.to_markdown(index=False)
        st.markdown(md_output)
        st.download_button(
            label="Download Markdown",
            data=md_output,
            file_name="extracted_data.md",
            mime="text/markdown",
        )


def process_single_url(
    url: str,
    mode: str,
    custom_query: str,
    client: OpenAI,
    model: str,
    timeout: int,
    user_agent: str,
) -> tuple:
    """Scrape one URL and return (df, raw_json, metadata). Raises on error."""
    resp = fetch_page(url, timeout=timeout, user_agent=user_agent)
    soup = parse_html(resp.text)
    metadata = page_metadata(soup, resp.text)
    cleaned = clean_html(soup)
    md_text = html_to_markdown(cleaned)
    raw_json = extract_with_ai(client, md_text, mode, custom_query, model=model)
    df = ai_result_to_dataframe(raw_json)
    return df, raw_json, metadata


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main():
    st.set_page_config(page_title="AI Web Scraper", page_icon="globe", layout="wide")
    inject_theme()
    init_session_state()

    app_header("AI Web Scraper", "Extract structured data from any website using natural language")

    api_key, model, timeout, user_agent = sidebar()

    # --- Input area ---
    col_url, col_mode = st.columns([3, 1])
    with col_url:
        url_input = st.text_area(
            "URL(s)",
            placeholder="https://example.com\nhttps://another-site.com  (one per line for batch)",
            height=90,
        )
    with col_mode:
        mode = st.selectbox("Extraction Mode", list(EXTRACTION_MODES.keys()), index=0)

    custom_query = ""
    if mode == "Custom Query":
        custom_query = st.text_input(
            "What data do you want to extract?",
            placeholder='e.g. "Get all product names and prices"',
        )

    run_button = st.button("Scrape & Extract", type="primary", use_container_width=True)

    # --- Execution ---
    if run_button:
        if not api_key:
            st.error("Please enter your OpenRouter API key in the sidebar.")
            return

        urls = [u.strip() for u in url_input.strip().splitlines() if u.strip()]
        if not urls:
            st.warning("Please enter at least one URL.")
            return

        if mode == "Custom Query" and not custom_query:
            st.warning("Please describe what data you want to extract.")
            return

        client = OpenAI(api_key=api_key, base_url="https://openrouter.ai/api/v1")

        all_dfs = []
        all_json: list[dict] = []
        last_metadata = None

        progress = st.progress(0, text="Starting...")
        for idx, url in enumerate(urls):
            progress.progress((idx) / len(urls), text=f"Scraping {url[:60]}...")
            try:
                df, raw_json, metadata = process_single_url(
                    url, mode, custom_query, client, model, timeout, user_agent
                )
                if len(urls) > 1:
                    df.insert(0, "source_url", url)
                all_dfs.append(df)
                all_json.append({"url": url, "result": raw_json})
                last_metadata = metadata
            except requests.exceptions.Timeout:
                st.error(f"Timeout fetching {url}. Try increasing the timeout in sidebar settings.")
            except requests.exceptions.HTTPError as e:
                st.error(f"HTTP error for {url}: {e}")
            except requests.exceptions.ConnectionError:
                st.error(f"Could not connect to {url}. Check the URL and try again.")
            except requests.exceptions.RequestException as e:
                st.error(f"Request failed for {url}: {e}")
            except json.JSONDecodeError:
                st.error(f"AI returned invalid JSON for {url}. Try a different extraction mode or query.")
            except Exception as e:
                st.error(f"Unexpected error for {url}: {e}")

        progress.progress(1.0, text="Done!")
        time.sleep(0.3)
        progress.empty()

        if all_dfs:
            combined_df = pd.concat(all_dfs, ignore_index=True)
            combined_json = all_json if len(all_json) > 1 else all_json[0]["result"]

            # Save to session state
            st.session_state["last_df"] = combined_df
            st.session_state["last_json"] = combined_json
            st.session_state["last_metadata"] = last_metadata

            # Add to history
            st.session_state["history"].append({
                "url": urls[0] if len(urls) == 1 else f"{len(urls)} URLs",
                "mode": mode,
                "query": custom_query,
                "ts": time.strftime("%Y-%m-%d %H:%M:%S"),
            })

    # --- Display results ---
    if st.session_state.get("last_metadata"):
        render_page_preview(st.session_state["last_metadata"])

    st.markdown("---")

    if st.session_state.get("last_df") is not None:
        render_results(
            st.session_state["last_df"],
            st.session_state["last_json"],
            None,
        )


if __name__ == "__main__":
    main()
