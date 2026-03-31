"""
AI Interview Coach - Technical Interview Simulator for AI/ML Engineer Roles
Simulates multi-round interviews with company-specific questions,
real-time feedback, and comprehensive scorecards.
"""

import streamlit as st
import json
import os
import sys
import datetime
from openai import OpenAI

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from shared_theme import inject_theme, app_header, stat_card, badge

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

COMPANIES = [
    "Google", "Amazon", "Meta", "Anthropic", "Salesforce",
    "Capital One", "Palantir", "Microsoft", "Apple", "NVIDIA",
    "OpenAI", "DeepMind",
]

ROLE_TYPES = [
    "AI/ML Engineer",
    "Machine Learning Engineer",
    "Data Scientist",
    "Applied Scientist",
    "ML Infrastructure Engineer",
    "Research Engineer",
]

ROUNDS = [
    {
        "name": "Round 1: Behavioral",
        "key": "behavioral",
        "icon": "🗣️",
        "description": "STAR-method behavioral questions about leadership, teamwork, and conflict resolution.",
    },
    {
        "name": "Round 2: ML/AI Technical Concepts",
        "key": "technical",
        "icon": "🧠",
        "description": "Deep-dive into ML/AI theory: transformers, attention, backprop, loss functions, optimizers, RAG, fine-tuning.",
    },
    {
        "name": "Round 3: Coding / Algorithm",
        "key": "coding",
        "icon": "💻",
        "description": "LeetCode-style coding problems including ML-specific implementations.",
    },
    {
        "name": "Round 4: System Design",
        "key": "system_design",
        "icon": "🏗️",
        "description": "Design large-scale ML systems: recommendation engines, RAG pipelines, model serving infrastructure.",
    },
]

HISTORY_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "interview_history")
os.makedirs(HISTORY_DIR, exist_ok=True)

# ---------------------------------------------------------------------------
# System Prompts
# ---------------------------------------------------------------------------

def interviewer_system_prompt(company: str, role: str, round_info: dict) -> str:
    round_key = round_info["key"]

    question_guidance = {
        "behavioral": (
            "Ask behavioral interview questions using the STAR method framework. "
            "Focus on topics like:\n"
            "- 'Tell me about a time you led a project under tight deadlines'\n"
            "- Leadership and ownership of ML projects\n"
            "- Teamwork and cross-functional collaboration with engineers, PMs, and stakeholders\n"
            "- Handling conflict or disagreement on technical decisions\n"
            "- Dealing with ambiguity in data science projects\n"
            "- Failure, learning, and growth moments\n"
            "Ask ONE question at a time. After the candidate answers, ask a follow-up "
            "or probe deeper into specific parts of their story."
        ),
        "technical": (
            "Ask ML/AI technical concept questions appropriate for a senior-level interview. "
            "Cover topics like:\n"
            "- Transformer architecture and self-attention mechanism\n"
            "- Backpropagation and gradient flow\n"
            "- Loss functions (cross-entropy, focal loss, contrastive loss)\n"
            "- Regularization techniques (dropout, L1/L2, batch norm)\n"
            "- Optimizers (Adam, SGD, learning rate scheduling)\n"
            "- RAG (Retrieval-Augmented Generation) pipelines\n"
            "- Fine-tuning vs. prompt engineering vs. few-shot learning\n"
            "- Embeddings, vector databases, similarity search\n"
            "- Model evaluation metrics and tradeoffs\n"
            "Ask ONE question at a time. Probe for depth and understanding."
        ),
        "coding": (
            "Present LeetCode-style coding/algorithm problems. Include a mix of:\n"
            "- Array/string manipulation problems\n"
            "- Tree and graph traversal\n"
            "- Dynamic programming\n"
            "- ML-specific implementations: implement softmax, implement attention "
            "mechanism, implement gradient descent, implement k-means from scratch\n"
            "Present ONE problem at a time with clear constraints and examples. "
            "Ask the candidate to explain their approach before coding, then to "
            "write the solution in Python. Ask about time/space complexity."
        ),
        "system_design": (
            "Ask ML system design questions such as:\n"
            "- Design a recommendation system for an e-commerce platform\n"
            "- Design a RAG pipeline for enterprise document Q&A\n"
            "- Design model serving infrastructure for real-time predictions\n"
            "- Design a fraud detection system\n"
            "- Design a content moderation pipeline using LLMs\n"
            "- Design a feature store for an ML platform\n"
            "Ask ONE question. Guide the candidate through requirements gathering, "
            "high-level architecture, component deep-dives, scalability, and tradeoffs."
        ),
    }

    return f"""You are a senior technical interviewer at {company} conducting a {role} interview.
You are currently in: {round_info['name']}.

{question_guidance[round_key]}

IMPORTANT GUIDELINES:
- Be professional, encouraging, and realistic.
- Tailor questions to what {company} specifically values and the types of problems they solve.
- Ask only ONE question at a time.
- After the candidate responds, you may ask a brief follow-up or clarification before moving on.
- Keep your questions concise but detailed enough to be clear.
- When I say "START", begin with a brief introduction of yourself and the round, then ask your first question.
- When I say "NEXT QUESTION", move to a new question within this round.
- Do NOT evaluate or score the answer yourself; just conduct the interview naturally.
- The candidate's name is Jaswanthi (Jashu). She is a Masters in Data Science student at the University of Houston.
"""


