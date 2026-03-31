"""
Chat with YouTube - Ask questions about any YouTube video using its transcript and GPT-4o.
Inspired by awesome-llm-apps.

Usage:
    streamlit run app.py
"""

import os
import sys
import re
import streamlit as st
from openai import OpenAI
from youtube_transcript_api import YouTubeTranscriptApi

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from shared_theme import inject_theme, app_header


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def extract_video_id(url: str) -> str | None:
    """Extract the video ID from various YouTube URL formats."""
    patterns = [
        r"(?:youtube\.com/watch\?.*v=)([a-zA-Z0-9_-]{11})",
        r"(?:youtu\.be/)([a-zA-Z0-9_-]{11})",
        r"(?:youtube\.com/embed/)([a-zA-Z0-9_-]{11})",
        r"(?:youtube\.com/shorts/)([a-zA-Z0-9_-]{11})",
        r"(?:youtube\.com/v/)([a-zA-Z0-9_-]{11})",
    ]
    for pattern in patterns:
        match = re.search(pattern, url)
        if match:
            return match.group(1)
    return None


def fetch_transcript(video_id: str) -> list[dict] | None:
    """Fetch the transcript for a YouTube video. Returns list of segments."""
    try:
        transcript = YouTubeTranscriptApi.get_transcript(video_id)
        return transcript
    except Exception as e:
        st.error(f"Could not fetch transcript for video `{video_id}`: {e}")
        return None


def format_timestamp(seconds: float) -> str:
    """Convert seconds to MM:SS or HH:MM:SS."""
    seconds = int(seconds)
    h, remainder = divmod(seconds, 3600)
    m, s = divmod(remainder, 60)
    if h:
        return f"{h}:{m:02d}:{s:02d}"
    return f"{m}:{s:02d}"


def transcript_to_text(transcript: list[dict]) -> str:
    """Join transcript segments into plain text."""
    return " ".join(seg["text"] for seg in transcript)


def transcript_to_timestamped(transcript: list[dict]) -> str:
    """Join transcript segments with timestamps."""
    lines = []
    for seg in transcript:
        ts = format_timestamp(seg["start"])
        lines.append(f"[{ts}] {seg['text']}")
    return "\n".join(lines)


def transcript_duration(transcript: list[dict]) -> str:
    """Return human-readable duration from transcript."""
    if not transcript:
        return "0:00"
    last = transcript[-1]
    total = last["start"] + last.get("duration", 0)
    return format_timestamp(total)


def build_system_prompt(videos: dict[str, dict]) -> str:
    """Build the system prompt containing all loaded transcripts."""
    parts = [
        "You are a helpful assistant that answers questions about YouTube videos. "
        "Below are the transcripts of the videos the user has loaded. "
        "Use ONLY the transcript content to answer. "
        "If the answer is not in the transcripts, say so.\n"
    ]
    for vid, info in videos.items():
        parts.append(f"--- Video: {vid} ---")
        parts.append(info["text"])
        parts.append("")
    return "\n".join(parts)


def export_markdown(videos: dict[str, dict], messages: list[dict]) -> str:
    """Export the conversation as a Markdown string."""
    lines = ["# Chat with YouTube - Export\n"]
    for vid, info in videos.items():
        lines.append(f"## Video: `{vid}`")
        lines.append(f"- Words: {info['word_count']}")
        lines.append(f"- Duration: {info['duration']}\n")
    lines.append("## Conversation\n")
    for msg in messages:
        role = "You" if msg["role"] == "user" else "Assistant"
        lines.append(f"**{role}:** {msg['content']}\n")
    return "\n".join(lines)


def get_client() -> OpenAI | None:
    """Return an OpenRouter client if the API key is available."""
    api_key = st.session_state.get("openai_api_key", "")
    if not api_key:
        return None
    return OpenAI(api_key=api_key, base_url="https://openrouter.ai/api/v1")


def chat(user_message: str) -> str:
    """Send a message to GPT-4o with video context and return the response."""
    client = get_client()
    if client is None:
        return "Please enter your OpenRouter API key in the sidebar."
    if not st.session_state.videos:
        return "Please load at least one YouTube video first."

    system_prompt = build_system_prompt(st.session_state.videos)
    messages = [{"role": "system", "content": system_prompt}]
    # Include conversation history (last 20 exchanges to stay within limits)
    messages.extend(st.session_state.messages[-40:])
    messages.append({"role": "user", "content": user_message})

    try:
        response = client.chat.completions.create(
            model="anthropic/claude-sonnet-4.6",
            messages=messages,
            temperature=0.4,
        )
        return response.choices[0].message.content
    except Exception as e:
        return f"Error calling API: {e}"


# ---------------------------------------------------------------------------
# Quick-action prompts
# ---------------------------------------------------------------------------

QUICK_ACTIONS = {
    "Summarize": "Provide a concise summary of the video(s) in a few paragraphs.",
    "Key Takeaways": "List the key takeaways from the video(s) as bullet points.",
    "Study Notes": (
        "Create well-structured study notes from the video(s). "
        "Use headings, sub-points, and highlight important terms."
    ),
    "Quiz Me": (
        "Generate 5 multiple-choice quiz questions (with answers) based on the video content."
    ),
    "ELI5": "Explain the main ideas of the video(s) like I'm 5 years old.",
}


