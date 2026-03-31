"""
MeetingMind - AI-Powered Meeting Notes Analyzer
Built by Jaswanthi Boyapati
"""

import json
import datetime
import streamlit as st
from openai import OpenAI
from dotenv import load_dotenv
from sample_transcript import SAMPLE_TRANSCRIPT

load_dotenv()

# ---------------------------------------------------------------------------
# Page config
# ---------------------------------------------------------------------------
st.set_page_config(
    page_title="MeetingMind",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ---------------------------------------------------------------------------
# Custom CSS
# ---------------------------------------------------------------------------
st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&family=Space+Grotesk:wght@400;500;600;700&display=swap');

    /* ---- Global ---- */
    html, body, [class*="css"] {
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
    }
    .main .block-container {
        padding-top: 2rem;
        max-width: 1200px;
    }
    .main {
        background-color: #0b0d14;
    }
    h1, h2, h3, h4, h5, h6 {
        font-family: 'Space Grotesk', sans-serif !important;
        color: #e2e8f0 !important;
    }
    p, li, span, label, .stMarkdown {
        color: #cbd5e1;
    }

    /* ---- Scrollbar ---- */
    ::-webkit-scrollbar { width: 6px; }
    ::-webkit-scrollbar-track { background: #0b0d14; }
    ::-webkit-scrollbar-thumb { background: #1e293b; border-radius: 3px; }
    ::-webkit-scrollbar-thumb:hover { background: #334155; }

    /* ---- Cards ---- */
    .card {
        background: rgba(17, 24, 39, 0.7);
        backdrop-filter: blur(12px);
        -webkit-backdrop-filter: blur(12px);
        border: 1px solid rgba(59, 130, 246, 0.08);
        border-radius: 14px;
        padding: 1.5rem 1.75rem;
        margin-bottom: 1rem;
        box-shadow: 0 4px 24px rgba(0, 0, 0, 0.2);
        transition: border-color 0.3s ease, box-shadow 0.3s ease;
    }
    .card:hover {
        border-color: rgba(59, 130, 246, 0.15);
        box-shadow: 0 4px 32px rgba(59, 130, 246, 0.06);
    }
    .card h4 {
        margin-top: 0;
        color: #e2e8f0 !important;
        font-family: 'Space Grotesk', sans-serif !important;
        font-weight: 600;
        font-size: 1.1rem;
        margin-bottom: 0.75rem;
    }
    .card p {
        color: #94a3b8;
        line-height: 1.75;
        font-size: 0.95rem;
    }

    /* Summary card: key sentences with left blue border */
    .card-summary {
        background: rgba(17, 24, 39, 0.7);
        backdrop-filter: blur(12px);
        border: 1px solid rgba(59, 130, 246, 0.08);
        border-left: 3px solid #3B82F6;
        border-radius: 14px;
        padding: 1.5rem 1.75rem;
        margin-bottom: 1rem;
        box-shadow: 0 4px 24px rgba(0, 0, 0, 0.2);
    }
    .card-summary h4 {
        margin-top: 0;
        color: #e2e8f0 !important;
        font-family: 'Space Grotesk', sans-serif !important;
        font-weight: 600;
    }
    .card-summary p {
        color: #94a3b8;
        line-height: 1.75;
    }

    /* Decision cards: left green border */
    .card-decision {
        background: rgba(17, 24, 39, 0.7);
        backdrop-filter: blur(12px);
        border: 1px solid rgba(16, 185, 129, 0.08);
        border-left: 3px solid #10B981;
        border-radius: 14px;
        padding: 1.25rem 1.5rem;
        margin-bottom: 0.75rem;
        box-shadow: 0 4px 24px rgba(0, 0, 0, 0.2);
        transition: all 0.3s ease;
    }
    .card-decision:hover {
        border-color: rgba(16, 185, 129, 0.15);
        box-shadow: 0 4px 32px rgba(16, 185, 129, 0.06);
    }
    .card-decision .decision-number {
        color: #10B981;
        font-weight: 700;
        font-family: 'Space Grotesk', sans-serif;
        font-size: 0.85rem;
        margin-right: 0.5rem;
    }
    .card-decision .decision-check {
        color: #10B981;
        margin-right: 0.5rem;
    }
    .card-decision .decision-text {
        color: #cbd5e1;
    }

    /* Action item cards */
    .action-card {
        background: rgba(17, 24, 39, 0.7);
        backdrop-filter: blur(12px);
        border: 1px solid rgba(59, 130, 246, 0.06);
        border-radius: 14px;
        padding: 1rem 1.25rem;
        margin-bottom: 0.6rem;
        transition: all 0.3s ease;
        display: flex;
        align-items: center;
        gap: 0.75rem;
    }
    .action-card:hover {
        border-color: rgba(59, 130, 246, 0.12);
        background: rgba(17, 24, 39, 0.85);
    }

    /* ---- Header banner ---- */
    .header-banner {
        background: transparent;
        padding: 1.5rem 0.5rem 1rem 0.5rem;
        margin-bottom: 1.5rem;
        border-bottom: 1px solid rgba(59, 130, 246, 0.08);
    }
    .header-banner h1 {
        background: linear-gradient(135deg, #3B82F6 0%, #14B8A6 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
        margin: 0;
        font-size: 2.6rem !important;
        font-family: 'Space Grotesk', sans-serif !important;
        font-weight: 700 !important;
        letter-spacing: -0.02em;
        display: inline;
    }
    .header-banner .header-icon {
        font-size: 2.2rem;
        margin-right: 0.5rem;
        vertical-align: middle;
    }
    .header-banner p {
        color: #64748b !important;
        margin: 0.4rem 0 0 0;
        font-size: 1rem;
        font-weight: 400;
        letter-spacing: 0.01em;
    }

    /* ---- Avatar circles ---- */
    .avatar {
        display: inline-flex;
        align-items: center;
        justify-content: center;
        width: 34px; height: 34px;
        border-radius: 50%;
        background: linear-gradient(135deg, #3B82F6, #14B8A6);
        color: #fff;
        font-size: 0.7rem;
        font-weight: 700;
        margin-right: 0.5rem;
        font-family: 'Space Grotesk', sans-serif;
        flex-shrink: 0;
    }

    /* ---- Priority badges ---- */
    .badge-high {
        background: rgba(239, 68, 68, 0.12);
        color: #f87171;
        font-weight: 600;
        font-size: 0.75rem;
        padding: 0.2rem 0.65rem;
        border-radius: 999px;
        border: 1px solid rgba(239, 68, 68, 0.2);
        box-shadow: 0 0 12px rgba(239, 68, 68, 0.1);
    }
    .badge-medium {
        background: rgba(245, 158, 11, 0.12);
        color: #fbbf24;
        font-weight: 600;
        font-size: 0.75rem;
        padding: 0.2rem 0.65rem;
        border-radius: 999px;
        border: 1px solid rgba(245, 158, 11, 0.2);
    }
    .badge-low {
        background: rgba(16, 185, 129, 0.12);
        color: #34d399;
        font-weight: 600;
        font-size: 0.75rem;
        padding: 0.2rem 0.65rem;
        border-radius: 999px;
        border: 1px solid rgba(16, 185, 129, 0.2);
    }

    /* ---- Deadline pill ---- */
    .deadline-pill {
        color: #64748b;
        font-size: 0.78rem;
        padding: 0.15rem 0.6rem;
        border-radius: 999px;
        background: rgba(100, 116, 139, 0.1);
        border: 1px solid rgba(100, 116, 139, 0.15);
    }

    /* ---- Topic tags ---- */
    .topic-tag {
        display: inline-block;
        background: rgba(59, 130, 246, 0.1);
        color: #60a5fa;
        font-size: 0.8rem;
        font-weight: 600;
        padding: 0.25rem 0.75rem;
        border-radius: 999px;
        border: 1px solid rgba(59, 130, 246, 0.15);
        margin-bottom: 0.5rem;
        font-family: 'Space Grotesk', sans-serif;
    }

    /* ---- Follow-up card ---- */
    .followup-card {
        background: rgba(17, 24, 39, 0.7);
        backdrop-filter: blur(12px);
        border: 1px solid rgba(59, 130, 246, 0.12);
        border-left: 3px solid #3B82F6;
        border-radius: 14px;
        padding: 1.5rem 1.75rem;
        margin-bottom: 1rem;
        box-shadow: 0 4px 24px rgba(0, 0, 0, 0.2);
    }
    .followup-card .cal-icon {
        font-size: 1.3rem;
        margin-right: 0.5rem;
        vertical-align: middle;
    }

    /* ---- Sidebar ---- */
    section[data-testid="stSidebar"] {
        background: #090b12 !important;
        border-right: 1px solid rgba(59, 130, 246, 0.06);
    }
    section[data-testid="stSidebar"] h1,
    section[data-testid="stSidebar"] h2,
    section[data-testid="stSidebar"] h3 {
        color: #e2e8f0 !important;
    }
    section[data-testid="stSidebar"] p,
    section[data-testid="stSidebar"] span,
    section[data-testid="stSidebar"] label {
        color: #94a3b8 !important;
    }
    section[data-testid="stSidebar"] .stButton > button {
        background: rgba(17, 24, 39, 0.6) !important;
        border: 1px solid rgba(59, 130, 246, 0.08) !important;
        color: #cbd5e1 !important;
        border-radius: 10px !important;
        padding: 0.5rem 0.75rem !important;
        font-size: 0.85rem !important;
        transition: all 0.3s ease !important;
        text-align: left !important;
    }
    section[data-testid="stSidebar"] .stButton > button:hover {
        border-color: rgba(59, 130, 246, 0.2) !important;
        background: rgba(17, 24, 39, 0.9) !important;
    }

    /* ---- Tabs ---- */
    .stTabs [data-baseweb="tab-list"] {
        gap: 0.25rem;
        background: transparent;
        border-bottom: 1px solid rgba(59, 130, 246, 0.08);
        padding-bottom: 0;
    }
    .stTabs [data-baseweb="tab"] {
        border-radius: 0;
        padding: 0.6rem 1.25rem;
        color: #64748b !important;
        font-weight: 500;
        font-size: 0.85rem;
        letter-spacing: 0.06em;
        text-transform: uppercase;
        font-family: 'Space Grotesk', sans-serif;
        background: transparent !important;
        border-bottom: 2px solid transparent;
        transition: all 0.3s ease;
    }
    .stTabs [data-baseweb="tab"]:hover {
        color: #94a3b8 !important;
    }
    .stTabs [aria-selected="true"] {
        color: #14B8A6 !important;
        border-bottom: 2px solid #14B8A6 !important;
        background: transparent !important;
    }
    .stTabs [data-baseweb="tab-highlight"] {
        background-color: #14B8A6 !important;
    }
    .stTabs [data-baseweb="tab-border"] {
        display: none;
    }

    /* ---- Inputs / Textareas ---- */
    .stTextInput > div > div > input,
    .stTextArea > div > div > textarea {
        background: #111827 !important;
        border: 1px solid rgba(59, 130, 246, 0.1) !important;
        border-radius: 12px !important;
        color: #e2e8f0 !important;
        font-family: 'Inter', sans-serif !important;
        transition: all 0.3s ease !important;
    }
    .stTextInput > div > div > input:focus,
    .stTextArea > div > div > textarea:focus {
        border-color: #14B8A6 !important;
        box-shadow: 0 0 0 2px rgba(20, 184, 166, 0.12) !important;
    }
    .stTextInput > div > div > input::placeholder,
    .stTextArea > div > div > textarea::placeholder {
        color: #475569 !important;
    }

    /* ---- Date input ---- */
    .stDateInput > div > div > input {
        background: #111827 !important;
        border: 1px solid rgba(59, 130, 246, 0.1) !important;
        border-radius: 12px !important;
        color: #e2e8f0 !important;
        transition: all 0.3s ease !important;
    }

    /* ---- File uploader ---- */
    .stFileUploader > div {
        background: #111827 !important;
        border: 1px dashed rgba(59, 130, 246, 0.15) !important;
        border-radius: 12px !important;
        transition: all 0.3s ease !important;
    }

    /* ---- Primary button ---- */
    .stButton > button[kind="primary"],
    .stButton > button[data-testid="stBaseButton-primary"] {
        background: linear-gradient(135deg, #3B82F6, #14B8A6) !important;
        border: none !important;
        color: #fff !important;
        border-radius: 12px !important;
        font-weight: 600 !important;
        font-family: 'Space Grotesk', sans-serif !important;
        letter-spacing: 0.02em !important;
        padding: 0.6rem 1.5rem !important;
        transition: all 0.3s ease !important;
        box-shadow: 0 4px 16px rgba(59, 130, 246, 0.2) !important;
    }
    .stButton > button[kind="primary"]:hover,
    .stButton > button[data-testid="stBaseButton-primary"]:hover {
        box-shadow: 0 4px 24px rgba(59, 130, 246, 0.35) !important;
        transform: translateY(-1px);
    }

    /* ---- Download / Export buttons ---- */
    .stDownloadButton > button {
        background: transparent !important;
        border: 1px solid #334155 !important;
        color: #94a3b8 !important;
        border-radius: 999px !important;
        font-weight: 500 !important;
        font-size: 0.85rem !important;
        padding: 0.5rem 1.25rem !important;
        transition: all 0.3s ease !important;
    }
    .stDownloadButton > button:hover {
        background: #1e293b !important;
        border-color: #475569 !important;
        color: #e2e8f0 !important;
    }

    /* ---- Checkbox ---- */
    .stCheckbox > label {
        color: #cbd5e1 !important;
    }
    .stCheckbox > label > div[data-testid="stCheckbox"] > div {
        border-color: #334155 !important;
    }

    /* ---- Expander ---- */
    .streamlit-expanderHeader {
        background: rgba(17, 24, 39, 0.5) !important;
        border: 1px solid rgba(59, 130, 246, 0.08) !important;
        border-radius: 12px !important;
        color: #94a3b8 !important;
        font-family: 'Space Grotesk', sans-serif !important;
    }

    /* ---- Divider ---- */
    hr {
        border-color: rgba(59, 130, 246, 0.06) !important;
    }

    /* ---- Spinner ---- */
    .stSpinner > div {
        border-top-color: #14B8A6 !important;
    }

    /* ---- Info/Success/Warning/Error boxes ---- */
    .stAlert > div {
        background: rgba(17, 24, 39, 0.7) !important;
        border-radius: 12px !important;
        color: #cbd5e1 !important;
    }

    /* ---- Smooth transitions for everything ---- */
    * {
        transition-duration: 0.3s;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# ---------------------------------------------------------------------------
# Session state defaults
# ---------------------------------------------------------------------------
if "history" not in st.session_state:
    st.session_state.history = []
if "current_result" not in st.session_state:
    st.session_state.current_result = None

# ---------------------------------------------------------------------------
# OpenAI helper
# ---------------------------------------------------------------------------
SYSTEM_PROMPT = """You are MeetingMind, an expert meeting-notes analyst.
Given a meeting transcript and optional metadata, return a JSON object with
exactly these keys (no markdown fences, just raw JSON):

{
  "summary": "3-5 sentence summary of the meeting",
  "decisions": ["Decision 1", "Decision 2", ...],
  "action_items": [
    {
      "task": "Description of the task",
      "owner": "Person responsible",
      "deadline": "Deadline or 'TBD'",
      "priority": "High | Medium | Low"
    }
  ],
  "topics": {
    "Category Name": ["Topic 1", "Topic 2"]
  },
  "open_questions": ["Question 1", "Question 2", ...],
  "followup_needed": true or false,
  "followup_agenda": ["Agenda item 1", ...] or []
}

Rules:
- Infer owners and deadlines from context when possible.
- Assign priority based on urgency and impact.
- Categorize topics into logical groups (Engineering, Design, Marketing, etc.).
- If no follow-up is mentioned, set followup_needed to false.
- Return ONLY valid JSON, no extra text.
"""


def analyze_transcript(transcript: str, metadata: dict) -> dict | None:
    """Send the transcript to OpenAI and return structured JSON."""
    api_key = st.session_state.get("api_key", "")
    if not api_key:
        st.error("Please enter your OpenAI API key in the sidebar.")
        return None

    client = OpenAI(api_key=api_key)

    user_content = ""
    if metadata.get("title"):
        user_content += f"Meeting Title: {metadata['title']}\n"
    if metadata.get("date"):
        user_content += f"Date: {metadata['date']}\n"
    if metadata.get("attendees"):
        user_content += f"Attendees: {metadata['attendees']}\n"
    user_content += f"\n--- TRANSCRIPT ---\n{transcript}"

    try:
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": user_content},
            ],
            temperature=0.2,
            max_tokens=2000,
        )
        raw = response.choices[0].message.content.strip()
        # Strip markdown fences if the model adds them
        if raw.startswith("```"):
            raw = raw.split("\n", 1)[1]
        if raw.endswith("```"):
            raw = raw.rsplit("```", 1)[0]
        return json.loads(raw)
    except json.JSONDecodeError:
        st.error("Failed to parse the AI response. Please try again.")
        return None
    except Exception as exc:
        st.error(f"OpenAI API error: {exc}")
        return None


# ---------------------------------------------------------------------------
# Export helpers
# ---------------------------------------------------------------------------
def to_markdown(result: dict, metadata: dict) -> str:
    md = f"# {metadata.get('title', 'Meeting Notes')}\n"
    md += f"**Date:** {metadata.get('date', 'N/A')}  \n"
    md += f"**Attendees:** {metadata.get('attendees', 'N/A')}\n\n"
    md += "---\n\n"

    md += "## Summary\n" + result["summary"] + "\n\n"

    md += "## Key Decisions\n"
    for i, d in enumerate(result["decisions"], 1):
        md += f"{i}. {d}\n"
    md += "\n"

    md += "## Action Items\n"
    md += "| # | Task | Owner | Deadline | Priority |\n"
    md += "|---|------|-------|----------|----------|\n"
    for i, item in enumerate(result["action_items"], 1):
        p = item["priority"]
        emoji = {"High": "Red", "Medium": "Yellow", "Low": "Green"}.get(p, "")
        md += f"| {i} | {item['task']} | {item['owner']} | {item['deadline']} | {emoji} {p} |\n"
    md += "\n"

    md += "## Discussion Topics\n"
    for cat, topics in result["topics"].items():
        md += f"### {cat}\n"
        for t in topics:
            md += f"- {t}\n"
    md += "\n"

    if result["open_questions"]:
        md += "## Open Questions / Parking Lot\n"
        for q in result["open_questions"]:
            md += f"- {q}\n"
        md += "\n"

    if result["followup_needed"]:
        md += "## Follow-up Meeting\n"
        md += "A follow-up meeting is recommended.\n\n**Suggested Agenda:**\n"
        for a in result.get("followup_agenda", []):
            md += f"- {a}\n"
    return md


def to_email(result: dict, metadata: dict) -> str:
    title = metadata.get("title", "Meeting")
    date = metadata.get("date", "N/A")
    attendees = metadata.get("attendees", "team")

    email = f"Subject: Follow-up: {title} ({date})\n\n"
    email += f"Hi {attendees},\n\n"
    email += f"Thank you for attending the \"{title}\" meeting on {date}. "
    email += "Here is a summary of what we discussed and the next steps.\n\n"

    email += "SUMMARY\n" + "-" * 40 + "\n"
    email += result["summary"] + "\n\n"

    email += "KEY DECISIONS\n" + "-" * 40 + "\n"
    for i, d in enumerate(result["decisions"], 1):
        email += f"  {i}. {d}\n"
    email += "\n"

    email += "ACTION ITEMS\n" + "-" * 40 + "\n"
    for i, item in enumerate(result["action_items"], 1):
        email += f"  {i}. [{item['priority']}] {item['task']} -> {item['owner']} (by {item['deadline']})\n"
    email += "\n"

    if result["open_questions"]:
        email += "OPEN QUESTIONS\n" + "-" * 40 + "\n"
        for q in result["open_questions"]:
            email += f"  - {q}\n"
        email += "\n"

    if result["followup_needed"]:
        email += "NEXT MEETING\n" + "-" * 40 + "\n"
        email += "A follow-up meeting is recommended with the following agenda:\n"
        for a in result.get("followup_agenda", []):
            email += f"  - {a}\n"
        email += "\n"

    email += "Best regards,\nMeetingMind\n"
    return email


# ---------------------------------------------------------------------------
# Sidebar
# ---------------------------------------------------------------------------
with st.sidebar:
    st.markdown("### Settings")
    api_key_input = st.text_input(
        "OpenAI API Key",
        type="password",
        placeholder="sk-...",
        help="Your key is never stored on any server.",
    )
    if api_key_input:
        st.session_state["api_key"] = api_key_input

    st.markdown("---")
    st.markdown("### Meeting History")
    if st.session_state.history:
        for idx, entry in enumerate(reversed(st.session_state.history)):
            label = f"{entry['metadata'].get('title', 'Untitled')} - {entry['metadata'].get('date', '')}"
            if st.button(label, key=f"hist_{idx}", use_container_width=True):
                st.session_state.current_result = entry
    else:
        st.caption("No meetings processed yet.")

    st.markdown("---")
    st.caption("Built by **Jaswanthi Boyapati**")

# ---------------------------------------------------------------------------
# Header
# ---------------------------------------------------------------------------
st.markdown(
    """
    <div class="header-banner">
        <div><span class="header-icon">&#128161;</span><h1>MeetingMind</h1></div>
        <p>From transcript to action items in seconds</p>
    </div>
    """,
    unsafe_allow_html=True,
)

# ---------------------------------------------------------------------------
# Input section
# ---------------------------------------------------------------------------
col_input, col_meta = st.columns([3, 2])

with col_input:
    st.markdown("#### Paste Transcript")
    use_sample = st.checkbox("Load sample transcript for demo")
    transcript_text = st.text_area(
        "Meeting transcript or notes",
        value=SAMPLE_TRANSCRIPT.strip() if use_sample else "",
        height=300,
        placeholder="Paste your meeting transcript here...",
        label_visibility="collapsed",
    )
    uploaded = st.file_uploader("Or upload a .txt file", type=["txt"])
    if uploaded:
        transcript_text = uploaded.read().decode("utf-8")

with col_meta:
    st.markdown("#### Meeting Details")
    title = st.text_input("Meeting Title", value="Q1 Product Launch Planning" if use_sample else "")
    date = st.date_input("Date", value=datetime.date.today())
    attendees = st.text_input(
        "Attendees (comma-separated)",
        value="Sarah Chen, Raj Patel, Emily Watson, Marcus Johnson, Lisa Park" if use_sample else "",
    )

    st.markdown("")
    analyze_btn = st.button("Analyze Meeting", type="primary", use_container_width=True)

# ---------------------------------------------------------------------------
# Analysis
# ---------------------------------------------------------------------------
if analyze_btn:
    if not transcript_text.strip():
        st.warning("Please provide a meeting transcript.")
    else:
        metadata = {
            "title": title,
            "date": str(date),
            "attendees": attendees,
        }
        with st.spinner("Analyzing your meeting with AI..."):
            result = analyze_transcript(transcript_text, metadata)
        if result:
            entry = {"result": result, "metadata": metadata}
            st.session_state.current_result = entry
            st.session_state.history.append(entry)

# ---------------------------------------------------------------------------
# Display results
# ---------------------------------------------------------------------------
entry = st.session_state.current_result
if entry:
    result = entry["result"]
    metadata = entry["metadata"]

    st.markdown("---")

    tab_summary, tab_decisions, tab_actions, tab_topics, tab_followup, tab_export = st.tabs(
        ["Summary", "Decisions", "Action Items", "Topics", "Follow-ups", "Export"]
    )

    # -- Summary --
    with tab_summary:
        st.markdown(
            f"""
            <div class="card-summary">
                <h4>Meeting Summary</h4>
                <p>{result['summary']}</p>
            </div>
            """,
            unsafe_allow_html=True,
        )

    # -- Decisions --
    with tab_decisions:
        st.markdown('<h4 style="margin-bottom:1rem;">Key Decisions Made</h4>', unsafe_allow_html=True)
        for i, d in enumerate(result["decisions"], 1):
            st.markdown(
                f'<div class="card-decision">'
                f'<span class="decision-check">&#10003;</span>'
                f'<span class="decision-number">#{i}</span>'
                f'<span class="decision-text">{d}</span>'
                f'</div>',
                unsafe_allow_html=True,
            )

    # -- Action Items --
    with tab_actions:
        st.markdown("#### Action Items Checklist")
        for i, item in enumerate(result["action_items"]):
            priority = item.get("priority", "Medium")
            badge = {"High": "badge-high", "Medium": "badge-medium", "Low": "badge-low"}.get(priority, "badge-medium")

            # Owner initials avatar
            owner = item.get("owner", "??")
            initials = "".join(w[0].upper() for w in owner.split() if w)[:2]
            deadline = item.get("deadline", "TBD")

            col_check, col_detail = st.columns([0.05, 0.95])
            with col_check:
                st.checkbox("", key=f"action_{i}", label_visibility="collapsed")
            with col_detail:
                st.markdown(
                    f'<span class="avatar">{initials}</span> '
                    f'<strong style="color:#e2e8f0;">{item["task"]}</strong> &nbsp; '
                    f'<span class="{badge}">{priority}</span> &nbsp; '
                    f'<span class="deadline-pill">{deadline}</span> &nbsp; '
                    f'<span style="color:#64748b;font-size:0.82rem;">Owner: {owner}</span>',
                    unsafe_allow_html=True,
                )

    # -- Topics --
    with tab_topics:
        for cat, topics in result.get("topics", {}).items():
            st.markdown(f'<span class="topic-tag">{cat}</span>', unsafe_allow_html=True)
            topic_html = '<div class="card" style="margin-top:0.25rem;">'
            for t in topics:
                topic_html += f'<p style="margin:0.35rem 0;color:#94a3b8;">&#8226; {t}</p>'
            topic_html += '</div>'
            st.markdown(topic_html, unsafe_allow_html=True)

        if result.get("open_questions"):
            st.markdown('<span class="topic-tag" style="background:rgba(245,158,11,0.1);color:#fbbf24;border-color:rgba(245,158,11,0.15);">Open Questions</span>', unsafe_allow_html=True)
            oq_html = '<div class="card" style="margin-top:0.25rem;">'
            for q in result["open_questions"]:
                oq_html += f'<p style="margin:0.35rem 0;color:#94a3b8;">&#8226; {q}</p>'
            oq_html += '</div>'
            st.markdown(oq_html, unsafe_allow_html=True)

    # -- Follow-ups --
    with tab_followup:
        if result.get("followup_needed"):
            agenda_html = '<div class="followup-card">'
            agenda_html += '<h4><span class="cal-icon">&#128197;</span> Follow-up Meeting Recommended</h4>'
            if result.get("followup_agenda"):
                agenda_html += '<p style="color:#64748b;font-size:0.85rem;margin-bottom:0.75rem;">Suggested Agenda</p>'
                for a in result["followup_agenda"]:
                    agenda_html += f'<p style="margin:0.4rem 0;color:#cbd5e1;">&#8226; {a}</p>'
            agenda_html += '</div>'
            st.markdown(agenda_html, unsafe_allow_html=True)
        else:
            st.markdown(
                '<div class="card" style="border-left:3px solid #3B82F6;">'
                '<p style="color:#94a3b8;">No follow-up meeting appears to be needed based on the transcript.</p>'
                '</div>',
                unsafe_allow_html=True,
            )

    # -- Export --
    with tab_export:
        st.markdown("#### Download Your Notes")
        exp_col1, exp_col2, exp_col3 = st.columns(3)
        with exp_col1:
            md_content = to_markdown(result, metadata)
            st.download_button(
                "Download Markdown",
                data=md_content,
                file_name="meeting_notes.md",
                mime="text/markdown",
                use_container_width=True,
            )
        with exp_col2:
            json_content = json.dumps({"metadata": metadata, "analysis": result}, indent=2)
            st.download_button(
                "Download JSON",
                data=json_content,
                file_name="meeting_notes.json",
                mime="application/json",
                use_container_width=True,
            )
        with exp_col3:
            email_content = to_email(result, metadata)
            st.download_button(
                "Download Email Draft",
                data=email_content,
                file_name="meeting_followup_email.txt",
                mime="text/plain",
                use_container_width=True,
            )

        st.markdown("---")
        with st.expander("Preview Markdown"):
            st.markdown(md_content)
        with st.expander("Preview Email Draft"):
            st.text(email_content)
