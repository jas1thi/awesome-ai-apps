"""
AI Mock Interviewer - Streamlit App
Built by Jaswanthi Boyapati

An AI-powered mock interview simulator for practicing technical, coding,
system design, and behavioral interviews at top tech companies.
"""

import os
import time
import random
import json
from datetime import datetime

import streamlit as st
from openai import OpenAI
from dotenv import load_dotenv

from questions import get_questions, get_all_categories, get_all_difficulties

load_dotenv()

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

ROLES = [
    "ML Engineer",
    "Data Scientist",
    "AI Engineer",
    "Software Engineer",
    "Forward Deployed Engineer",
]

COMPANIES = [
    "Google",
    "Amazon",
    "Meta",
    "Apple",
    "Anthropic",
    "Palantir",
    "Capital One",
    "Generic FAANG",
]

INTERVIEW_TYPES = get_all_categories()
DIFFICULTIES = get_all_difficulties()

# ---------------------------------------------------------------------------
# Custom CSS
# ---------------------------------------------------------------------------

CUSTOM_CSS = """
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Space+Grotesk:wght@500;600;700&display=swap');

    /* ---- Base & Background ---- */
    .stApp {
        font-family: 'Inter', sans-serif;
        background: #0a0a14;
        background-image: radial-gradient(ellipse at 50% 0%, rgba(59,130,246,0.08) 0%, transparent 60%);
    }

    html, body, [data-testid="stAppViewContainer"], [data-testid="stHeader"] {
        background: #0a0a14 !important;
        color: #e2e8f0;
    }

    h1, h2, h3, h4, h5, h6 {
        font-family: 'Space Grotesk', sans-serif !important;
        color: #f1f5f9 !important;
    }

    p, li, span, label, div {
        color: #cbd5e1;
    }

    /* ---- Header / Banner ---- */
    .main-header {
        text-align: center;
        padding: 2.5rem 0 1rem 0;
    }

    .main-header .header-icon {
        font-size: 2.4rem;
        margin-bottom: 0.4rem;
        display: block;
    }

    .main-header h1 {
        font-family: 'Space Grotesk', sans-serif !important;
        background: linear-gradient(135deg, #3B82F6 0%, #06B6D4 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
        font-size: 2.8rem;
        font-weight: 700;
        margin-bottom: 0.3rem;
        letter-spacing: -0.02em;
    }

    .main-header p {
        color: #64748b;
        font-size: 1.05rem;
        margin-top: 0;
    }

    /* ---- Chat Messages ---- */
    div[data-testid="stChatMessage"] {
        border-radius: 14px !important;
        transition: all 0.3s ease;
    }

    div[data-testid="stChatMessage"]:has([data-testid="chatAvatarIcon-assistant"]) {
        background: rgba(59,130,246,0.08) !important;
        border-left: 3px solid #3B82F6 !important;
        border-radius: 14px !important;
        backdrop-filter: blur(8px);
    }

    div[data-testid="stChatMessage"]:has([data-testid="chatAvatarIcon-user"]) {
        background: rgba(16,185,129,0.08) !important;
        border-left: 3px solid #10B981 !important;
        border-radius: 14px !important;
        backdrop-filter: blur(8px);
    }

    /* ---- Score / Feedback Cards ---- */
    .score-card {
        background: rgba(59,130,246,0.06);
        border: 1px solid rgba(59,130,246,0.2);
        border-radius: 14px;
        padding: 1.4rem;
        margin: 0.8rem 0;
        backdrop-filter: blur(12px);
        text-align: center;
    }

    .score-card .score-number {
        font-family: 'Space Grotesk', sans-serif;
        font-size: 2.8rem;
        font-weight: 700;
        line-height: 1;
    }

    .score-card .score-label {
        font-size: 0.75rem;
        text-transform: uppercase;
        letter-spacing: 0.1em;
        color: #64748b;
        margin-top: 0.3rem;
    }

    .score-card h3 {
        margin: 0 0 0.5rem 0;
        color: #93c5fd !important;
    }

    .feedback-good {
        background: rgba(16,185,129,0.08);
        border-left: 4px solid #10b981;
        padding: 0.9rem 1.1rem;
        border-radius: 0 14px 14px 0;
        margin: 0.5rem 0;
        backdrop-filter: blur(8px);
    }

    .feedback-improve {
        background: rgba(245,158,11,0.08);
        border-left: 4px solid #f59e0b;
        padding: 0.9rem 1.1rem;
        border-radius: 0 14px 14px 0;
        margin: 0.5rem 0;
        backdrop-filter: blur(8px);
    }

    .feedback-model {
        background: rgba(139,92,246,0.08);
        border-left: 4px solid #8b5cf6;
        padding: 0.9rem 1.1rem;
        border-radius: 0 14px 14px 0;
        margin: 0.5rem 0;
        backdrop-filter: blur(8px);
    }

    .feedback-good strong, .feedback-improve strong, .feedback-model strong {
        color: #f1f5f9;
    }

    /* ---- Metric Boxes ---- */
    .metric-box {
        background: rgba(255,255,255,0.04);
        border: 1px solid rgba(255,255,255,0.08);
        border-radius: 12px;
        padding: 1.1rem;
        text-align: center;
        backdrop-filter: blur(10px);
        transition: all 0.3s ease;
    }

    .metric-box:hover {
        border-color: rgba(59,130,246,0.3);
        background: rgba(59,130,246,0.06);
    }

    .metric-box .value {
        font-family: 'Space Grotesk', sans-serif;
        font-size: 1.8rem;
        font-weight: 700;
        background: linear-gradient(135deg, #3B82F6, #06B6D4);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
    }

    .metric-box .label {
        font-size: 0.78rem;
        color: #64748b;
        text-transform: uppercase;
        letter-spacing: 0.06em;
    }

    /* ---- Report Card ---- */
    .report-card {
        background: rgba(255,255,255,0.03);
        border: 1px solid rgba(59,130,246,0.2);
        border-radius: 18px;
        padding: 0;
        margin: 1rem 0;
        overflow: hidden;
        backdrop-filter: blur(12px);
    }

    .report-card-header {
        background: linear-gradient(135deg, #3B82F6, #06B6D4);
        padding: 1.2rem 2rem;
        text-align: center;
    }

    .report-card-header h2 {
        color: #ffffff !important;
        margin: 0;
        font-size: 1.4rem;
    }

    .report-card-body {
        padding: 2rem;
    }

    .overall-score-circle {
        width: 100px;
        height: 100px;
        border-radius: 50%;
        display: flex;
        align-items: center;
        justify-content: center;
        margin: 0 auto 0.8rem auto;
        font-family: 'Space Grotesk', sans-serif;
        font-size: 2.2rem;
        font-weight: 700;
        border: 3px solid;
    }

    /* ---- Verdict Badges ---- */
    .verdict-badge {
        display: inline-block;
        padding: 0.45rem 1.6rem;
        border-radius: 999px;
        font-family: 'Space Grotesk', sans-serif;
        font-weight: 600;
        font-size: 1.1rem;
        letter-spacing: 0.02em;
    }

    .verdict-strong-hire {
        background: rgba(16,185,129,0.15);
        color: #10b981;
        border: 1px solid rgba(16,185,129,0.3);
        box-shadow: 0 0 20px rgba(16,185,129,0.2);
    }

    .verdict-lean-hire {
        background: rgba(234,179,8,0.15);
        color: #eab308;
        border: 1px solid rgba(234,179,8,0.3);
        box-shadow: 0 0 20px rgba(234,179,8,0.2);
    }

    .verdict-needs-practice {
        background: rgba(249,115,22,0.15);
        color: #f97316;
        border: 1px solid rgba(249,115,22,0.3);
        box-shadow: 0 0 20px rgba(249,115,22,0.2);
    }

    .verdict-more-prep {
        background: rgba(239,68,68,0.15);
        color: #ef4444;
        border: 1px solid rgba(239,68,68,0.3);
        box-shadow: 0 0 20px rgba(239,68,68,0.2);
    }

    /* ---- Sidebar ---- */
    section[data-testid="stSidebar"] {
        background: #0d0d1a !important;
        border-right: 1px solid rgba(255,255,255,0.05);
    }

    section[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p,
    section[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] span,
    section[data-testid="stSidebar"] label {
        color: #94a3b8;
    }

    section[data-testid="stSidebar"] h3 {
        color: #e2e8f0 !important;
    }

    .sidebar-info {
        background: rgba(255,255,255,0.04);
        border: 1px solid rgba(255,255,255,0.06);
        border-radius: 10px;
        padding: 0.9rem;
        font-size: 0.85rem;
        color: #64748b;
        margin-top: 1rem;
    }

    .sidebar-info strong {
        color: #94a3b8;
    }

    /* ---- Sidebar Metric Cards ---- */
    section[data-testid="stSidebar"] [data-testid="stMetricValue"] {
        color: #3B82F6 !important;
        font-family: 'Space Grotesk', sans-serif !important;
    }

    section[data-testid="stSidebar"] [data-testid="stMetricLabel"] {
        color: #64748b !important;
    }

    /* ---- Buttons ---- */
    .stButton > button {
        background: linear-gradient(135deg, #3B82F6, #2563EB) !important;
        color: #ffffff !important;
        border: none !important;
        border-radius: 12px !important;
        font-weight: 600 !important;
        font-family: 'Inter', sans-serif !important;
        padding: 0.55rem 1.2rem !important;
        transition: all 0.3s ease !important;
    }

    .stButton > button:hover {
        box-shadow: 0 0 20px rgba(59,130,246,0.35) !important;
        transform: scale(1.02) !important;
    }

    .stButton > button:active {
        transform: scale(0.98) !important;
    }

    /* ---- Inputs / Text Areas ---- */
    input, textarea, [data-testid="stTextInput"] input,
    [data-testid="stTextArea"] textarea {
        background: #111827 !important;
        border: 1px solid #1f2937 !important;
        border-radius: 10px !important;
        color: #e2e8f0 !important;
        transition: border-color 0.3s ease, box-shadow 0.3s ease !important;
    }

    input:focus, textarea:focus,
    [data-testid="stTextInput"] input:focus,
    [data-testid="stTextArea"] textarea:focus {
        border-color: #3B82F6 !important;
        box-shadow: 0 0 12px rgba(59,130,246,0.2) !important;
    }

    /* ---- Selectboxes ---- */
    [data-testid="stSelectbox"] > div > div {
        background: #111827 !important;
        border: 1px solid #1f2937 !important;
        border-radius: 10px !important;
        color: #e2e8f0 !important;
    }

    /* ---- Slider ---- */
    [data-testid="stSlider"] > div > div > div {
        color: #3B82F6 !important;
    }

    /* ---- Progress Bar ---- */
    [data-testid="stProgress"] > div > div > div {
        background: linear-gradient(90deg, #3B82F6, #06B6D4) !important;
        border-radius: 8px !important;
        transition: width 0.6s ease !important;
    }

    [data-testid="stProgress"] > div > div {
        background: rgba(255,255,255,0.06) !important;
        border-radius: 8px !important;
    }

    /* ---- Chat Input ---- */
    [data-testid="stChatInput"] {
        background: #111827 !important;
        border: 1px solid #1f2937 !important;
        border-radius: 14px !important;
    }

    [data-testid="stChatInput"] textarea {
        background: transparent !important;
        border: none !important;
    }

    /* ---- Expander ---- */
    [data-testid="stExpander"] {
        background: rgba(255,255,255,0.03) !important;
        border: 1px solid rgba(255,255,255,0.06) !important;
        border-radius: 12px !important;
    }

    /* ---- Divider ---- */
    hr {
        border-color: rgba(255,255,255,0.06) !important;
    }

    /* ---- Info box ---- */
    [data-testid="stAlert"] {
        background: rgba(59,130,246,0.08) !important;
        border: 1px solid rgba(59,130,246,0.2) !important;
        border-radius: 12px !important;
        color: #93c5fd !important;
    }

    /* ---- Smooth transitions ---- */
    * {
        transition-duration: 0.3s;
    }
</style>
"""

