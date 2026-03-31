"""
Blog-to-Podcast Converter
Converts blog posts and articles into podcast-style audio using OpenRouter and OpenAI TTS.
Inspired by the Blog-to-Podcast agent from awesome-llm-apps.
"""

import os
import sys
import re
import time
from datetime import datetime
from pathlib import Path

import requests
import streamlit as st

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from shared_theme import inject_theme, app_header
from bs4 import BeautifulSoup
from markdownify import markdownify as md
from openai import OpenAI

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

OUTPUT_DIR = Path(__file__).parent / "podcast_outputs"
OUTPUT_DIR.mkdir(exist_ok=True)

VOICES = ["alloy", "echo", "fable", "onyx", "nova", "shimmer"]

PODCAST_STYLES = {
    "Solo Host": "A single narrator explains the content in an engaging, storytelling manner.",
    "Two Hosts": "Two hosts (Alex and Jamie) have a natural conversation discussing the article, bouncing ideas off each other.",
    "Interview Style": "A host interviews an expert guest about the topic covered in the article.",
    "TL;DR Brief": "A very concise 2-minute summary hitting only the key takeaways.",
}

TONES = ["Casual", "Professional", "Educational"]

TARGET_LENGTHS = {
    "2 min (~300 words)": 300,
    "5 min (~750 words)": 750,
    "10 min (~1500 words)": 1500,
    "15 min (~2250 words)": 2250,
}

UNWANTED_TAGS = [
    "nav", "footer", "header", "aside", "script", "style", "noscript",
    "iframe", "form", "button", "svg", "figure", "figcaption",
]

UNWANTED_CLASSES = [
    "nav", "navbar", "footer", "sidebar", "menu", "ad", "ads", "advertisement",
    "social", "share", "comment", "comments", "related", "recommended",
    "newsletter", "signup", "subscribe", "popup", "modal", "cookie",
]

# ---------------------------------------------------------------------------
# URL Scraping
# ---------------------------------------------------------------------------


def scrape_article(url: str) -> str:
    """Fetch a URL and extract the main article text."""
    headers = {
        "User-Agent": (
            "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/122.0.0.0 Safari/537.36"
        )
    }
    resp = requests.get(url, headers=headers, timeout=15)
    resp.raise_for_status()

    soup = BeautifulSoup(resp.text, "html.parser")

    # Remove unwanted elements
    for tag_name in UNWANTED_TAGS:
        for el in soup.find_all(tag_name):
            el.decompose()

    for cls in UNWANTED_CLASSES:
        for el in soup.find_all(class_=re.compile(cls, re.I)):
            el.decompose()
        for el in soup.find_all(id=re.compile(cls, re.I)):
            el.decompose()

    # Try to find the main content container
    main = (
        soup.find("article")
        or soup.find("main")
        or soup.find("div", class_=re.compile(r"post|article|content|entry", re.I))
        or soup.find("div", id=re.compile(r"post|article|content|entry", re.I))
        or soup.body
    )

    if main is None:
        return ""

    # Convert to markdown for cleaner text
    text = md(str(main), heading_style="ATX", strip=["img", "a"])
    # Collapse excessive whitespace
    text = re.sub(r"\n{3,}", "\n\n", text).strip()
    return text


# ---------------------------------------------------------------------------
# Script Generation
# ---------------------------------------------------------------------------


def build_system_prompt(style: str, tone: str, word_target: int) -> str:
    """Build the system prompt for script generation."""
    style_description = PODCAST_STYLES[style]

    base = (
        "You are a world-class podcast scriptwriter. Your job is to transform "
        "the provided article text into an engaging podcast script.\n\n"
        f"STYLE: {style} - {style_description}\n"
        f"TONE: {tone}\n"
        f"TARGET LENGTH: approximately {word_target} words\n\n"
        "Guidelines:\n"
        "- Make it sound natural and conversational, not like someone reading an article.\n"
        "- Add personality, enthusiasm, and flow.\n"
        "- Include a brief intro and a concise outro.\n"
        "- Explain jargon or complex ideas in accessible language.\n"
        "- Do NOT include stage directions, sound effects, or music cues.\n"
    )

    if style == "Two Hosts":
        base += (
            "\nFormat the dialogue with speaker labels like:\n"
            "ALEX: ...\n"
            "JAMIE: ...\n"
            "\nMake the conversation feel natural with reactions, follow-up questions, "
            "and genuine curiosity between the hosts.\n"
        )
    elif style == "Interview Style":
        base += (
            "\nFormat the dialogue with speaker labels like:\n"
            "HOST: ...\n"
            "EXPERT: ...\n"
            "\nThe host asks insightful questions and the expert provides detailed, "
            "knowledgeable answers drawn from the article content.\n"
        )
    elif style == "TL;DR Brief":
        base += (
            "\nKeep it extremely concise. Hit only the 3-5 most important points. "
            "Aim for roughly 300 words regardless of other settings.\n"
        )

    return base