def evaluator_system_prompt(company: str, role: str, round_info: dict) -> str:
    return f"""You are a hiring committee evaluator at {company} reviewing a {role} candidate's interview performance.
You are evaluating: {round_info['name']}.

For each answer the candidate gives, provide:
1. **Score**: A score from 1 to 10 (10 = exceptional, 7 = meets the bar, 4 = below bar, 1 = poor).
2. **Strengths**: What the candidate did well (2-3 bullet points).
3. **Areas for Improvement**: Specific, actionable feedback (2-3 bullet points).
4. **{company} Bar Assessment**: How this answer compares to what {company} expects for {role} candidates.

Use this rubric:
- 9-10: Exceptional, would strongly advocate for hire
- 7-8: Solid, meets the bar for {company}
- 5-6: Borderline, some gaps but shows potential
- 3-4: Below expectations, significant gaps
- 1-2: Does not demonstrate required competency

Format your evaluation in clean markdown. Be honest but constructive.
The candidate is Jaswanthi (Jashu), a Masters in Data Science student at the University of Houston applying for {role} positions.
"""


def scorecard_system_prompt(company: str, role: str) -> str:
    return f"""You are a senior hiring manager at {company} producing a final interview scorecard for a {role} candidate.

Given the full interview transcript with per-answer evaluations, produce a COMPREHENSIVE FINAL SCORECARD with:

1. **Overall Recommendation**: Strong Hire / Hire / Lean Hire / Lean No Hire / No Hire
2. **Overall Score**: X / 10
3. **Round-by-Round Scores**:
   - Behavioral: X/10
   - ML/AI Technical: X/10
   - Coding/Algorithm: X/10
   - System Design: X/10
4. **Top Strengths** (3-5 bullet points)
5. **Key Weaknesses** (3-5 bullet points)
6. **Specific Improvement Areas** with actionable study recommendations
7. **Comparison to {company} Bar**: Where the candidate stands relative to the typical hire at {company}
8. **30-Day Study Plan**: A targeted plan to address the weaknesses identified

Be thorough, fair, and constructive. The candidate is Jaswanthi (Jashu), UH Masters in Data Science.
Format everything in clean, readable markdown.
"""


# ---------------------------------------------------------------------------
# Custom CSS
# ---------------------------------------------------------------------------

CUSTOM_CSS = ""  # Replaced by shared theme