# ---------------------------------------------------------------------------
# Streamlit UI
# ---------------------------------------------------------------------------

st.set_page_config(page_title="Chat with YouTube", page_icon="▶", layout="wide")

inject_theme()

# Session state initialization
if "videos" not in st.session_state:
    st.session_state.videos = {}  # {video_id: {transcript, text, timestamped, word_count, duration}}
if "messages" not in st.session_state:
    st.session_state.messages = []
if "openai_api_key" not in st.session_state:
    st.session_state.openai_api_key = ""

# ---- Sidebar ----
with st.sidebar:
    st.header("Settings")
    api_key = st.text_input("OpenRouter API Key", type="password", value=st.session_state.openai_api_key)
    st.session_state.openai_api_key = api_key

    st.divider()
    st.header("Loaded Videos")
    if st.session_state.videos:
        for vid, info in st.session_state.videos.items():
            st.markdown(f"**`{vid}`**")
            st.caption(f"Words: {info['word_count']}  |  Duration: {info['duration']}")
        if st.button("Clear all videos"):
            st.session_state.videos = {}
            st.session_state.messages = []
            st.rerun()
    else:
        st.caption("No videos loaded yet.")

    st.divider()
    if st.session_state.messages:
        md = export_markdown(st.session_state.videos, st.session_state.messages)
        st.download_button(
            label="Download conversation (.md)",
            data=md,
            file_name="chat_with_youtube_export.md",
            mime="text/markdown",
        )

# ---- Main area ----
app_header("Chat with YouTube", "Fetch any video transcript and chat with the content", "creative")

# -- Top section: URL input + video embed --
col_input, col_video = st.columns([1, 1])

with col_input:
    url = st.text_input("YouTube URL", placeholder="https://www.youtube.com/watch?v=...")
    add_clicked = st.button("Load Video", type="primary", use_container_width=True)

    if add_clicked and url:
        video_id = extract_video_id(url)
        if video_id is None:
            st.error("Could not extract a video ID from that URL. Please check the format.")
        elif video_id in st.session_state.videos:
            st.info("This video is already loaded.")
        else:
            with st.spinner("Fetching transcript..."):
                transcript = fetch_transcript(video_id)
            if transcript:
                text = transcript_to_text(transcript)
                st.session_state.videos[video_id] = {
                    "transcript": transcript,
                    "text": text,
                    "timestamped": transcript_to_timestamped(transcript),
                    "word_count": len(text.split()),
                    "duration": transcript_duration(transcript),
                }
                st.success(f"Loaded video `{video_id}` ({len(text.split())} words)")
                st.rerun()

with col_video:
    # Show the most recently added video embed
    if st.session_state.videos:
        latest_vid = list(st.session_state.videos.keys())[-1]
        st.markdown(
            f'<iframe width="100%" height="315" src="https://www.youtube.com/embed/{latest_vid}" '
            f'frameborder="0" allowfullscreen></iframe>',
            unsafe_allow_html=True,
        )

# -- Transcript preview --
if st.session_state.videos:
    with st.expander("Transcript (click to expand)", expanded=False):
        if len(st.session_state.videos) > 1:
            selected_vid = st.selectbox(
                "Select video",
                options=list(st.session_state.videos.keys()),
                format_func=lambda v: f"Video: {v}",
            )
        else:
            selected_vid = list(st.session_state.videos.keys())[0]

        info = st.session_state.videos[selected_vid]
        search_term = st.text_input("Search transcript", key="transcript_search")
        timestamped = info["timestamped"]
        if search_term:
            lines = timestamped.split("\n")
            filtered = [l for l in lines if search_term.lower() in l.lower()]
            if filtered:
                st.text_area(
                    "Matching lines",
                    value="\n".join(filtered),
                    height=300,
                    disabled=True,
                )
            else:
                st.info("No matches found.")
        else:
            st.text_area(
                "Full transcript",
                value=timestamped,
                height=300,
                disabled=True,
            )

    st.divider()

    # -- Quick action buttons --
    st.markdown("**Quick Actions**")
    action_cols = st.columns(len(QUICK_ACTIONS))
    for i, (label, prompt) in enumerate(QUICK_ACTIONS.items()):
        with action_cols[i]:
            if st.button(label, use_container_width=True):
                st.session_state.messages.append({"role": "user", "content": prompt})
                answer = chat(prompt)
                st.session_state.messages.append({"role": "assistant", "content": answer})
                st.rerun()

    st.divider()

    # -- Chat interface --
    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])

    if prompt_text := st.chat_input("Ask something about the video..."):
        st.session_state.messages.append({"role": "user", "content": prompt_text})
        with st.chat_message("user"):
            st.markdown(prompt_text)
        with st.chat_message("assistant"):
            with st.spinner("Thinking..."):
                answer = chat(prompt_text)
            st.markdown(answer)
        st.session_state.messages.append({"role": "assistant", "content": answer})
else:
    st.info("Paste a YouTube URL above and click **Load Video** to get started.")