def generate_script(client: OpenAI, article_text: str, style: str, tone: str, word_target: int) -> str:
    """Use AI to convert article text into a podcast script."""
    system_prompt = build_system_prompt(style, tone, word_target)

    response = client.chat.completions.create(
        model="anthropic/claude-sonnet-4.6",
        messages=[
            {"role": "system", "content": system_prompt},
            {
                "role": "user",
                "content": (
                    "Here is the article to convert into a podcast script:\n\n"
                    f"{article_text[:12000]}"  # Cap input to avoid token limits
                ),
            },
        ],
        temperature=0.8,
        max_tokens=4096,
    )
    return response.choices[0].message.content


# ---------------------------------------------------------------------------
# Audio Generation
# ---------------------------------------------------------------------------


def generate_audio(client: OpenAI, script: str, voice: str, model: str) -> bytes:
    """Generate audio from script text using OpenAI TTS."""
    response = client.audio.speech.create(
        model=model,
        voice=voice,
        input=script,
    )
    return response.content


def split_script_chunks(script: str, max_chars: int = 4000) -> list[str]:
    """Split a long script into chunks suitable for the TTS API (max 4096 chars)."""
    paragraphs = script.split("\n\n")
    chunks: list[str] = []
    current = ""

    for para in paragraphs:
        # If a single paragraph exceeds max_chars, split by sentences
        if len(para) > max_chars:
            sentences = re.split(r"(?<=[.!?])\s+", para)
            for sentence in sentences:
                if len(current) + len(sentence) + 1 > max_chars:
                    if current.strip():
                        chunks.append(current.strip())
                    current = sentence
                else:
                    current = current + " " + sentence if current else sentence
        elif len(current) + len(para) + 2 > max_chars:
            if current.strip():
                chunks.append(current.strip())
            current = para
        else:
            current = current + "\n\n" + para if current else para

    if current.strip():
        chunks.append(current.strip())

    return chunks


def generate_full_audio(client: OpenAI, script: str, voice: str, model: str, progress_bar) -> bytes:
    """Generate audio for a full script, chunking if necessary."""
    chunks = split_script_chunks(script)
    audio_parts: list[bytes] = []

    for i, chunk in enumerate(chunks):
        audio_parts.append(generate_audio(client, chunk, voice, model))
        progress_bar.progress((i + 1) / len(chunks), text=f"Generating audio chunk {i + 1}/{len(chunks)}...")

    return b"".join(audio_parts)


# ---------------------------------------------------------------------------
# Utility
# ---------------------------------------------------------------------------


def save_output(script: str, audio_bytes: bytes, style: str) -> tuple[Path, Path]:
    """Save script and audio to the podcast_outputs directory."""
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    slug = style.lower().replace(" ", "_")
    base_name = f"podcast_{slug}_{timestamp}"

    script_path = OUTPUT_DIR / f"{base_name}.txt"
    audio_path = OUTPUT_DIR / f"{base_name}.mp3"

    script_path.write_text(script, encoding="utf-8")
    audio_path.write_bytes(audio_bytes)

    return script_path, audio_path


# ---------------------------------------------------------------------------
# Streamlit UI
# ---------------------------------------------------------------------------