# ---------------------------------------------------------------------------
# OpenAI helpers
# ---------------------------------------------------------------------------


def get_openai_client():
    """Return an OpenAI client if a key is available, else None."""
    api_key = os.getenv("OPENAI_API_KEY") or st.session_state.get("api_key")
    if api_key and api_key != "your_key_here":
        return OpenAI(api_key=api_key)
    return None


def ai_generate_question(client, role, company, category, difficulty, asked_so_far):
    """Use OpenAI to generate a tailored interview question."""
    asked_text = "\n".join(f"- {q}" for q in asked_so_far) if asked_so_far else "None yet."
    prompt = f"""You are a senior interviewer at {company} interviewing a candidate for a {role} position.
Generate exactly ONE {difficulty}-level {category} interview question.

Questions already asked (do NOT repeat):
{asked_text}

Rules:
- Be specific and realistic for {company}'s interview style.
- For coding questions, clearly state inputs/outputs.
- For system design, specify scale requirements.
- For behavioral, ask for a specific situation using STAR-friendly phrasing.
- Return ONLY the question text, nothing else."""

    try:
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.8,
            max_tokens=300,
        )
        return response.choices[0].message.content.strip()
    except Exception as e:
        st.warning(f"AI question generation failed ({e}). Using fallback question bank.")
        return None


