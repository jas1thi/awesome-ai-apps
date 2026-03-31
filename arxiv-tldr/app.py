"""
ArXiv TL;DR - AI-Powered Research Paper Summarizer
Built by Jaswanthi Boyapati
"""

import re
import os
import time
import streamlit as st
import arxiv
from openai import OpenAI

# ---------------------------------------------------------------------------
# Page config
# ---------------------------------------------------------------------------
st.set_page_config(
    page_title="ArXiv TL;DR",
    page_icon="📄",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ---------------------------------------------------------------------------
# Custom CSS - academic-styled, clean typography
# ---------------------------------------------------------------------------
st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Source+Serif+4:wght@400;600;700&family=Inter:wght@400;500;600&family=JetBrains+Mono:wght@400;500&display=swap');

    :root {
        --bg-primary: #0f0d13;
        --bg-card: rgba(255, 255, 255, 0.03);
        --bg-input: #1a1825;
        --bg-sidebar: #0a0912;
        --accent-amber: #F59E0B;
        --accent-cream: #FDE68A;
        --accent-blue: #3B82F6;
        --accent-green: #10B981;
        --accent-red: #EF4444;
        --accent-purple: #8B5CF6;
        --text-bright: #f1f1f4;
        --text-muted: #94a3b8;
        --text-dim: #64748b;
        --border-subtle: rgba(255, 255, 255, 0.06);
        --transition: 0.3s ease;
    }

    /* -- Global background with subtle paper-texture gradient -- */
    .stApp, [data-testid="stAppViewContainer"] {
        background: #0f0d13 !important;
        background-image:
            repeating-linear-gradient(
                0deg,
                transparent,
                transparent 40px,
                rgba(255, 255, 255, 0.008) 40px,
                rgba(255, 255, 255, 0.008) 41px
            ),
            repeating-linear-gradient(
                90deg,
                transparent,
                transparent 40px,
                rgba(255, 255, 255, 0.005) 40px,
                rgba(255, 255, 255, 0.005) 41px
            ) !important;
        color: var(--text-bright) !important;
    }

    .main .block-container {
        max-width: 900px;
        padding-top: 2rem;
    }

    /* -- Typography -- */
    html, body, [class*="css"] {
        font-family: 'Inter', sans-serif !important;
        color: var(--text-bright);
    }

    h1, h2, h3, h4 {
        font-family: 'Source Serif 4', Georgia, serif !important;
        color: var(--text-bright) !important;
    }

    p, li, span, div {
        color: var(--text-bright);
    }

    /* -- Header -- */
    .header-banner {
        text-align: center;
        padding: 1.5rem 0 1rem 0;
    }

    .header-title {
        font-family: 'Source Serif 4', Georgia, serif;
        font-size: 2.6rem;
        font-weight: 700;
        background: linear-gradient(135deg, #F59E0B, #FDE68A);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
        margin-bottom: 0;
        letter-spacing: -0.5px;
    }

    .header-subtitle {
        font-family: 'Inter', sans-serif;
        font-size: 1.05rem;
        color: var(--text-muted);
        margin-top: 0.3rem;
        margin-bottom: 1.8rem;
    }

    /* -- Paper metadata card -- */
    .paper-card {
        background: var(--bg-card);
        border: 1px solid var(--border-subtle);
        border-radius: 16px;
        padding: 1.6rem 1.8rem;
        margin-bottom: 1.2rem;
        backdrop-filter: blur(12px);
        transition: border-color var(--transition);
    }
    .paper-card:hover {
        border-color: rgba(255, 255, 255, 0.1);
    }

    .paper-title {
        font-family: 'Source Serif 4', Georgia, serif;
        font-size: 1.3rem;
        font-weight: 700;
        color: var(--text-bright) !important;
        line-height: 1.4;
        margin-bottom: 0.5rem;
    }

    .paper-authors {
        font-family: 'Inter', sans-serif;
        font-size: 0.9rem;
        color: var(--text-muted);
        margin-bottom: 0.4rem;
        line-height: 1.5;
    }

    .paper-meta {
        font-family: 'JetBrains Mono', monospace;
        font-size: 0.8rem;
        color: var(--text-dim);
        margin-bottom: 0.8rem;
    }

    .category-badge {
        display: inline-block;
        background: rgba(139, 92, 246, 0.15);
        color: #a78bfa;
        padding: 3px 12px;
        border-radius: 20px;
        font-size: 0.75rem;
        font-family: 'JetBrains Mono', monospace;
        margin-right: 6px;
        margin-bottom: 4px;
        border: 1px solid rgba(139, 92, 246, 0.25);
        transition: all var(--transition);
    }
    .category-badge:hover {
        background: rgba(139, 92, 246, 0.25);
    }

    .date-badge {
        display: inline-block;
        background: rgba(245, 158, 11, 0.12);
        color: var(--accent-cream);
        padding: 3px 12px;
        border-radius: 20px;
        font-size: 0.75rem;
        font-family: 'JetBrains Mono', monospace;
        margin-right: 8px;
        margin-bottom: 4px;
        border: 1px solid rgba(245, 158, 11, 0.2);
    }

    /* -- Section cards in expanders -- */
    .section-card {
        background: var(--bg-card);
        padding: 1.2rem 1.4rem;
        border-radius: 0 12px 12px 0;
        margin-bottom: 0.6rem;
        font-family: 'Inter', sans-serif;
        line-height: 1.75;
        color: var(--text-bright);
        border-left: 4px solid var(--accent-amber);
    }

    /* -- Expander styling with distinct left border colors -- */
    div[data-testid="stExpander"] {
        background: var(--bg-card) !important;
        border: 1px solid var(--border-subtle) !important;
        border-radius: 12px !important;
        margin-bottom: 0.8rem;
        backdrop-filter: blur(8px);
        transition: border-color var(--transition);
        overflow: hidden;
    }
    div[data-testid="stExpander"]:hover {
        border-color: rgba(255, 255, 255, 0.1) !important;
    }

    /* Color-coded left borders for each expander (nth-of-type) */
    div[data-testid="stExpander"]:nth-of-type(1) {
        border-left: 3px solid var(--accent-blue) !important;
    }
    div[data-testid="stExpander"]:nth-of-type(1) .section-card {
        border-left-color: var(--accent-blue);
    }
    div[data-testid="stExpander"]:nth-of-type(2) {
        border-left: 3px solid var(--accent-green) !important;
    }
    div[data-testid="stExpander"]:nth-of-type(2) .section-card {
        border-left-color: var(--accent-green);
    }
    div[data-testid="stExpander"]:nth-of-type(3) {
        border-left: 3px solid var(--accent-amber) !important;
    }
    div[data-testid="stExpander"]:nth-of-type(3) .section-card {
        border-left-color: var(--accent-amber);
    }
    div[data-testid="stExpander"]:nth-of-type(4) {
        border-left: 3px solid var(--accent-red) !important;
    }
    div[data-testid="stExpander"]:nth-of-type(4) .section-card {
        border-left-color: var(--accent-red);
    }
    div[data-testid="stExpander"]:nth-of-type(5) {
        border-left: 3px solid var(--accent-purple) !important;
    }
    div[data-testid="stExpander"]:nth-of-type(5) .section-card {
        border-left-color: var(--accent-purple);
    }
    /* Original abstract (6th expander) */
    div[data-testid="stExpander"]:nth-of-type(6) {
        border-left: 3px solid var(--text-dim) !important;
    }
    div[data-testid="stExpander"]:nth-of-type(6) .section-card {
        border-left-color: var(--text-dim);
    }

    div[data-testid="stExpander"] summary {
        color: var(--text-bright) !important;
        font-family: 'Inter', sans-serif !important;
    }

    /* -- Copy button -- */
    .copy-btn-wrapper {
        text-align: right;
        margin-top: -0.2rem;
        margin-bottom: 0.4rem;
    }

    .copy-btn {
        background: transparent;
        color: var(--text-muted);
        border: 1px solid rgba(255, 255, 255, 0.12);
        padding: 4px 16px;
        border-radius: 20px;
        font-size: 0.75rem;
        cursor: pointer;
        font-family: 'Inter', sans-serif;
        transition: all var(--transition);
        letter-spacing: 0.02em;
    }
    .copy-btn:hover {
        background: rgba(245, 158, 11, 0.15);
        border-color: var(--accent-amber);
        color: var(--accent-cream);
    }

    /* -- Sidebar -- */
    section[data-testid="stSidebar"] {
        background: var(--bg-sidebar) !important;
        border-right: 1px solid var(--border-subtle) !important;
    }
    section[data-testid="stSidebar"] h1,
    section[data-testid="stSidebar"] h2,
    section[data-testid="stSidebar"] h3 {
        color: var(--text-bright) !important;
    }
    section[data-testid="stSidebar"] .stCaption,
    section[data-testid="stSidebar"] small {
        color: var(--text-dim) !important;
    }

    .sidebar-paper {
        background: rgba(255, 255, 255, 0.03);
        border: 1px solid var(--border-subtle);
        border-radius: 10px;
        padding: 0.65rem 0.85rem;
        margin-bottom: 0.5rem;
        transition: all var(--transition);
    }
    .sidebar-paper:hover {
        background: rgba(255, 255, 255, 0.06);
        border-color: rgba(245, 158, 11, 0.2);
    }

    .sidebar-paper-title {
        font-family: 'Source Serif 4', Georgia, serif;
        font-size: 0.85rem;
        font-weight: 600;
        color: var(--text-bright);
        line-height: 1.35;
        display: -webkit-box;
        -webkit-line-clamp: 2;
        -webkit-box-orient: vertical;
        overflow: hidden;
    }

    .sidebar-paper-id {
        font-family: 'JetBrains Mono', monospace;
        font-size: 0.7rem;
        color: var(--text-dim);
        margin-top: 0.2rem;
    }

    /* -- Input fields -- */
    .stTextInput > div > div > input {
        font-family: 'JetBrains Mono', monospace !important;
        font-size: 0.92rem !important;
        background: var(--bg-input) !important;
        border: 1px solid var(--border-subtle) !important;
        border-radius: 12px !important;
        color: var(--text-bright) !important;
        padding: 0.6rem 1rem !important;
        transition: all var(--transition) !important;
    }
    .stTextInput > div > div > input:focus {
        border-color: var(--accent-amber) !important;
        box-shadow: 0 0 0 2px rgba(245, 158, 11, 0.15) !important;
    }
    .stTextInput > div > div > input::placeholder {
        color: var(--text-dim) !important;
    }
    .stTextInput label {
        color: var(--text-muted) !important;
        font-family: 'Inter', sans-serif !important;
    }

    /* -- Primary button -- */
    .stButton > button[kind="primary"],
    .stButton > button[data-testid="stBaseButton-primary"] {
        background: linear-gradient(135deg, #F59E0B, #EA580C) !important;
        color: #fff !important;
        border: none !important;
        border-radius: 12px !important;
        font-family: 'Inter', sans-serif !important;
        font-weight: 600 !important;
        font-size: 0.95rem !important;
        padding: 0.55rem 1.5rem !important;
        transition: all var(--transition) !important;
        letter-spacing: 0.02em;
    }
    .stButton > button[kind="primary"]:hover,
    .stButton > button[data-testid="stBaseButton-primary"]:hover {
        box-shadow: 0 0 20px rgba(245, 158, 11, 0.3) !important;
        transform: translateY(-1px);
    }

    /* -- Divider -- */
    hr {
        border-color: var(--border-subtle) !important;
    }

    /* -- Spinner -- */
    .stSpinner > div {
        color: var(--text-muted) !important;
    }

    /* -- Error / Warning / Info boxes -- */
    .stAlert {
        border-radius: 12px !important;
    }

    /* -- Scrollbar -- */
    ::-webkit-scrollbar {
        width: 6px;
    }
    ::-webkit-scrollbar-track {
        background: var(--bg-primary);
    }
    ::-webkit-scrollbar-thumb {
        background: rgba(255, 255, 255, 0.1);
        border-radius: 3px;
    }
    ::-webkit-scrollbar-thumb:hover {
        background: rgba(255, 255, 255, 0.18);
    }

    footer { visibility: hidden; }
    </style>
    """,
    unsafe_allow_html=True,
)

# ---------------------------------------------------------------------------
# Session state init
# ---------------------------------------------------------------------------
if "history" not in st.session_state:
    st.session_state.history = []  # list of dicts {id, title, timestamp}
if "current_result" not in st.session_state:
    st.session_state.current_result = None

# ---------------------------------------------------------------------------
# Sidebar - history
# ---------------------------------------------------------------------------
with st.sidebar:
    st.markdown("### History")
    if not st.session_state.history:
        st.caption("No papers summarized yet.")
    else:
        for idx, entry in enumerate(reversed(st.session_state.history)):
            with st.container():
                st.markdown(
                    f'<div class="sidebar-paper">'
                    f'<div class="sidebar-paper-title">{entry["title"][:80]}</div>'
                    f'<div class="sidebar-paper-id">{entry["id"]} &middot; {entry["timestamp"]}</div>'
                    f"</div>",
                    unsafe_allow_html=True,
                )
    st.divider()
    st.caption("ArXiv TL;DR -- Built by Jaswanthi Boyapati")

# ---------------------------------------------------------------------------
# Header
# ---------------------------------------------------------------------------
st.markdown(
    '<div class="header-banner">'
    '<div class="header-title">ArXiv TL;DR</div>'
    '<div class="header-subtitle">Research papers in plain English</div>'
    '</div>',
    unsafe_allow_html=True,
)

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def extract_arxiv_id(raw_input: str) -> str | None:
    """Extract arXiv paper ID from a URL or plain ID string."""
    raw_input = raw_input.strip()
    # Match URLs like https://arxiv.org/abs/2301.07041 or /pdf/ variants
    url_match = re.search(r"arxiv\.org/(?:abs|pdf)/(\d{4}\.\d{4,5}(?:v\d+)?)", raw_input)
    if url_match:
        return url_match.group(1)
    # Match bare ID like 2301.07041 or 2301.07041v2
    bare_match = re.fullmatch(r"(\d{4}\.\d{4,5}(?:v\d+)?)", raw_input)
    if bare_match:
        return bare_match.group(1)
    return None


def fetch_paper(paper_id: str):
    """Fetch paper metadata from arXiv."""
    client = arxiv.Client()
    search = arxiv.Search(id_list=[paper_id])
    results = list(client.results(search))
    if not results:
        return None
    return results[0]


def build_prompt(title: str, abstract: str) -> str:
    return f"""You are an expert AI research assistant. Given the following research paper metadata, produce a structured summary. Be precise, technically accurate, and concise.

**Title:** {title}

**Abstract:** {abstract}

Respond in the following format exactly (use Markdown):

## TL;DR (3 sentences)
<three-sentence summary>

## Key Contributions
- <bullet 1>
- <bullet 2>
- <bullet 3>
- (add more if needed)

## Explain Like I'm 5
<simple, jargon-free explanation a child could follow>

## Limitations & Future Work
- <bullet 1>
- <bullet 2>
- (add more if needed)

## Related Papers & Topics
- <suggestion 1 with brief reason>
- <suggestion 2>
- <suggestion 3>
"""


def generate_summary(title: str, abstract: str, api_key: str) -> str:
    """Call OpenAI API to generate the structured summary."""
    client = OpenAI(api_key=api_key)
    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {"role": "system", "content": "You are a helpful, precise AI research paper summarizer."},
            {"role": "user", "content": build_prompt(title, abstract)},
        ],
        temperature=0.4,
        max_tokens=1500,
    )
    return response.choices[0].message.content


def copy_button(text: str, key: str):
    """Render a copy-to-clipboard button using a small JS workaround."""
    escaped = text.replace("`", "\\`").replace("$", "\\$")
    st.markdown(
        f"""
        <div class="copy-btn-wrapper">
            <button class="copy-btn"
                    onclick="navigator.clipboard.writeText(`{escaped}`).then(()=>this.innerText='Copied!')">
                Copy
            </button>
        </div>
        """,
        unsafe_allow_html=True,
    )


def parse_sections(full_text: str) -> dict:
    """Split the generated markdown into named sections."""
    sections = {}
    current_key = None
    current_lines: list[str] = []

    for line in full_text.splitlines():
        header_match = re.match(r"^##\s+(.+)", line)
        if header_match:
            if current_key:
                sections[current_key] = "\n".join(current_lines).strip()
            current_key = header_match.group(1).strip()
            current_lines = []
        else:
            current_lines.append(line)

    if current_key:
        sections[current_key] = "\n".join(current_lines).strip()

    return sections


# ---------------------------------------------------------------------------
# API key handling
# ---------------------------------------------------------------------------
api_key = os.getenv("OPENAI_API_KEY", "")
if not api_key:
    api_key = st.text_input(
        "OpenAI API Key",
        type="password",
        placeholder="sk-...",
        help="Your key is never stored. Set OPENAI_API_KEY env var to skip this.",
    )

# ---------------------------------------------------------------------------
# Main input
# ---------------------------------------------------------------------------
raw_input = st.text_input(
    "Paper URL or arXiv ID",
    placeholder="e.g. 2301.07041 or https://arxiv.org/abs/2301.07041",
)

summarize_clicked = st.button("Summarize", type="primary", use_container_width=True)

# ---------------------------------------------------------------------------
# Processing
# ---------------------------------------------------------------------------
if summarize_clicked and raw_input:
    if not api_key:
        st.error("Please provide an OpenAI API key above or set the OPENAI_API_KEY environment variable.")
        st.stop()

    paper_id = extract_arxiv_id(raw_input)
    if paper_id is None:
        st.error(
            "Could not parse a valid arXiv ID. Please enter a numeric ID like **2301.07041** "
            "or a full URL like **https://arxiv.org/abs/2301.07041**."
        )
        st.stop()

    # Fetch paper -----------------------------------------------------------
    with st.spinner("Fetching paper from arXiv..."):
        try:
            paper = fetch_paper(paper_id)
        except Exception as exc:
            st.error(f"Failed to fetch paper from arXiv: {exc}")
            st.stop()

    if paper is None:
        st.error(f"No paper found for ID **{paper_id}**. Double-check the ID and try again.")
        st.stop()

    # Display metadata ------------------------------------------------------
    authors_str = ", ".join(str(a) for a in paper.authors[:15])
    if len(paper.authors) > 15:
        authors_str += f" ... (+{len(paper.authors) - 15} more)"
    published_str = paper.published.strftime("%B %d, %Y") if paper.published else "N/A"
    cats_html = "".join(f'<span class="category-badge">{c}</span>' for c in paper.categories)
    st.markdown(
        f'<div class="paper-card">'
        f'<div class="paper-title">{paper.title}</div>'
        f'<div class="paper-authors">{authors_str}</div>'
        f'<div style="margin-top:0.6rem;">'
        f'<span class="date-badge">{published_str}</span>'
        f'<span class="date-badge">arXiv:{paper_id}</span>'
        f'</div>'
        f'<div style="margin-top:0.5rem;">{cats_html}</div>'
        f'</div>',
        unsafe_allow_html=True,
    )

    # Generate summary ------------------------------------------------------
    with st.spinner("Generating AI summary -- this may take a few seconds..."):
        try:
            summary_text = generate_summary(paper.title, paper.summary, api_key)
        except Exception as exc:
            error_msg = str(exc)
            if "rate" in error_msg.lower() or "429" in error_msg:
                st.warning(
                    "Rate limit reached. Please wait a minute and try again, "
                    "or use a different API key."
                )
            else:
                st.error(f"OpenAI API error: {error_msg}")
            st.stop()

    sections = parse_sections(summary_text)

    # Render sections -------------------------------------------------------
    section_configs = [
        ("TL;DR (3 sentences)", "tldr"),
        ("Key Contributions", "contributions"),
        ("Explain Like I'm 5", "eli5"),
        ("Limitations & Future Work", "limitations"),
        ("Related Papers & Topics", "related"),
    ]

    for header_substr, key_name in section_configs:
        # Find the matching section (fuzzy on substring)
        matched_key = None
        matched_content = ""
        for k, v in sections.items():
            if header_substr.lower() in k.lower() or key_name.lower() in k.lower():
                matched_key = k
                matched_content = v
                break

        if matched_content:
            with st.expander(f"**{matched_key or header_substr}**", expanded=(key_name == "tldr")):
                st.markdown(f'<div class="section-card">{matched_content}</div>', unsafe_allow_html=True)
                copy_button(matched_content, key=f"copy_{key_name}")

    # Show raw abstract in a collapsible section
    with st.expander("**Original Abstract**"):
        st.markdown(f'<div class="section-card">{paper.summary}</div>', unsafe_allow_html=True)
        copy_button(paper.summary, key="copy_abstract")

    # Update history --------------------------------------------------------
    entry = {
        "id": paper_id,
        "title": paper.title,
        "timestamp": time.strftime("%Y-%m-%d %H:%M"),
    }
    # Avoid duplicates at the tail
    if not st.session_state.history or st.session_state.history[-1]["id"] != paper_id:
        st.session_state.history.append(entry)
        # Keep last 20
        if len(st.session_state.history) > 20:
            st.session_state.history = st.session_state.history[-20:]

elif not raw_input and not summarize_clicked:
    # Landing state
    st.markdown(
        """
        <div style="text-align:center; padding:3rem 1rem; font-family:'Inter',sans-serif;">
            <p style="font-size:3rem; margin-bottom:0.2rem; opacity:0.7;">📄</p>
            <p style="font-size:1.1rem; color:#94a3b8;">Enter an arXiv paper URL or ID above to get started.</p>
            <p style="font-size:0.85rem; color:#64748b;">
                Supports formats: <code style="background:rgba(255,255,255,0.06); padding:2px 8px; border-radius:6px; color:#FDE68A; font-family:'JetBrains Mono',monospace; font-size:0.8rem;">2301.07041</code> &middot;
                <code style="background:rgba(255,255,255,0.06); padding:2px 8px; border-radius:6px; color:#FDE68A; font-family:'JetBrains Mono',monospace; font-size:0.8rem;">https://arxiv.org/abs/2301.07041</code> &middot;
                <code style="background:rgba(255,255,255,0.06); padding:2px 8px; border-radius:6px; color:#FDE68A; font-family:'JetBrains Mono',monospace; font-size:0.8rem;">https://arxiv.org/pdf/2301.07041</code>
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )
