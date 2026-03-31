"""
AI Flashcard Generator
A Streamlit app that uses OpenAI to generate study flashcards from text or topics.
Built by Jaswanthi Boyapati.
"""

import csv
import io
import json
import random
from datetime import datetime

import streamlit as st
from openai import OpenAI
from dotenv import load_dotenv
import os

load_dotenv()

# ---------------------------------------------------------------------------
# Page config & custom CSS
# ---------------------------------------------------------------------------
st.set_page_config(
    page_title="AI Flashcard Generator",
    page_icon="🧠",
    layout="wide",
)

CUSTOM_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Nunito:wght@400;600;700;800&family=Space+Grotesk:wght@400;500;600;700&display=swap');

:root {
    --bg-primary: #0f0d12;
    --bg-card: rgba(255,255,255,0.04);
    --bg-card-hover: rgba(255,255,255,0.07);
    --bg-sidebar: #0d0b12;
    --bg-input: #1a1825;
    --amber: #F59E0B;
    --amber-dim: rgba(245,158,11,0.15);
    --green: #10B981;
    --green-dim: rgba(16,185,129,0.15);
    --red: #EF4444;
    --text-primary: #e8e4ef;
    --text-muted: #94a3b8;
    --text-heading: #f1eff5;
    --glass-border: rgba(255,255,255,0.08);
    --radius: 20px;
    --radius-sm: 12px;
    --transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
}

html, body, [class*="st-"] {
    font-family: 'Nunito', sans-serif !important;
    color: var(--text-primary);
}

h1, h2, h3, h4, h5, h6 {
    font-family: 'Space Grotesk', sans-serif !important;
}

/* Background */
.stApp, .stApp > header {
    background: var(--bg-primary) !important;
    background-image: radial-gradient(ellipse 80% 60% at 50% 0%, rgba(245,158,11,0.06) 0%, transparent 70%),
                      radial-gradient(ellipse 60% 50% at 80% 100%, rgba(16,185,129,0.04) 0%, transparent 60%) !important;
}

.main .block-container {
    max-width: 960px;
    padding-top: 2rem;
}