def ai_evaluate_answer(client, role, company, category, difficulty, question, answer):
    """Use OpenAI to evaluate the candidate's answer."""
    prompt = f"""You are a senior {role} interviewer at {company}.
Evaluate the following candidate answer to a {difficulty}-level {category} question.

Question: {question}

Candidate's Answer: {answer}

Provide your evaluation in the following JSON format (and nothing else):
{{
    "score": <integer 1-10>,
    "good": "<what the candidate did well, 2-3 sentences>",
    "improve": "<specific areas to improve, 2-3 sentences>",
    "model_answer": "<a concise model answer or key points that should be covered, 3-5 sentences>"
}}

Scoring guide:
- 9-10: Exceptional, hire signal
- 7-8: Strong answer, minor gaps
- 5-6: Acceptable but needs more depth
- 3-4: Below expectations, significant gaps
- 1-2: Does not demonstrate understanding"""

    try:
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.3,
            max_tokens=600,
        )
        raw = response.choices[0].message.content.strip()
        # Strip markdown code fences if present
        if raw.startswith("```"):
            raw = raw.split("\n", 1)[1]
            if raw.endswith("```"):
                raw = raw[:-3]
        return json.loads(raw)
    except Exception:
        return None


def fallback_evaluate(answer):
    """Heuristic evaluation when no API is available."""
    length = len(answer.split())
    if length > 150:
        score = random.randint(7, 9)
    elif length > 80:
        score = random.randint(5, 7)
    elif length > 30:
        score = random.randint(4, 6)
    else:
        score = random.randint(2, 4)
    return {
        "score": score,
        "good": "You provided a response -- keep practicing to add more depth and structure."
        if length < 50
        else "Your answer shows understanding of the topic. Good use of relevant concepts.",
        "improve": "Try to elaborate more with concrete examples and structured reasoning. Aim for at least 100 words with specific details."
        if length < 80
        else "Consider adding more real-world examples and edge cases to strengthen your answer.",
        "model_answer": "(Model answer unavailable without API key. Add your OpenAI key in the sidebar for detailed AI-generated model answers.)",
    }