# ---------------------------------------------------------------------------
# Helper Functions
# ---------------------------------------------------------------------------

def get_client() -> OpenAI | None:
    """Return an OpenAI client using the API key stored in session state."""
    api_key = st.session_state.get("openai_api_key", "")
    if not api_key:
        return None
    return OpenAI(api_key=api_key, base_url="https://openrouter.ai/api/v1")


def call_openai(system_prompt: str, messages: list[dict], temperature: float = 0.7) -> str:
    """Send a chat completion request and return the assistant reply."""
    client = get_client()
    if client is None:
        return "Error: Please enter your OpenRouter API key in the sidebar."
    try:
        response = client.chat.completions.create(
            model="anthropic/claude-sonnet-4.6",
            messages=[{"role": "system", "content": system_prompt}] + messages,
            temperature=temperature,
            max_tokens=2000,
        )
        return response.choices[0].message.content
    except Exception as e:
        return f"API Error: {str(e)}"


def init_session_state():
    """Initialize all session state variables."""
    defaults = {
        "openai_api_key": "",
        "interview_started": False,
        "current_round": 0,
        "questions_in_round": 0,
        "max_questions_per_round": 2,
        "company": COMPANIES[0],
        "role": ROLE_TYPES[0],
        "chat_history": [],          # list of {"role", "content", "round", "type"}
        "round_scores": {},          # round_key -> list of score dicts
        "awaiting_evaluation": False,
        "interview_complete": False,
        "scorecard": None,
        "transcript_saved": False,
        "waiting_for_next": False,
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


def current_round_info() -> dict:
    idx = min(st.session_state.current_round, len(ROUNDS) - 1)
    return ROUNDS[idx]


def add_message(role: str, content: str, msg_type: str = "chat"):
    """Append a message to the chat history."""
    st.session_state.chat_history.append({
        "role": role,
        "content": content,
        "round": st.session_state.current_round,
        "type": msg_type,
    })


def get_conversation_for_api() -> list[dict]:
    """Convert chat history into OpenAI-compatible messages (only chat messages)."""
    return [
        {"role": m["role"], "content": m["content"]}
        for m in st.session_state.chat_history
        if m["type"] == "chat"
    ]


def evaluate_answer(answer: str) -> str:
    """Use the Evaluator Agent to score the latest answer."""
    round_info = current_round_info()
    company = st.session_state.company
    role = st.session_state.role

    # Build a focused context: the last interviewer question + candidate answer
    recent_msgs = []
    for m in reversed(st.session_state.chat_history):
        if m["type"] == "chat":
            recent_msgs.insert(0, {"role": m["role"], "content": m["content"]})
            if m["role"] == "assistant":
                break

    sys_prompt = evaluator_system_prompt(company, role, round_info)
    evaluation = call_openai(sys_prompt, recent_msgs, temperature=0.4)
    return evaluation


def parse_score_from_evaluation(evaluation: str) -> int:
    """Try to extract a numeric score from the evaluation text."""
    import re
    patterns = [
        r'\*\*Score\*\*:\s*(\d+)',
        r'Score:\s*(\d+)',
        r'(\d+)\s*/\s*10',
        r'\*\*(\d+)\*\*/10',
    ]
    for p in patterns:
        match = re.search(p, evaluation)
        if match:
            score = int(match.group(1))
            if 1 <= score <= 10:
                return score
    return 5  # default


def advance_round():
    """Move to the next round or mark the interview complete."""
    st.session_state.current_round += 1
    st.session_state.questions_in_round = 0
    if st.session_state.current_round >= len(ROUNDS):
        st.session_state.interview_complete = True


def generate_scorecard() -> str:
    """Produce the final scorecard from the full transcript."""
    company = st.session_state.company
    role = st.session_state.role
    sys_prompt = scorecard_system_prompt(company, role)

    # Build full transcript summary
    transcript_parts = []
    for m in st.session_state.chat_history:
        label = "Interviewer" if m["role"] == "assistant" else ("Candidate" if m["role"] == "user" else "Evaluator")
        if m["type"] == "evaluation":
            label = "Evaluator Feedback"
        round_name = ROUNDS[m["round"]]["name"] if m["round"] < len(ROUNDS) else "Final"
        transcript_parts.append(f"[{round_name}] {label}: {m['content']}")

    transcript_text = "\n\n".join(transcript_parts)
    messages = [{"role": "user", "content": f"Here is the full interview transcript:\n\n{transcript_text}\n\nPlease produce the final scorecard."}]
    return call_openai(sys_prompt, messages, temperature=0.3)


def save_transcript():
    """Save interview transcript and scorecard to a JSON file."""
    if st.session_state.transcript_saved:
        return
    timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    company = st.session_state.company.lower().replace(" ", "_")
    filename = f"interview_{company}_{timestamp}.json"
    filepath = os.path.join(HISTORY_DIR, filename)

    data = {
        "date": datetime.datetime.now().isoformat(),
        "company": st.session_state.company,
        "role": st.session_state.role,
        "rounds": [r["name"] for r in ROUNDS],
        "round_scores": st.session_state.round_scores,
        "scorecard": st.session_state.scorecard,
        "chat_history": st.session_state.chat_history,
    }
    with open(filepath, "w") as f:
        json.dump(data, f, indent=2)
    st.session_state.transcript_saved = True
    return filepath


def load_session_history() -> list[dict]:
    """Load previous interview session summaries from the history directory."""
    sessions = []
    if not os.path.isdir(HISTORY_DIR):
        return sessions
    for fname in sorted(os.listdir(HISTORY_DIR), reverse=True):
        if fname.endswith(".json"):
            try:
                with open(os.path.join(HISTORY_DIR, fname)) as f:
                    data = json.load(f)
                sessions.append({
                    "file": fname,
                    "date": data.get("date", "Unknown"),
                    "company": data.get("company", "Unknown"),
                    "role": data.get("role", "Unknown"),
                    "round_scores": data.get("round_scores", {}),
                })
            except (json.JSONDecodeError, KeyError):
                continue
    return sessions


def reset_interview():
    """Clear interview state for a fresh start."""
    keys_to_reset = [
        "interview_started", "current_round", "questions_in_round",
        "chat_history", "round_scores", "awaiting_evaluation",
        "interview_complete", "scorecard", "transcript_saved", "waiting_for_next",
    ]
    for key in keys_to_reset:
        if key in st.session_state:
            del st.session_state[key]


# ---------------------------------------------------------------------------
# UI Components
# ---------------------------------------------------------------------------

def render_header():
    app_header("AI Interview Coach", "Practice technical interviews for AI/ML roles at top companies", "job")


def render_sidebar():
    with st.sidebar:
        st.markdown("### Settings")
        api_key = st.text_input(
            "OpenRouter API Key",
            type="password",
            value=st.session_state.get("openai_api_key", ""),
            placeholder="sk-...",
            help="Your OpenRouter API key (openrouter.ai)",
        )
        st.session_state.openai_api_key = api_key

        if api_key:
            st.success("API key set", icon="✅")
        else:
            st.warning("Enter your API key to start", icon="🔑")

        st.markdown("---")
        st.markdown("### Interview Configuration")

        if not st.session_state.interview_started:
            st.session_state.company = st.selectbox("Target Company", COMPANIES)
            st.session_state.role = st.selectbox("Role Type", ROLE_TYPES)
            st.session_state.max_questions_per_round = st.slider(
                "Questions per Round", min_value=1, max_value=4, value=2,
            )
        else:
            st.info(f"**Company:** {st.session_state.company}")
            st.info(f"**Role:** {st.session_state.role}")
            st.info(f"**Questions/Round:** {st.session_state.max_questions_per_round}")

        st.markdown("---")
        st.markdown("### Interview Progress")
        if st.session_state.interview_started and not st.session_state.interview_complete:
            round_info = current_round_info()
            st.markdown(f"**Current:** {round_info['icon']} {round_info['name']}")
            progress = (st.session_state.current_round) / len(ROUNDS)
            st.progress(progress, text=f"Round {st.session_state.current_round + 1} of {len(ROUNDS)}")

            q_progress = st.session_state.questions_in_round / st.session_state.max_questions_per_round
            st.progress(q_progress, text=f"Question {st.session_state.questions_in_round} of {st.session_state.max_questions_per_round}")
        elif st.session_state.interview_complete:
            st.progress(1.0, text="Interview Complete!")

        # Display round scores collected so far
        if st.session_state.round_scores:
            st.markdown("---")
            st.markdown("### Scores So Far")
            for rkey, scores in st.session_state.round_scores.items():
                round_label = next((r["name"] for r in ROUNDS if r["key"] == rkey), rkey)
                avg = sum(s["score"] for s in scores) / len(scores) if scores else 0
                st.metric(round_label, f"{avg:.1f} / 10")

        st.markdown("---")
        if st.session_state.interview_started:
            if st.button("🔄 New Interview", use_container_width=True):
                reset_interview()
                st.rerun()

        # Session history
        st.markdown("### Session History")
        sessions = load_session_history()
        if sessions:
            for sess in sessions[:10]:
                dt = sess["date"][:10] if len(sess["date"]) >= 10 else sess["date"]
                avg_scores = []
                for scores_list in sess["round_scores"].values():
                    if isinstance(scores_list, list):
                        avg_scores.extend(s.get("score", 0) for s in scores_list if isinstance(s, dict))
                overall = sum(avg_scores) / len(avg_scores) if avg_scores else 0
                st.caption(f"{dt} | {sess['company']} | {overall:.1f}/10")
        else:
            st.caption("No previous sessions yet.")


def render_start_screen():
    st.markdown("### Welcome, Jashu! 👋")
    st.markdown(
        "Ready to practice for your AI/ML Engineer interviews? "
        "This coach simulates a full multi-round technical interview tailored "
        "to your target company."
    )

    col1, col2 = st.columns(2)
    with col1:
        st.markdown("**Interview Rounds:**")
        for r in ROUNDS:
            st.markdown(f"- {r['icon']} **{r['name']}**")
            st.caption(f"  {r['description']}")
    with col2:
        st.markdown("**How it works:**")
        st.markdown(
            "1. Configure your target company and role in the sidebar\n"
            "2. Click **Start Interview** below\n"
            "3. Answer each question in the chat\n"
            "4. Receive real-time feedback and scores\n"
            "5. Get a comprehensive final scorecard"
        )

    st.markdown("---")

    if not st.session_state.get("openai_api_key"):
        st.error("Please enter your OpenRouter API key in the sidebar to begin.")
        return

    if st.button("🎯 Start Interview", type="primary", use_container_width=True):
        st.session_state.interview_started = True
        st.session_state.current_round = 0
        st.session_state.questions_in_round = 0
        st.session_state.chat_history = []
        st.session_state.round_scores = {}
        st.session_state.interview_complete = False
        st.session_state.scorecard = None
        st.session_state.transcript_saved = False
        st.session_state.waiting_for_next = False

        # Generate the first interviewer message
        round_info = current_round_info()
        sys_prompt = interviewer_system_prompt(
            st.session_state.company, st.session_state.role, round_info,
        )
        first_msg = call_openai(sys_prompt, [{"role": "user", "content": "START"}])
        add_message("assistant", first_msg, "chat")

        st.rerun()


def render_chat():
    """Render the interview chat interface."""
    # Display all messages
    for msg in st.session_state.chat_history:
        if msg["type"] == "chat":
            with st.chat_message(msg["role"]):
                st.markdown(msg["content"])
        elif msg["type"] == "evaluation":
            with st.chat_message("assistant", avatar="📋"):
                st.markdown("**Evaluator Feedback:**")
                st.markdown(msg["content"])

    # If the interview is complete and we have no scorecard yet, generate it
    if st.session_state.interview_complete and st.session_state.scorecard is None:
        with st.spinner("Generating your final scorecard..."):
            scorecard = generate_scorecard()
            st.session_state.scorecard = scorecard
            filepath = save_transcript()
        st.rerun()

    # If we have a scorecard, display it
    if st.session_state.interview_complete and st.session_state.scorecard:
        st.markdown("---")
        st.markdown("## 📊 Final Interview Scorecard")
        st.markdown(st.session_state.scorecard)

        if not st.session_state.transcript_saved:
            save_transcript()

        st.markdown("---")
        if st.button("🔄 Start a New Interview", type="primary", use_container_width=True):
            reset_interview()
            st.rerun()
        return

    # Check if we need to transition rounds
    if st.session_state.waiting_for_next:
        round_info = current_round_info()
        st.markdown(f"**{round_info['icon']} Moving to {round_info['name']}...**")
        if st.button(f"▶️ Begin {round_info['name']}", type="primary"):
            st.session_state.waiting_for_next = False
            sys_prompt = interviewer_system_prompt(
                st.session_state.company, st.session_state.role, round_info,
            )
            intro_msg = call_openai(sys_prompt, [{"role": "user", "content": "START"}])
            add_message("assistant", intro_msg, "chat")
            st.rerun()
        return

    # Chat input
    if user_input := st.chat_input("Type your answer here..."):
        # Display user message immediately
        add_message("user", user_input, "chat")
        with st.chat_message("user"):
            st.markdown(user_input)

        # Evaluate the answer
        with st.spinner("Evaluating your answer..."):
            evaluation = evaluate_answer(user_input)
            score = parse_score_from_evaluation(evaluation)

        # Store evaluation
        add_message("evaluator", evaluation, "evaluation")
        round_key = current_round_info()["key"]
        if round_key not in st.session_state.round_scores:
            st.session_state.round_scores[round_key] = []
        st.session_state.round_scores[round_key].append({
            "score": score,
            "question_num": st.session_state.questions_in_round + 1,
        })

        # Display evaluation
        with st.chat_message("assistant", avatar="📋"):
            st.markdown("**Evaluator Feedback:**")
            st.markdown(evaluation)

        st.session_state.questions_in_round += 1

        # Check if we should advance
        if st.session_state.questions_in_round >= st.session_state.max_questions_per_round:
            advance_round()
            if not st.session_state.interview_complete:
                st.session_state.waiting_for_next = True
                st.rerun()
            else:
                st.rerun()
        else:
            # Ask the next question in this round
            with st.spinner("Preparing next question..."):
                round_info = current_round_info()
                sys_prompt = interviewer_system_prompt(
                    st.session_state.company, st.session_state.role, round_info,
                )
                conv = get_conversation_for_api()
                conv.append({"role": "user", "content": "NEXT QUESTION"})
                next_q = call_openai(sys_prompt, conv)
            add_message("assistant", next_q, "chat")
            st.rerun()


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main():
    st.set_page_config(
        page_title="AI Interview Coach",
        page_icon="🎯",
        layout="centered",
        initial_sidebar_state="expanded",
    )

    inject_theme()
    init_session_state()
    render_header()
    render_sidebar()

    if not st.session_state.interview_started:
        render_start_screen()
    else:
        # Show round badge
        if not st.session_state.interview_complete:
            round_info = current_round_info()
            st.markdown(
                f'<div class="round-badge">{round_info["icon"]} {round_info["name"]}</div>',
                unsafe_allow_html=True,
            )
        render_chat()


if __name__ == "__main__":
    main()