/* Header */
.app-header {
    text-align: center;
    padding: 2rem 0 1rem;
}
.app-header .icon {
    font-size: 2.8rem;
    margin-bottom: 0.3rem;
    display: block;
}
.app-header h1 {
    font-family: 'Space Grotesk', sans-serif;
    font-size: 2.6rem;
    font-weight: 700;
    background: linear-gradient(135deg, #F59E0B 0%, #10B981 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
    margin-bottom: 0.3rem;
    line-height: 1.2;
}
.app-header p {
    color: var(--text-muted);
    font-size: 1.1rem;
    font-weight: 400;
    margin: 0;
}

/* Flashcard */
.flashcard {
    background: var(--bg-card);
    backdrop-filter: blur(16px);
    -webkit-backdrop-filter: blur(16px);
    border: 1px solid var(--glass-border);
    border-left: 4px solid var(--amber);
    border-radius: var(--radius);
    padding: 2.5rem 2rem;
    text-align: center;
    min-height: 200px;
    display: flex;
    flex-direction: column;
    justify-content: center;
    margin: 1rem 0;
    box-shadow: 0 8px 32px rgba(0,0,0,0.3), inset 0 1px 0 rgba(255,255,255,0.05);
    transition: var(--transition);
}
.flashcard:hover {
    transform: translateY(-3px);
    box-shadow: 0 12px 40px rgba(0,0,0,0.4), inset 0 1px 0 rgba(255,255,255,0.06);
    background: var(--bg-card-hover);
}
.flashcard.answer {
    border-left-color: var(--green);
    background: rgba(16,185,129,0.03);
}
.flashcard .label {
    font-family: 'Space Grotesk', sans-serif;
    font-size: 0.75rem;
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: 2px;
    color: var(--amber);
    margin-bottom: 1rem;
}
.flashcard.answer .label {
    color: var(--green);
}
.flashcard .content {
    font-size: 1.3rem;
    color: var(--text-heading);
    line-height: 1.7;
    font-weight: 600;
}

/* Progress bar override */
.stProgress > div > div > div > div {
    background: linear-gradient(90deg, var(--amber) 0%, var(--green) 100%) !important;
    border-radius: 20px !important;
}
.stProgress > div > div > div {
    background: rgba(255,255,255,0.06) !important;
    border-radius: 20px !important;
}

/* Sidebar */
section[data-testid="stSidebar"] {
    background: var(--bg-sidebar) !important;
    border-right: 1px solid rgba(255,255,255,0.05) !important;
}
section[data-testid="stSidebar"] h1,
section[data-testid="stSidebar"] h2,
section[data-testid="stSidebar"] h3 {
    font-family: 'Space Grotesk', sans-serif !important;
    color: var(--text-heading) !important;
}
section[data-testid="stSidebar"] .stMarkdown p,
section[data-testid="stSidebar"] .stMarkdown li {
    color: var(--text-muted) !important;
}

/* Stat cards in sidebar */
.stat-card {
    background: rgba(255,255,255,0.04);
    backdrop-filter: blur(12px);
    border: 1px solid var(--glass-border);
    border-radius: var(--radius-sm);
    padding: 0.9rem 1rem;
    margin-bottom: 0.6rem;
    display: flex;
    align-items: center;
    gap: 0.8rem;
    transition: var(--transition);
}
.stat-card:hover {
    background: rgba(255,255,255,0.07);
}
.stat-card .stat-icon {
    font-size: 1.3rem;
    width: 36px;
    height: 36px;
    display: flex;
    align-items: center;
    justify-content: center;
    border-radius: 10px;
    flex-shrink: 0;
}
.stat-card .stat-icon.amber { background: var(--amber-dim); }
.stat-card .stat-icon.green { background: var(--green-dim); }
.stat-card .stat-icon.blue { background: rgba(59,130,246,0.15); }
.stat-card .stat-info { display: flex; flex-direction: column; }
.stat-card .num {
    font-family: 'Space Grotesk', sans-serif;
    font-size: 1.4rem;
    font-weight: 700;
    color: var(--text-heading);
    line-height: 1.2;
}
.stat-card .desc {
    font-size: 0.78rem;
    color: var(--text-muted);
    font-weight: 600;
}

/* Topic history in sidebar */
.topic-entry {
    display: flex;
    align-items: center;
    gap: 0.5rem;
    padding: 0.4rem 0.6rem;
    margin-bottom: 0.3rem;
    border-radius: 8px;
    background: rgba(255,255,255,0.03);
    transition: var(--transition);
    font-size: 0.85rem;
    color: var(--text-muted);
}
.topic-entry:hover { background: rgba(255,255,255,0.06); }
.topic-dot {
    width: 7px;
    height: 7px;
    border-radius: 50%;
    background: var(--amber);
    flex-shrink: 0;
}

/* Input styling */
.stTextArea textarea, .stTextInput input {
    background: var(--bg-input) !important;
    border: 1px solid rgba(255,255,255,0.08) !important;
    border-radius: var(--radius-sm) !important;
    color: var(--text-primary) !important;
    transition: var(--transition);
}
.stTextArea textarea:focus, .stTextInput input:focus {
    border-color: var(--amber) !important;
    box-shadow: 0 0 0 2px rgba(245,158,11,0.2) !important;
}

/* Buttons */
.stButton > button {
    border-radius: var(--radius-sm) !important;
    font-family: 'Space Grotesk', sans-serif !important;
    font-weight: 600 !important;
    transition: var(--transition) !important;
    border: 1px solid rgba(255,255,255,0.1) !important;
}
.stButton > button[kind="primary"],
.stButton > button[data-testid="stBaseButton-primary"] {
    background: linear-gradient(135deg, var(--amber), #d97706) !important;
    color: #0f0d12 !important;
    border: none !important;
    font-weight: 700 !important;
}
.stButton > button[kind="primary"]:hover,
.stButton > button[data-testid="stBaseButton-primary"]:hover {
    background: linear-gradient(135deg, #fbbf24, var(--amber)) !important;
    box-shadow: 0 4px 20px rgba(245,158,11,0.3) !important;
    transform: translateY(-1px);
}

/* Download / export buttons */
.stDownloadButton > button {
    background: transparent !important;
    border: 1px solid rgba(255,255,255,0.15) !important;
    border-radius: 30px !important;
    color: var(--text-muted) !important;
    font-family: 'Space Grotesk', sans-serif !important;
    font-weight: 600 !important;
    transition: var(--transition) !important;
}
.stDownloadButton > button:hover {
    background: rgba(255,255,255,0.08) !important;
    border-color: var(--amber) !important;
    color: var(--amber) !important;
}

/* Tabs */
.stTabs [data-baseweb="tab-list"] {
    gap: 0.5rem;
    background: transparent;
}
.stTabs [data-baseweb="tab"] {
    background: rgba(255,255,255,0.04) !important;
    border-radius: var(--radius-sm) !important;
    color: var(--text-muted) !important;
    font-family: 'Space Grotesk', sans-serif !important;
    font-weight: 600 !important;
    border: 1px solid rgba(255,255,255,0.06) !important;
    transition: var(--transition);
}
.stTabs [aria-selected="true"] {
    background: var(--amber-dim) !important;
    color: var(--amber) !important;
    border-color: rgba(245,158,11,0.3) !important;
}
.stTabs [data-baseweb="tab-highlight"] {
    display: none !important;
}
.stTabs [data-baseweb="tab-border"] {
    display: none !important;
}

/* Selectbox & slider */
.stSelectbox > div > div,
.stSlider > div {
    color: var(--text-primary) !important;
}

/* Dividers */
hr {
    border-color: rgba(255,255,255,0.06) !important;
}

/* Labels */
.stMarkdown label, .stTextArea label, .stTextInput label, .stSelectbox label, .stSlider label {
    color: var(--text-muted) !important;
}

/* Difficulty badges */
.badge {
    display: inline-block;
    padding: 0.2rem 0.8rem;
    border-radius: 30px;
    font-size: 0.75rem;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 1px;
}
.badge-beginner { background: var(--green-dim); color: var(--green); }
.badge-intermediate { background: var(--amber-dim); color: var(--amber); }
.badge-advanced { background: rgba(239,68,68,0.15); color: var(--red); }

/* Toggle */
.stToggle label span {
    color: var(--text-muted) !important;
}

/* Footer */
.app-footer {
    text-align: center;
    color: var(--text-muted);
    font-size: 0.82rem;
    padding: 1rem 0;
    opacity: 0.7;
}
.app-footer strong { color: var(--text-primary); }
</style>
"""
st.markdown(CUSTOM_CSS, unsafe_allow_html=True)

# ---------------------------------------------------------------------------
# Session-state defaults
# ---------------------------------------------------------------------------
DEFAULTS = {
    "flashcards": [],
    "current_index": 0,
    "show_answer": False,
    "study_mode": False,
    "results": {},          # index -> True/False
    "shuffled_order": [],
    "topic_history": [],
    "total_generated": 0,
    "total_correct": 0,
    "total_reviewed": 0,
}
for k, v in DEFAULTS.items():
    if k not in st.session_state:
        st.session_state[k] = v if not isinstance(v, (list, dict)) else type(v)(v)

# ---------------------------------------------------------------------------
# Pre-loaded example topics
# ---------------------------------------------------------------------------
EXAMPLE_TOPICS = {
    "Python Data Structures": (
        "Generate flashcards covering Python data structures including lists, "
        "tuples, sets, dictionaries, deques, heaps, and their time complexities."
    ),
    "AWS Services Overview": (
        "Generate flashcards about core AWS services: EC2, S3, Lambda, RDS, "
        "DynamoDB, SQS, SNS, IAM, CloudFormation, and their primary use cases."
    ),
    "Machine Learning Basics": (
        "Generate flashcards on fundamental machine learning concepts: "
        "supervised vs unsupervised learning, bias-variance tradeoff, "
        "overfitting, cross-validation, common algorithms, and evaluation metrics."
    ),
}

# ---------------------------------------------------------------------------
# OpenAI helper
# ---------------------------------------------------------------------------

def get_openai_client() -> OpenAI | None:
    """Return an OpenAI client if a key is available."""
    api_key = os.getenv("OPENAI_API_KEY") or st.session_state.get("openai_key")
    if not api_key:
        return None
    return OpenAI(api_key=api_key)


def generate_flashcards(
    client: OpenAI,
    source_text: str,
    topic: str,
    num_cards: int,
    difficulty: str,
    card_style: str,
) -> list[dict]:
    """Call OpenAI to produce flashcards as structured JSON."""

    style_instruction = {
        "Q&A": "Each card should have a clear question and a concise answer.",
        "Fill-in-the-blank": (
            "Each card's question should be a sentence with a key term replaced "
            "by '______'. The answer is the missing term."
        ),
        "True/False": (
            "Each card's question should be a statement that is either true or "
            "false. The answer should be 'True' or 'False' followed by a brief "
            "explanation."
        ),
        "Mixed": (
            "Use a mix of Q&A, fill-in-the-blank, and true/false styles across "
            "the cards."
        ),
    }[card_style]

    if source_text.strip():
        content_block = (
            f"Use the following source text to create the flashcards:\n\n"
            f"---\n{source_text[:8000]}\n---"
        )
    else:
        content_block = f"Create flashcards about the topic: {topic}"

    prompt = f"""You are an expert educator and study-aid creator.

{content_block}

Requirements:
- Generate exactly {num_cards} flashcards.
- Difficulty level: {difficulty}.
- Style: {style_instruction}
- Return ONLY a JSON array. Each element must have exactly two keys:
  "question" (string) and "answer" (string).
- No markdown fences, no extra text, just the JSON array.
"""

    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{"role": "user", "content": prompt}],
        temperature=0.7,
        max_tokens=4000,
    )

    raw = response.choices[0].message.content.strip()
    # Strip markdown fences if model added them anyway
    if raw.startswith("```"):
        raw = raw.split("\n", 1)[1]
    if raw.endswith("```"):
        raw = raw.rsplit("```", 1)[0]
    raw = raw.strip()

    cards = json.loads(raw)
    return cards


# ---------------------------------------------------------------------------
# Export helpers
# ---------------------------------------------------------------------------

def cards_to_csv(cards: list[dict]) -> str:
    buf = io.StringIO()
    writer = csv.writer(buf, delimiter="\t")
    for c in cards:
        writer.writerow([c["question"], c["answer"]])
    return buf.getvalue()


def cards_to_json(cards: list[dict]) -> str:
    return json.dumps(cards, indent=2, ensure_ascii=False)


def cards_to_text(cards: list[dict]) -> str:
    lines = []
    for i, c in enumerate(cards, 1):
        lines.append(f"Card {i}")
        lines.append(f"  Q: {c['question']}")
        lines.append(f"  A: {c['answer']}")
        lines.append("")
    return "\n".join(lines)


# ---------------------------------------------------------------------------
# Sidebar
# ---------------------------------------------------------------------------

with st.sidebar:
    st.markdown("### Settings")
    user_key = st.text_input(
        "OpenAI API Key",
        type="password",
        placeholder="sk-...",
        help="Stored only in this session.",
    )
    if user_key:
        st.session_state["openai_key"] = user_key

    st.divider()
    st.markdown("### Study Stats")

    st.markdown(
        f"""
        <div class="stat-card">
            <div class="stat-icon amber">&#x1F4CB;</div>
            <div class="stat-info">
                <div class="num">{st.session_state['total_generated']}</div>
                <div class="desc">Cards generated</div>
            </div>
        </div>
        <div class="stat-card">
            <div class="stat-icon blue">&#x1F4D6;</div>
            <div class="stat-info">
                <div class="num">{st.session_state['total_reviewed']}</div>
                <div class="desc">Cards reviewed</div>
            </div>
        </div>
        <div class="stat-card">
            <div class="stat-icon green">&#x2705;</div>
            <div class="stat-info">
                <div class="num">{st.session_state['total_correct']}</div>
                <div class="desc">Marked correct</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    if st.session_state["topic_history"]:
        st.divider()
        st.markdown("### Topic History")
        for entry in reversed(st.session_state["topic_history"][-10:]):
            st.markdown(
                f'<div class="topic-entry"><span class="topic-dot"></span>{entry}</div>',
                unsafe_allow_html=True,
            )


# ---------------------------------------------------------------------------
# Header
# ---------------------------------------------------------------------------

st.markdown(
    """
    <div class="app-header">
        <span class="icon">&#x1F9E0;&#x1F4D6;</span>
        <h1>AI Flashcard Generator</h1>
        <p>Turn anything into study cards</p>
    </div>
    """,
    unsafe_allow_html=True,
)

# ---------------------------------------------------------------------------
# Input section
# ---------------------------------------------------------------------------

tab_text, tab_topic, tab_examples = st.tabs(
    ["Paste Text", "Enter a Topic", "Example Topics"]
)

with tab_text:
    source_text = st.text_area(
        "Paste an article, textbook chapter, or notes:",
        height=180,
        placeholder="Paste your study material here...",
    )

with tab_topic:
    topic_input = st.text_input(
        "Topic to generate cards from:",
        placeholder="e.g., Photosynthesis, SQL Joins, Neural Networks",
    )

with tab_examples:
    example_choice = st.selectbox(
        "Pick a pre-loaded topic:", ["-- select --"] + list(EXAMPLE_TOPICS.keys())
    )

col_a, col_b, col_c = st.columns(3)
with col_a:
    num_cards = st.slider("Number of flashcards", 5, 30, 10)
with col_b:
    difficulty = st.selectbox("Difficulty", ["Beginner", "Intermediate", "Advanced"])
with col_c:
    card_style = st.selectbox("Card style", ["Q&A", "Fill-in-the-blank", "True/False", "Mixed"])

generate_clicked = st.button("Generate Flashcards", type="primary", use_container_width=True)

# ---------------------------------------------------------------------------
# Generation logic
# ---------------------------------------------------------------------------

if generate_clicked:
    client = get_openai_client()
    if client is None:
        st.error("Please provide your OpenAI API key in the sidebar to generate flashcards.")
    else:
        # Determine content source
        final_text = ""
        final_topic = ""
        if source_text and source_text.strip():
            final_text = source_text
            label = source_text[:60].replace("\n", " ") + "..."
        elif topic_input and topic_input.strip():
            final_topic = topic_input
            label = topic_input
        elif example_choice and example_choice != "-- select --":
            final_text = EXAMPLE_TOPICS[example_choice]
            label = example_choice
        else:
            st.warning("Please paste text, enter a topic, or select an example first.")
            st.stop()

        with st.spinner("Generating flashcards..."):
            try:
                cards = generate_flashcards(
                    client, final_text, final_topic, num_cards, difficulty, card_style
                )
                st.session_state["flashcards"] = cards
                st.session_state["current_index"] = 0
                st.session_state["show_answer"] = False
                st.session_state["study_mode"] = False
                st.session_state["results"] = {}
                st.session_state["shuffled_order"] = list(range(len(cards)))
                st.session_state["total_generated"] += len(cards)
                st.session_state["topic_history"].append(label)
                st.rerun()
            except json.JSONDecodeError:
                st.error(
                    "The AI response was not valid JSON. Please try again."
                )
            except Exception as exc:
                st.error(f"Error generating flashcards: {exc}")

# ---------------------------------------------------------------------------
# Flashcard viewer
# ---------------------------------------------------------------------------

cards = st.session_state["flashcards"]

if cards:
    st.divider()

    # Controls row
    ctrl_left, ctrl_mid, ctrl_right = st.columns([1, 1, 1])
    with ctrl_left:
        study_toggle = st.toggle("Study Mode", value=st.session_state["study_mode"])
        if study_toggle != st.session_state["study_mode"]:
            st.session_state["study_mode"] = study_toggle
            if study_toggle:
                order = list(range(len(cards)))
                random.shuffle(order)
                st.session_state["shuffled_order"] = order
                st.session_state["current_index"] = 0
                st.session_state["results"] = {}
                st.session_state["show_answer"] = False
                st.rerun()
    with ctrl_mid:
        if st.session_state["study_mode"] and st.session_state["results"]:
            correct = sum(1 for v in st.session_state["results"].values() if v)
            total = len(st.session_state["results"])
            st.markdown(
                f"**Score: {correct}/{total}**"
            )
            st.progress(correct / len(cards))

    # Determine display order
    order = (
        st.session_state["shuffled_order"]
        if st.session_state["study_mode"]
        else list(range(len(cards)))
    )
    idx = st.session_state["current_index"]
    card_idx = order[idx]
    card = cards[card_idx]

    # Progress
    st.markdown(
        f"<p style='text-align:center;color:#94a3b8;font-family:Space Grotesk,sans-serif;font-weight:600;letter-spacing:1px;font-size:0.85rem;'>Card {idx + 1} of {len(cards)}</p>",
        unsafe_allow_html=True,
    )
    st.progress((idx + 1) / len(cards))

    # Question card
    st.markdown(
        f"""
        <div class="flashcard">
            <div class="label">Question</div>
            <div class="content">{card['question']}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # Flip button
    flip_col1, flip_col2, flip_col3 = st.columns([1, 2, 1])
    with flip_col2:
        if st.button(
            "Hide Answer" if st.session_state["show_answer"] else "Show Answer",
            use_container_width=True,
        ):
            st.session_state["show_answer"] = not st.session_state["show_answer"]
            st.rerun()

    # Answer card
    if st.session_state["show_answer"]:
        st.markdown(
            f"""
            <div class="flashcard answer">
                <div class="label">Answer</div>
                <div class="content">{card['answer']}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        # Study-mode scoring buttons
        if st.session_state["study_mode"]:
            sc1, sc2, sc3 = st.columns([1, 2, 1])
            with sc2:
                got_left, got_right = st.columns(2)
                with got_left:
                    if st.button("\u2714 Got it right", use_container_width=True, type="primary"):
                        st.session_state["results"][card_idx] = True
                        st.session_state["total_correct"] += 1
                        st.session_state["total_reviewed"] += 1
                        # auto-advance
                        if idx + 1 < len(cards):
                            st.session_state["current_index"] += 1
                            st.session_state["show_answer"] = False
                        st.rerun()
                with got_right:
                    if st.button("\u2718 Got it wrong", use_container_width=True):
                        st.session_state["results"][card_idx] = False
                        st.session_state["total_reviewed"] += 1
                        if idx + 1 < len(cards):
                            st.session_state["current_index"] += 1
                            st.session_state["show_answer"] = False
                        st.rerun()

    # Navigation
    nav1, nav2, nav3 = st.columns([1, 2, 1])
    with nav1:
        if st.button("\u2190 Previous", use_container_width=True, disabled=(idx == 0)):
            st.session_state["current_index"] -= 1
            st.session_state["show_answer"] = False
            st.rerun()
    with nav3:
        if st.button("Next \u2192", use_container_width=True, disabled=(idx >= len(cards) - 1)):
            st.session_state["current_index"] += 1
            st.session_state["show_answer"] = False
            st.rerun()

    # Study-mode summary
    if st.session_state["study_mode"] and len(st.session_state["results"]) == len(cards):
        st.divider()
        correct = sum(1 for v in st.session_state["results"].values() if v)
        pct = int(correct / len(cards) * 100)
        st.success(f"Study session complete! You scored **{correct}/{len(cards)}** ({pct}%).")
        if st.button("Restart Study Session"):
            order = list(range(len(cards)))
            random.shuffle(order)
            st.session_state["shuffled_order"] = order
            st.session_state["current_index"] = 0
            st.session_state["results"] = {}
            st.session_state["show_answer"] = False
            st.rerun()

    # ---------------------------------------------------------------------------
    # Export section
    # ---------------------------------------------------------------------------
    st.divider()
    st.markdown("### Export Flashcards")
    exp1, exp2, exp3 = st.columns(3)
    with exp1:
        st.download_button(
            "\u2B07 Download CSV (Anki)",
            data=cards_to_csv(cards),
            file_name="flashcards.csv",
            mime="text/csv",
            use_container_width=True,
        )
    with exp2:
        st.download_button(
            "\u2B07 Download JSON",
            data=cards_to_json(cards),
            file_name="flashcards.json",
            mime="application/json",
            use_container_width=True,
        )
    with exp3:
        st.download_button(
            "\u2B07 Download Text",
            data=cards_to_text(cards),
            file_name="flashcards.txt",
            mime="text/plain",
            use_container_width=True,
        )

# ---------------------------------------------------------------------------
# Footer
# ---------------------------------------------------------------------------
st.markdown("---")
st.markdown(
    '<div class="app-footer">'
    'Built by <strong>Jaswanthi Boyapati</strong> &mdash; AI Flashcard Generator'
    '</div>',
    unsafe_allow_html=True,
)