# ---------------------------------------------------------------------------
# Session state initialization
# ---------------------------------------------------------------------------


def init_session():
    """Initialize all session state variables."""
    defaults = {
        "messages": [],
        "interview_active": False,
        "current_q_index": 0,
        "total_questions": 5,
        "scores": [],
        "questions_asked": [],
        "start_time": None,
        "role": ROLES[0],
        "company": COMPANIES[0],
        "category": INTERVIEW_TYPES[0],
        "difficulty": DIFFICULTIES[1],
        "waiting_for_answer": False,
        "interview_complete": False,
        "api_key": "",
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


def reset_interview():
    """Reset interview state for a new session."""
    st.session_state.messages = []
    st.session_state.interview_active = False
    st.session_state.current_q_index = 0
    st.session_state.scores = []
    st.session_state.questions_asked = []
    st.session_state.start_time = None
    st.session_state.waiting_for_answer = False
    st.session_state.interview_complete = False


# ---------------------------------------------------------------------------
# Question selection
# ---------------------------------------------------------------------------


def pick_question():
    """Pick the next question using AI or fallback bank."""
    client = get_openai_client()
    category = st.session_state.category
    difficulty = st.session_state.difficulty

    if client:
        q = ai_generate_question(
            client,
            st.session_state.role,
            st.session_state.company,
            category,
            difficulty,
            st.session_state.questions_asked,
        )
        if q:
            return q

    # Fallback to question bank
    bank = get_questions(category, difficulty)
    available = [q for q in bank if q["question"] not in st.session_state.questions_asked]
    if not available:
        # If exhausted, pull from any difficulty in same category
        for d in DIFFICULTIES:
            bank = get_questions(category, d)
            available = [q for q in bank if q["question"] not in st.session_state.questions_asked]
            if available:
                break
    if available:
        return random.choice(available)["question"]
    return "Tell me about a challenging technical problem you solved recently and walk me through your approach."


# ---------------------------------------------------------------------------
# UI rendering
# ---------------------------------------------------------------------------


def render_sidebar():
    """Render the sidebar with interview settings."""
    with st.sidebar:
        st.markdown("### Interview Settings")

        api_key_input = st.text_input(
            "OpenAI API Key (optional)",
            type="password",
            value=st.session_state.api_key,
            help="Enables AI-generated questions and detailed feedback. Without it, the app uses a built-in question bank with heuristic scoring.",
        )
        if api_key_input != st.session_state.api_key:
            st.session_state.api_key = api_key_input

        st.divider()

        role = st.selectbox("Target Role", ROLES, index=ROLES.index(st.session_state.role))
        company = st.selectbox(
            "Target Company", COMPANIES, index=COMPANIES.index(st.session_state.company)
        )
        category = st.selectbox(
            "Interview Type",
            INTERVIEW_TYPES,
            index=INTERVIEW_TYPES.index(st.session_state.category),
        )
        difficulty = st.selectbox(
            "Difficulty",
            DIFFICULTIES,
            index=DIFFICULTIES.index(st.session_state.difficulty),
        )
        total_q = st.slider("Number of Questions", 3, 10, st.session_state.total_questions)

        st.session_state.role = role
        st.session_state.company = company
        st.session_state.category = category
        st.session_state.difficulty = difficulty
        st.session_state.total_questions = total_q

        st.divider()

        col1, col2 = st.columns(2)
        with col1:
            if st.button("Start Interview", use_container_width=True, type="primary"):
                reset_interview()
                st.session_state.interview_active = True
                st.session_state.start_time = time.time()
                # Post the first question
                question = pick_question()
                st.session_state.questions_asked.append(question)
                intro = (
                    f"Welcome! I'm your interviewer for the **{role}** position at **{company}**. "
                    f"We'll go through **{total_q}** {difficulty} {category} questions.\n\n"
                    f"Let's begin.\n\n---\n\n**Question 1 of {total_q}:**\n\n{question}"
                )
                st.session_state.messages.append({"role": "assistant", "content": intro})
                st.session_state.current_q_index = 1
                st.session_state.waiting_for_answer = True
                st.rerun()

        with col2:
            if st.button("New Interview", use_container_width=True):
                reset_interview()
                st.rerun()

        # Session metrics
        if st.session_state.interview_active or st.session_state.interview_complete:
            st.divider()
            st.markdown("### Session Stats")
            answered = len(st.session_state.scores)
            avg = sum(st.session_state.scores) / answered if answered else 0
            elapsed = time.time() - st.session_state.start_time if st.session_state.start_time else 0
            mins = int(elapsed // 60)
            secs = int(elapsed % 60)

            st.metric("Questions Answered", f"{answered}/{st.session_state.total_questions}")
            st.metric("Average Score", f"{avg:.1f}/10")
            st.metric("Time Spent", f"{mins}m {secs}s")

        st.divider()
        st.markdown(
            '<div class="sidebar-info">Built by <strong>Jaswanthi Boyapati</strong><br>'
            "AI Engineer | MS Data Science</div>",
            unsafe_allow_html=True,
        )


def render_progress():
    """Render interview progress bar."""
    if st.session_state.interview_active:
        answered = len(st.session_state.scores)
        total = st.session_state.total_questions
        progress = answered / total
        st.progress(progress, text=f"Progress: {answered}/{total} questions answered")


def render_feedback(evaluation):
    """Render formatted feedback for an answer."""
    score = evaluation["score"]
    if score >= 8:
        score_color = "#10b981"
        score_label = "Excellent"
    elif score >= 6:
        score_color = "#3b82f6"
        score_label = "Good"
    elif score >= 4:
        score_color = "#f59e0b"
        score_label = "Needs Work"
    else:
        score_color = "#ef4444"
        score_label = "Below Expectations"

    feedback_md = f"""
<div class="score-card">
<div class="score-number" style="color:{score_color}">{score}/10</div>
<div class="score-label">{score_label}</div>
</div>

<div class="feedback-good">
<strong>What you did well:</strong><br>{evaluation['good']}
</div>

<div class="feedback-improve">
<strong>Areas to improve:</strong><br>{evaluation['improve']}
</div>

<div class="feedback-model">
<strong>Model answer:</strong><br>{evaluation['model_answer']}
</div>
"""
    return feedback_md


def render_report_card():
    """Render the end-of-interview report card."""
    scores = st.session_state.scores
    if not scores:
        return

    avg = sum(scores) / len(scores)
    highest = max(scores)
    lowest = min(scores)
    elapsed = time.time() - st.session_state.start_time if st.session_state.start_time else 0
    mins = int(elapsed // 60)
    secs = int(elapsed % 60)

    if avg >= 8:
        verdict = "Strong Hire"
        verdict_class = "verdict-strong-hire"
        verdict_color = "#10b981"
        advice = "Outstanding performance! You demonstrated deep knowledge and clear communication. You're well-prepared for real interviews."
    elif avg >= 6:
        verdict = "Lean Hire"
        verdict_class = "verdict-lean-hire"
        verdict_color = "#eab308"
        advice = "Solid performance with room for improvement. Focus on adding more depth and concrete examples to your answers."
    elif avg >= 4:
        verdict = "Needs More Practice"
        verdict_class = "verdict-needs-practice"
        verdict_color = "#f97316"
        advice = "You show foundational knowledge but need to strengthen your answers. Practice structuring responses and covering edge cases."
    else:
        verdict = "More Preparation Needed"
        verdict_class = "verdict-more-prep"
        verdict_color = "#ef4444"
        advice = "Focus on building stronger fundamentals. Study core concepts and practice explaining them clearly and concisely."

    st.markdown(
        f"""
<div class="report-card">
<div class="report-card-header">
<h2>Interview Report Card</h2>
</div>
<div class="report-card-body" style="text-align:center;">
<div class="overall-score-circle" style="color:{verdict_color}; border-color:{verdict_color}; background:rgba(0,0,0,0.3);">
{avg:.1f}
</div>
<p style="color:#64748b; font-size:0.8rem; text-transform:uppercase; letter-spacing:0.1em; margin-bottom:0.8rem;">Overall Score</p>
<span class="verdict-badge {verdict_class}">{verdict}</span>
<p style="color:#64748b; margin-top:1.2rem; margin-bottom:0;">
    {st.session_state.role} at {st.session_state.company} &middot;
    {st.session_state.category} &middot;
    {st.session_state.difficulty}
</p>
</div>
</div>
""",
        unsafe_allow_html=True,
    )

    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.markdown(
            f'<div class="metric-box"><div class="value">{avg:.1f}</div><div class="label">Avg Score</div></div>',
            unsafe_allow_html=True,
        )
    with col2:
        st.markdown(
            f'<div class="metric-box"><div class="value">{highest}</div><div class="label">Best Score</div></div>',
            unsafe_allow_html=True,
        )
    with col3:
        st.markdown(
            f'<div class="metric-box"><div class="value">{lowest}</div><div class="label">Lowest Score</div></div>',
            unsafe_allow_html=True,
        )
    with col4:
        st.markdown(
            f'<div class="metric-box"><div class="value">{mins}m {secs}s</div><div class="label">Total Time</div></div>',
            unsafe_allow_html=True,
        )

    st.markdown("")

    # Score breakdown
    st.markdown("#### Score Breakdown by Question")
    for i, (q, s) in enumerate(zip(st.session_state.questions_asked, scores), 1):
        bar_pct = s * 10
        st.markdown(f"**Q{i}** (Score: {s}/10)")
        st.progress(bar_pct / 100)
        with st.expander(f"View Question {i}"):
            st.write(q)

    st.markdown("---")
    st.markdown(f"**Assessment:** {advice}")
    st.markdown(
        f"*Interview completed on {datetime.now().strftime('%B %d, %Y at %I:%M %p')}*"
    )


def render_chat():
    """Render the chat messages."""
    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            if msg.get("html"):
                st.markdown(msg["content"], unsafe_allow_html=True)
            else:
                st.markdown(msg["content"])


def handle_user_input(user_input: str):
    """Process user answer and generate feedback + next question."""
    # Add user message
    st.session_state.messages.append({"role": "user", "content": user_input})

    # Evaluate answer
    client = get_openai_client()
    current_question = st.session_state.questions_asked[-1]

    if client:
        evaluation = ai_evaluate_answer(
            client,
            st.session_state.role,
            st.session_state.company,
            st.session_state.category,
            st.session_state.difficulty,
            current_question,
            user_input,
        )
    else:
        evaluation = None

    if evaluation is None:
        evaluation = fallback_evaluate(user_input)

    st.session_state.scores.append(evaluation["score"])

    feedback_html = render_feedback(evaluation)

    idx = st.session_state.current_q_index
    total = st.session_state.total_questions

    if idx < total:
        # More questions to go
        next_q = pick_question()
        st.session_state.questions_asked.append(next_q)
        st.session_state.current_q_index += 1

        full_response = (
            feedback_html
            + f"\n\n---\n\n**Question {idx + 1} of {total}:**\n\n{next_q}"
        )
        st.session_state.messages.append(
            {"role": "assistant", "content": full_response, "html": True}
        )
        st.session_state.waiting_for_answer = True
    else:
        # Interview complete
        full_response = (
            feedback_html
            + "\n\n---\n\n**That concludes our interview!** "
            "Scroll down to see your full report card. Great effort!"
        )
        st.session_state.messages.append(
            {"role": "assistant", "content": full_response, "html": True}
        )
        st.session_state.waiting_for_answer = False
        st.session_state.interview_active = False
        st.session_state.interview_complete = True


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------


def main():
    st.set_page_config(
        page_title="AI Mock Interviewer",
        page_icon="🎯",
        layout="wide",
        initial_sidebar_state="expanded",
    )
    st.markdown(CUSTOM_CSS, unsafe_allow_html=True)

    init_session()
    render_sidebar()

    # Header
    st.markdown(
        """
        <div class="main-header">
            <span class="header-icon">\U0001F4BC</span>
            <h1>AI Mock Interviewer</h1>
            <p>Practice makes perfect</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # Show progress bar if interview is active
    render_progress()

    # Landing state
    if not st.session_state.interview_active and not st.session_state.interview_complete and not st.session_state.messages:
        st.markdown("---")
        col1, col2, col3 = st.columns(3)
        with col1:
            st.markdown(
                '<div class="metric-box"><div class="value">5</div><div class="label">Roles</div></div>',
                unsafe_allow_html=True,
            )
        with col2:
            st.markdown(
                '<div class="metric-box"><div class="value">8</div><div class="label">Companies</div></div>',
                unsafe_allow_html=True,
            )
        with col3:
            st.markdown(
                '<div class="metric-box"><div class="value">4</div><div class="label">Interview Types</div></div>',
                unsafe_allow_html=True,
            )

        st.markdown("")
        st.info(
            "Configure your interview settings in the sidebar and click **Start Interview** to begin. "
            "Add an OpenAI API key for AI-generated questions and detailed feedback, "
            "or leave it blank to use the built-in question bank."
        )
        return

    # Render chat
    render_chat()

    # End interview button (during active interview)
    if st.session_state.interview_active and len(st.session_state.scores) > 0:
        if st.button("End Interview Early"):
            st.session_state.interview_active = False
            st.session_state.interview_complete = True
            st.session_state.waiting_for_answer = False
            st.session_state.messages.append(
                {
                    "role": "assistant",
                    "content": "Interview ended early. Here's your report card based on questions answered so far.",
                }
            )
            st.rerun()

    # Report card
    if st.session_state.interview_complete:
        st.markdown("---")
        render_report_card()

    # Chat input
    if st.session_state.waiting_for_answer:
        if user_input := st.chat_input("Type your answer here..."):
            handle_user_input(user_input)
            st.rerun()


if __name__ == "__main__":
    main()