def main():
    st.set_page_config(
        page_title="Blog-to-Podcast Converter",
        page_icon="🎙️",
        layout="wide",
    )

    inject_theme()
    app_header("Blog to Podcast", "Convert any article into engaging podcast audio with AI", "creative")

    # ---- Sidebar: configuration ----
    with st.sidebar:
        st.header("Configuration")

        api_key = st.text_input(
            "OpenRouter API Key",
            type="password",
            help="Your OpenRouter API key (openrouter.ai)",
        )

        st.warning("Note: Audio generation requires a direct OpenAI API key. Enter it below for TTS features.")
        openai_tts_key = st.text_input(
            "OpenAI API Key (for TTS)",
            type="password",
            help="A direct OpenAI API key, required only for audio generation.",
        )

        st.divider()
        st.subheader("Podcast Settings")

        style = st.selectbox("Podcast Style", list(PODCAST_STYLES.keys()))
        st.caption(PODCAST_STYLES[style])

        tone = st.selectbox("Tone", TONES)
        length_label = st.selectbox("Target Length", list(TARGET_LENGTHS.keys()))
        word_target = TARGET_LENGTHS[length_label]

        st.divider()
        st.subheader("Voice Settings")

        tts_model = st.selectbox(
            "TTS Model",
            ["tts-1", "tts-1-hd"],
            help="tts-1 is faster; tts-1-hd has higher quality.",
        )

        voice = st.selectbox("Voice", VOICES, index=4, help="Preview voices at platform.openai.com.")

        if style in ("Two Hosts", "Interview Style"):
            st.info(
                "Multi-voice mode is not yet supported. The full script will be "
                "generated with dialogue labels, but audio uses a single voice. "
                "Multi-voice requires splitting and concatenating separate TTS calls "
                "per speaker, which is planned for a future update."
            )

    # ---- Main area: input ----
    st.subheader("1. Provide Content")

    input_method = st.radio(
        "Input method",
        ["Paste a URL", "Paste text / markdown"],
        horizontal=True,
    )

    article_text = ""

    if input_method == "Paste a URL":
        url = st.text_input("Article URL", placeholder="https://example.com/great-article")
        if url:
            with st.spinner("Scraping article..."):
                try:
                    article_text = scrape_article(url)
                    if not article_text.strip():
                        st.warning("Could not extract meaningful content from that URL. Try pasting the text directly.")
                    else:
                        st.success(f"Extracted ~{len(article_text.split())} words from the article.")
                except requests.RequestException as exc:
                    st.error(f"Failed to fetch URL: {exc}")
    else:
        article_text = st.text_area(
            "Paste article text or markdown",
            height=250,
            placeholder="Paste the full article content here...",
        )

    if not article_text.strip():
        st.stop()

    with st.expander("Preview extracted text", expanded=False):
        st.text(article_text[:3000] + ("..." if len(article_text) > 3000 else ""))

    # ---- Script generation ----
    st.subheader("2. Generate Podcast Script")

    if not api_key:
        st.warning("Enter your OpenRouter API key in the sidebar to continue.")
        st.stop()

    client = OpenAI(api_key=api_key, base_url="https://openrouter.ai/api/v1")
    tts_client = OpenAI(api_key=openai_tts_key) if openai_tts_key else None

    if st.button("Generate Script", type="primary", use_container_width=True):
        with st.spinner("Generating podcast script..."):
            try:
                script = generate_script(client, article_text, style, tone, word_target)
                st.session_state["script"] = script
            except Exception as exc:
                st.error(f"Script generation failed: {exc}")
                st.stop()

    if "script" not in st.session_state:
        st.info("Click the button above to generate a script from the article.")
        st.stop()

    st.success("Script generated! Review and edit below, then generate audio.")

    edited_script = st.text_area(
        "Podcast Script (editable)",
        value=st.session_state["script"],
        height=400,
        key="script_editor",
    )

    word_count = len(edited_script.split())
    st.caption(f"Word count: {word_count} (roughly {word_count // 150} minutes of audio)")

    # ---- Audio generation ----
    st.subheader("3. Generate Audio")

    if st.button("Generate Audio", type="primary", use_container_width=True):
        if not edited_script.strip():
            st.warning("The script is empty. Write or generate a script first.")
            st.stop()
        if not tts_client:
            st.error("Please enter your OpenAI API key (for TTS) in the sidebar to generate audio.")
            st.stop()

        progress_bar = st.progress(0, text="Preparing audio generation...")

        try:
            audio_bytes = generate_full_audio(tts_client, edited_script, voice, tts_model, progress_bar)
            st.session_state["audio_bytes"] = audio_bytes
            st.session_state["final_script"] = edited_script
            progress_bar.progress(1.0, text="Audio generation complete!")
        except Exception as exc:
            st.error(f"Audio generation failed: {exc}")
            st.stop()

    if "audio_bytes" not in st.session_state:
        st.info("Click the button above to generate audio from the script.")
        st.stop()

    # ---- Preview & export ----
    st.subheader("4. Preview & Export")

    st.audio(st.session_state["audio_bytes"], format="audio/mp3")

    col1, col2 = st.columns(2)

    with col1:
        st.download_button(
            label="Download MP3",
            data=st.session_state["audio_bytes"],
            file_name="podcast_episode.mp3",
            mime="audio/mpeg",
            use_container_width=True,
        )

    with col2:
        st.download_button(
            label="Download Script",
            data=st.session_state.get("final_script", edited_script),
            file_name="podcast_script.txt",
            mime="text/plain",
            use_container_width=True,
        )

    if st.button("Save to podcast_outputs/", use_container_width=True):
        script_path, audio_path = save_output(
            st.session_state.get("final_script", edited_script),
            st.session_state["audio_bytes"],
            style,
        )
        st.success(f"Saved!\n- Script: `{script_path}`\n- Audio: `{audio_path}`")


if __name__ == "__main__":
    main()
