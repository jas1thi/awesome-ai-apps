"""
AI Study Buddy - An Interactive Socratic Tutor for AI/ML Topics
================================================================
A Streamlit app that helps you learn AI/ML through quizzes, Socratic
dialogue, flashcards, coding challenges, and progress tracking.
"""

import streamlit as st
import json
import os
import sys
import datetime
from pathlib import Path

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from shared_theme import inject_theme, app_header, stat_card, badge

try:
    import plotly.graph_objects as go
    HAS_PLOTLY = True
except ImportError:
    HAS_PLOTLY = False

try:
    from openai import OpenAI
    HAS_OPENAI = True
except ImportError:
    HAS_OPENAI = False

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

PROGRESS_DIR = Path(__file__).parent / "progress_data"
PROGRESS_FILE = PROGRESS_DIR / "progress.json"

CURRICULUM = {
    "Week 1-2: Neural Network Foundations": [
        "Perceptrons & MLPs",
        "Activation Functions",
        "Backpropagation",
        "Convolutional Neural Networks (CNNs)",
        "Recurrent Neural Networks (RNNs)",
        "LSTMs & GRUs",
        "PyTorch Basics",
        "Loss Functions & Optimizers",
    ],
    "Week 3-4: Advanced Deep Learning": [
        "Attention Mechanism",
        "Transformer Architecture",
        "BERT & Masked Language Modeling",
        "GPT & Autoregressive Models",
        "Vision Transformers (ViT)",
        "Transfer Learning",
        "Batch/Layer/Group Normalization",
        "Residual Connections & Skip Connections",
    ],
    "Week 5-6: Modern LLM Engineering": [
        "Prompt Engineering",
        "Few-Shot & Zero-Shot Learning",
        "Fine-Tuning LLMs (LoRA, QLoRA)",
        "RLHF & DPO",
        "Tokenization (BPE, SentencePiece)",
        "Context Windows & Positional Encoding",
        "Inference Optimization (Quantization, KV Cache)",
        "Evaluation Metrics for LLMs",
    ],
    "Week 7-8: RAG & AI Agents": [
        "Vector Databases (Pinecone, Weaviate, Chroma)",
        "Embedding Models",
        "Retrieval-Augmented Generation (RAG)",
        "Chunking Strategies",
        "AI Agent Frameworks (LangChain, LlamaIndex)",
        "Tool Use & Function Calling",
        "ReAct Pattern",
        "Multi-Agent Systems",
    ],
    "Week 9-10: MLOps & Production ML": [
        "Model Deployment (FastAPI, TorchServe)",
        "Docker & Containerization for ML",
        "CI/CD for ML Pipelines",
        "Model Monitoring & Drift Detection",
        "A/B Testing for Models",
        "Feature Stores",
        "Experiment Tracking (MLflow, W&B)",
        "GPU Optimization & Distributed Training",
    ],
    "Week 11-12: Cutting Edge & Interview Prep": [
        "Mixture of Experts (MoE)",
        "State Space Models (Mamba)",
        "Multimodal Models",
        "AI Safety & Alignment",
        "Diffusion Models",
        "System Design for ML",
        "ML Interview Problem-Solving",
        "Paper Reading & Research Skills",
    ],
}

DIFFICULTY_DESCRIPTIONS = {
    "Beginner": "Definitions, basic concepts, true/false, simple recall",
    "Intermediate": "Compare/contrast, explain mechanisms, apply concepts",
    "Advanced": "Derive equations, design solutions, edge cases, trade-offs",
}

# Color palette
COLORS = {
    "primary": "#6C63FF",
    "secondary": "#FF6584",
    "success": "#2ECC71",
    "warning": "#F39C12",
    "info": "#3498DB",
    "dark": "#2C3E50",
}

# ---------------------------------------------------------------------------
# Progress helpers
# ---------------------------------------------------------------------------

def load_progress() -> dict:
    PROGRESS_DIR.mkdir(parents=True, exist_ok=True)
    if PROGRESS_FILE.exists():
        with open(PROGRESS_FILE, "r") as f:
            return json.load(f)
    return {
        "quiz_scores": {},
        "topics_studied": [],
        "flashcards_reviewed": 0,
        "code_challenges_completed": 0,
        "socratic_sessions": 0,
        "history": [],
    }


def save_progress(data: dict):
    PROGRESS_DIR.mkdir(parents=True, exist_ok=True)
    with open(PROGRESS_FILE, "w") as f:
        json.dump(data, f, indent=2, default=str)


def record_quiz_result(topic: str, difficulty: str, score: int, total: int):
    prog = st.session_state.progress
    key = f"{topic}|{difficulty}"
    if key not in prog["quiz_scores"]:
        prog["quiz_scores"][key] = {"correct": 0, "total": 0}
    prog["quiz_scores"][key]["correct"] += score
    prog["quiz_scores"][key]["total"] += total
    if topic not in prog["topics_studied"]:
        prog["topics_studied"].append(topic)
    prog["history"].append({
        "type": "quiz",
        "topic": topic,
        "difficulty": difficulty,
        "score": score,
        "total": total,
        "date": datetime.datetime.now().isoformat(),
    })
    save_progress(prog)


def compute_week_mastery() -> dict:
    """Return a mastery percentage (0-100) per curriculum week."""
    prog = st.session_state.progress
    mastery = {}
    for week, topics in CURRICULUM.items():
        total_possible = 0
        total_correct = 0
        for topic in topics:
            for diff in DIFFICULTY_DESCRIPTIONS:
                key = f"{topic}|{diff}"
                if key in prog["quiz_scores"]:
                    total_correct += prog["quiz_scores"][key]["correct"]
                    total_possible += prog["quiz_scores"][key]["total"]
        if total_possible > 0:
            mastery[week] = round(total_correct / total_possible * 100, 1)
        else:
            mastery[week] = 0
    return mastery


# ---------------------------------------------------------------------------
# OpenAI helper
# ---------------------------------------------------------------------------

def get_client() -> "OpenAI | None":
    api_key = st.session_state.get("openai_api_key", "")
    if not api_key:
        return None
    if not HAS_OPENAI:
        st.error("The `openai` package is not installed. Run `pip install openai`.")
        return None
    return OpenAI(api_key=api_key, base_url="https://openrouter.ai/api/v1")


def chat(system_prompt: str, user_prompt: str, temperature: float = 0.7) -> str:
    client = get_client()
    if client is None:
        return "_Please enter your OpenRouter API key in the sidebar._"
    try:
        resp = client.chat.completions.create(
            model="anthropic/claude-sonnet-4.6",
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            temperature=temperature,
        )
        return resp.choices[0].message.content
    except Exception as e:
        return f"**API Error:** {e}"


def chat_multi(messages: list, temperature: float = 0.7) -> str:
    client = get_client()
    if client is None:
        return "_Please enter your OpenRouter API key in the sidebar._"
    try:
        resp = client.chat.completions.create(
            model="anthropic/claude-sonnet-4.6",
            messages=messages,
            temperature=temperature,
        )
        return resp.choices[0].message.content
    except Exception as e:
        return f"**API Error:** {e}"


# ---------------------------------------------------------------------------
# Page config & styling
# ---------------------------------------------------------------------------

st.set_page_config(
    page_title="AI Study Buddy",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="expanded",
)

inject_theme()
app_header("AI Study Buddy", "Interactive AI/ML tutor with quizzes, flashcards, and code challenges", "learning")

# ---------------------------------------------------------------------------
# Session state init
# ---------------------------------------------------------------------------

if "progress" not in st.session_state:
    st.session_state.progress = load_progress()
if "quiz_questions" not in st.session_state:
    st.session_state.quiz_questions = None
if "quiz_answers" not in st.session_state:
    st.session_state.quiz_answers = {}
if "quiz_submitted" not in st.session_state:
    st.session_state.quiz_submitted = False
if "socratic_messages" not in st.session_state:
    st.session_state.socratic_messages = []
if "socratic_topic" not in st.session_state:
    st.session_state.socratic_topic = None
if "flashcards" not in st.session_state:
    st.session_state.flashcards = None
if "flashcard_index" not in st.session_state:
    st.session_state.flashcard_index = 0
if "flashcard_revealed" not in st.session_state:
    st.session_state.flashcard_revealed = False
if "code_challenge" not in st.session_state:
    st.session_state.code_challenge = None
if "code_hint_shown" not in st.session_state:
    st.session_state.code_hint_shown = False
if "code_solution_shown" not in st.session_state:
    st.session_state.code_solution_shown = False

# ---------------------------------------------------------------------------
# Sidebar
# ---------------------------------------------------------------------------

with st.sidebar:
    st.markdown("## AI Study Buddy")
    st.markdown("Your personal Socratic tutor for AI/ML mastery.")
    st.divider()

    api_key = st.text_input(
        "OpenRouter API Key",
        type="password",
        placeholder="sk-...",
        key="openai_api_key",
        help="Your OpenRouter API key (openrouter.ai)",
    )

    st.divider()
    st.markdown("### Select Topic")
    selected_week = st.selectbox("Curriculum Week", list(CURRICULUM.keys()))
    selected_topic = st.selectbox("Topic", CURRICULUM[selected_week])

    st.divider()
    st.markdown("### Difficulty")
    difficulty = st.radio(
        "Level",
        list(DIFFICULTY_DESCRIPTIONS.keys()),
        captions=list(DIFFICULTY_DESCRIPTIONS.values()),
    )

    st.divider()
    # Quick stats
    prog = st.session_state.progress
    total_quizzes = sum(v["total"] for v in prog["quiz_scores"].values())
    total_correct = sum(v["correct"] for v in prog["quiz_scores"].values())
    st.markdown("### Quick Stats")
    st.markdown(f"**Topics Explored:** {len(prog['topics_studied'])}")
    st.markdown(f"**Quiz Questions Answered:** {total_quizzes}")
    if total_quizzes > 0:
        st.markdown(f"**Overall Accuracy:** {round(total_correct/total_quizzes*100, 1)}%")
    st.markdown(f"**Flashcards Reviewed:** {prog['flashcards_reviewed']}")
    st.markdown(f"**Code Challenges:** {prog['code_challenges_completed']}")
    st.markdown(f"**Socratic Sessions:** {prog['socratic_sessions']}")

# ---------------------------------------------------------------------------
# Header
# ---------------------------------------------------------------------------

st.markdown(
    "<h1 style='text-align:center;'>"
    "AI Study Buddy"
    "</h1>"
    "<p style='text-align:center; color:gray; font-size:1.1em;'>"
    "Master AI/ML through quizzes, Socratic dialogue, flashcards, and coding challenges"
    "</p>",
    unsafe_allow_html=True,
)

# ---------------------------------------------------------------------------
# Tabs
# ---------------------------------------------------------------------------

tab_quiz, tab_socratic, tab_flash, tab_code, tab_progress = st.tabs([
    "Quiz",
    "Socratic Tutor",
    "Flashcards",
    "Code Challenge",
    "Progress",
])

# ========================== QUIZ TAB =======================================

with tab_quiz:
    st.markdown(f"### Quiz Mode  &mdash;  *{selected_topic}*  ({difficulty})")

    num_questions = st.slider("Number of questions", 3, 10, 5, key="quiz_num")

    col_gen, col_reset = st.columns([1, 1])
    with col_gen:
        generate_quiz = st.button("Generate Quiz", type="primary", use_container_width=True)
    with col_reset:
        reset_quiz = st.button("Reset Quiz", use_container_width=True)

    if reset_quiz:
        st.session_state.quiz_questions = None
        st.session_state.quiz_answers = {}
        st.session_state.quiz_submitted = False
        st.rerun()

    if generate_quiz:
        st.session_state.quiz_submitted = False
        st.session_state.quiz_answers = {}
        with st.spinner("Generating quiz questions..."):
            system = (
                "You are an expert AI/ML tutor creating quiz questions. "
                "Return ONLY valid JSON, no markdown fences. "
                "The JSON must be a list of objects, each with keys: "
                "\"question\" (string), \"options\" (list of 4 strings A-D), "
                "\"correct\" (the letter A/B/C/D), \"explanation\" (string)."
            )
            user = (
                f"Create {num_questions} multiple-choice questions about '{selected_topic}' "
                f"at the {difficulty} level.\n"
                f"Difficulty guide: {DIFFICULTY_DESCRIPTIONS[difficulty]}"
            )
            raw = chat(system, user, temperature=0.8)
            # Try to parse JSON from the response
            try:
                # Strip markdown code fences if present
                cleaned = raw.strip()
                if cleaned.startswith("```"):
                    cleaned = cleaned.split("\n", 1)[1]
                if cleaned.endswith("```"):
                    cleaned = cleaned.rsplit("```", 1)[0]
                cleaned = cleaned.strip()
                st.session_state.quiz_questions = json.loads(cleaned)
            except json.JSONDecodeError:
                st.error("Failed to parse quiz. Please try again.")
                st.code(raw)
                st.session_state.quiz_questions = None

    if st.session_state.quiz_questions:
        questions = st.session_state.quiz_questions
        with st.form("quiz_form"):
            for i, q in enumerate(questions):
                st.markdown(f"**Q{i+1}.** {q['question']}")
                options = q.get("options", [])
                st.session_state.quiz_answers[i] = st.radio(
                    f"Select answer for Q{i+1}:",
                    options,
                    key=f"quiz_q_{i}",
                    label_visibility="collapsed",
                )
                st.markdown("---")

            submitted = st.form_submit_button("Submit Answers", type="primary")

        if submitted:
            st.session_state.quiz_submitted = True

        if st.session_state.quiz_submitted:
            score = 0
            st.markdown("## Results")
            for i, q in enumerate(questions):
                correct_letter = q.get("correct", "A")
                correct_option = None
                for opt in q.get("options", []):
                    if opt.startswith(correct_letter):
                        correct_option = opt
                        break
                if correct_option is None and q.get("options"):
                    correct_option = q["options"][0]

                user_answer = st.session_state.quiz_answers.get(i, "")
                is_correct = (user_answer == correct_option)
                if is_correct:
                    score += 1

                icon = "+" if is_correct else "-"
                label = "Correct" if is_correct else "Incorrect"
                with st.expander(f"Q{i+1}: {label} {icon}", expanded=not is_correct):
                    st.markdown(f"**Question:** {q['question']}")
                    st.markdown(f"**Your Answer:** {user_answer}")
                    st.markdown(f"**Correct Answer:** {correct_option}")
                    st.markdown(f"**Explanation:** {q.get('explanation', 'N/A')}")

            total = len(questions)
            pct = round(score / total * 100, 1) if total > 0 else 0
            if pct >= 80:
                css_class = "score-good"
            elif pct >= 50:
                css_class = "score-ok"
            else:
                css_class = "score-bad"

            st.markdown(
                f"### Score: <span class='{css_class}'>{score}/{total} ({pct}%)</span>",
                unsafe_allow_html=True,
            )

            record_quiz_result(selected_topic, difficulty, score, total)

            # ELI5 explanation option
            if st.button("Explain incorrect answers like I'm 5"):
                incorrect = [
                    q["question"] for i, q in enumerate(questions)
                    if st.session_state.quiz_answers.get(i, "") != (
                        next((o for o in q.get("options", []) if o.startswith(q.get("correct", "A"))), "")
                    )
                ]
                if incorrect:
                    with st.spinner("Simplifying..."):
                        eli5_system = (
                            "You are a patient teacher who explains AI/ML concepts to a 5-year-old. "
                            "Use simple analogies, everyday objects, and short sentences. "
                            "Make it fun and memorable."
                        )
                        eli5_user = (
                            "Explain the answers to these questions as if I'm 5 years old:\n\n"
                            + "\n".join(f"- {q}" for q in incorrect)
                        )
                        eli5 = chat(eli5_system, eli5_user)
                        st.markdown("#### ELI5 Explanations")
                        st.info(eli5)
                else:
                    st.success("You got everything right! No explanations needed.")


# ========================== SOCRATIC TUTOR TAB =============================

with tab_socratic:
    st.markdown(f"### Socratic Tutor  &mdash;  *{selected_topic}*")
    st.caption(
        "The Socratic tutor will guide you to discover answers through "
        "thought-provoking questions rather than giving you answers directly."
    )

    # Reset conversation when topic changes
    if st.session_state.socratic_topic != selected_topic:
        if st.button("Start New Socratic Session", type="primary"):
            st.session_state.socratic_topic = selected_topic
            st.session_state.socratic_messages = [
                {
                    "role": "system",
                    "content": (
                        f"You are a Socratic tutor specializing in AI/ML. The student wants to learn about '{selected_topic}'. "
                        f"Difficulty: {difficulty}.\n\n"
                        "RULES:\n"
                        "1. NEVER give direct answers. Always guide with questions.\n"
                        "2. Start by asking what the student already knows about the topic.\n"
                        "3. Build on their responses with progressively deeper questions.\n"
                        "4. If they're stuck, give a small hint as a question.\n"
                        "5. Celebrate when they reach insights on their own.\n"
                        "6. Use analogies and real-world examples in your questions.\n"
                        "7. After 5-6 exchanges, summarize what was learned."
                    ),
                }
            ]
            # Generate opening message
            with st.spinner("Starting session..."):
                opening = chat_multi(
                    st.session_state.socratic_messages + [
                        {"role": "user", "content": f"I want to learn about {selected_topic}. Let's begin!"}
                    ]
                )
                st.session_state.socratic_messages.append(
                    {"role": "user", "content": f"I want to learn about {selected_topic}. Let's begin!"}
                )
                st.session_state.socratic_messages.append(
                    {"role": "assistant", "content": opening}
                )
                # Update progress
                prog = st.session_state.progress
                prog["socratic_sessions"] += 1
                if selected_topic not in prog["topics_studied"]:
                    prog["topics_studied"].append(selected_topic)
                save_progress(prog)
            st.rerun()
    else:
        # Show conversation history
        for msg in st.session_state.socratic_messages:
            if msg["role"] == "system":
                continue
            with st.chat_message(msg["role"]):
                st.markdown(msg["content"])

        # Chat input
        user_input = st.chat_input("Your response...", key="socratic_input")
        if user_input:
            st.session_state.socratic_messages.append({"role": "user", "content": user_input})
            with st.chat_message("user"):
                st.markdown(user_input)

            with st.chat_message("assistant"):
                with st.spinner("Thinking..."):
                    reply = chat_multi(st.session_state.socratic_messages)
                    st.markdown(reply)
            st.session_state.socratic_messages.append({"role": "assistant", "content": reply})

        # End session button
        if st.button("End Session & Start New Topic"):
            st.session_state.socratic_topic = None
            st.session_state.socratic_messages = []
            st.rerun()


# ========================== FLASHCARDS TAB =================================

with tab_flash:
    st.markdown(f"### Flashcards  &mdash;  *{selected_topic}*")

    num_cards = st.slider("Number of flashcards", 5, 20, 10, key="flash_num")

    col_gen_f, col_reset_f = st.columns([1, 1])
    with col_gen_f:
        gen_flash = st.button("Generate Flashcards", type="primary", use_container_width=True)
    with col_reset_f:
        reset_flash = st.button("Reset Flashcards", use_container_width=True)

    if reset_flash:
        st.session_state.flashcards = None
        st.session_state.flashcard_index = 0
        st.session_state.flashcard_revealed = False
        st.rerun()

    if gen_flash:
        with st.spinner("Creating flashcards..."):
            system = (
                "You are an AI/ML flashcard generator. "
                "Return ONLY valid JSON, no markdown fences. "
                "Return a list of objects with keys: \"front\" (question/term), "
                "\"back\" (concise answer/definition), \"eli5\" (explain like I'm 5 version)."
            )
            user = (
                f"Create {num_cards} flashcards about '{selected_topic}' at {difficulty} level. "
                "Cover the most important concepts, formulas, and intuitions."
            )
            raw = chat(system, user, temperature=0.7)
            try:
                cleaned = raw.strip()
                if cleaned.startswith("```"):
                    cleaned = cleaned.split("\n", 1)[1]
                if cleaned.endswith("```"):
                    cleaned = cleaned.rsplit("```", 1)[0]
                st.session_state.flashcards = json.loads(cleaned.strip())
                st.session_state.flashcard_index = 0
                st.session_state.flashcard_revealed = False
            except json.JSONDecodeError:
                st.error("Failed to parse flashcards. Please try again.")
                st.code(raw)

    if st.session_state.flashcards:
        cards = st.session_state.flashcards
        idx = st.session_state.flashcard_index
        total = len(cards)

        st.progress((idx + 1) / total, text=f"Card {idx + 1} of {total}")

        card = cards[idx]

        # Front of card
        st.markdown(
            f"<div class='flashcard'><h3>Q: {card['front']}</h3></div>",
            unsafe_allow_html=True,
        )

        col_reveal, col_eli5 = st.columns(2)
        with col_reveal:
            if st.button("Reveal Answer", use_container_width=True, type="primary"):
                st.session_state.flashcard_revealed = True
                st.rerun()
        with col_eli5:
            if st.button("ELI5 Mode", use_container_width=True):
                st.session_state.flashcard_revealed = True
                st.rerun()

        if st.session_state.flashcard_revealed:
            st.markdown(f"**Answer:** {card['back']}")
            if card.get("eli5"):
                with st.expander("Explain Like I'm 5"):
                    st.markdown(card["eli5"])

            # Navigation
            col_prev, col_knew, col_didnt, col_next = st.columns(4)
            with col_prev:
                if idx > 0 and st.button("Previous", use_container_width=True):
                    st.session_state.flashcard_index -= 1
                    st.session_state.flashcard_revealed = False
                    st.rerun()
            with col_knew:
                if st.button("Knew It", use_container_width=True, type="primary"):
                    prog = st.session_state.progress
                    prog["flashcards_reviewed"] += 1
                    save_progress(prog)
                    if idx < total - 1:
                        st.session_state.flashcard_index += 1
                        st.session_state.flashcard_revealed = False
                        st.rerun()
                    else:
                        st.balloons()
                        st.success("You've completed all flashcards!")
            with col_didnt:
                if st.button("Didn't Know", use_container_width=True):
                    prog = st.session_state.progress
                    prog["flashcards_reviewed"] += 1
                    save_progress(prog)
                    if idx < total - 1:
                        st.session_state.flashcard_index += 1
                        st.session_state.flashcard_revealed = False
                        st.rerun()
                    else:
                        st.success("Review complete! Generate again to keep practicing.")
            with col_next:
                if idx < total - 1 and st.button("Skip", use_container_width=True):
                    st.session_state.flashcard_index += 1
                    st.session_state.flashcard_revealed = False
                    st.rerun()


# ========================== CODE CHALLENGE TAB =============================

with tab_code:
    st.markdown(f"### Code Challenge  &mdash;  *{selected_topic}*  ({difficulty})")

    gen_code = st.button("Generate Code Challenge", type="primary", key="gen_code_btn")
    if gen_code:
        st.session_state.code_hint_shown = False
        st.session_state.code_solution_shown = False
        with st.spinner("Creating challenge..."):
            system = (
                "You are an expert PyTorch/Python coding instructor. "
                "Return ONLY valid JSON, no markdown fences. "
                "Return an object with keys:\n"
                "- \"title\": challenge title\n"
                "- \"description\": detailed problem description\n"
                "- \"starter_code\": Python starter code with TODO comments\n"
                "- \"hint1\": a gentle nudge\n"
                "- \"hint2\": a more detailed hint\n"
                "- \"solution\": complete working solution\n"
                "- \"explanation\": step-by-step explanation of the solution\n"
                "- \"test_cases\": a string of Python code to test the solution"
            )
            user = (
                f"Create a PyTorch/Python coding challenge about '{selected_topic}' "
                f"at {difficulty} level. "
                f"Difficulty guide: {DIFFICULTY_DESCRIPTIONS[difficulty]}. "
                "The challenge should be practical and teach a real concept."
            )
            raw = chat(system, user, temperature=0.8)
            try:
                cleaned = raw.strip()
                if cleaned.startswith("```"):
                    cleaned = cleaned.split("\n", 1)[1]
                if cleaned.endswith("```"):
                    cleaned = cleaned.rsplit("```", 1)[0]
                st.session_state.code_challenge = json.loads(cleaned.strip())
            except json.JSONDecodeError:
                st.error("Failed to parse challenge. Please try again.")
                st.code(raw)

    if st.session_state.code_challenge:
        ch = st.session_state.code_challenge

        st.markdown(f"#### {ch.get('title', 'Code Challenge')}")
        st.markdown(ch.get("description", ""))

        st.markdown("##### Starter Code")
        st.code(ch.get("starter_code", "# No starter code"), language="python")

        # User solution area
        user_code = st.text_area(
            "Write your solution here:",
            value=ch.get("starter_code", ""),
            height=300,
            key="user_code_area",
        )

        col_h1, col_h2, col_sol = st.columns(3)
        with col_h1:
            if st.button("Hint 1", use_container_width=True):
                st.session_state.code_hint_shown = True
        with col_h2:
            if st.button("Hint 2", use_container_width=True):
                st.session_state.code_hint_shown = "full"
        with col_sol:
            if st.button("Show Solution", use_container_width=True, type="primary"):
                st.session_state.code_solution_shown = True
                prog = st.session_state.progress
                prog["code_challenges_completed"] += 1
                if selected_topic not in prog["topics_studied"]:
                    prog["topics_studied"].append(selected_topic)
                save_progress(prog)

        if st.session_state.code_hint_shown:
            st.info(f"**Hint 1:** {ch.get('hint1', 'Think about the core concept.')}")
        if st.session_state.code_hint_shown == "full":
            st.warning(f"**Hint 2:** {ch.get('hint2', 'Review the PyTorch documentation.')}")

        if st.session_state.code_solution_shown:
            st.markdown("##### Solution")
            st.code(ch.get("solution", "# No solution available"), language="python")
            st.markdown("##### Explanation")
            st.markdown(ch.get("explanation", ""))
            if ch.get("test_cases"):
                with st.expander("Test Cases"):
                    st.code(ch["test_cases"], language="python")

        # Ask for explanation
        if st.button("Explain this concept like I'm 5"):
            with st.spinner("Simplifying..."):
                eli5 = chat(
                    "Explain AI/ML coding concepts to a 5-year-old with fun analogies.",
                    f"Explain the concept behind this coding challenge in simple terms:\n\n"
                    f"Title: {ch.get('title', '')}\n"
                    f"Description: {ch.get('description', '')}",
                )
                st.markdown("#### ELI5 Explanation")
                st.info(eli5)


# ========================== PROGRESS TAB ===================================

with tab_progress:
    st.markdown("### Your Learning Progress")

    prog = st.session_state.progress

    # Summary metrics
    total_quizzes = sum(v["total"] for v in prog["quiz_scores"].values())
    total_correct = sum(v["correct"] for v in prog["quiz_scores"].values())
    accuracy = round(total_correct / total_quizzes * 100, 1) if total_quizzes > 0 else 0

    m1, m2, m3, m4, m5 = st.columns(5)
    m1.metric("Topics Explored", len(prog["topics_studied"]))
    m2.metric("Quiz Questions", total_quizzes)
    m3.metric("Accuracy", f"{accuracy}%")
    m4.metric("Flashcards", prog["flashcards_reviewed"])
    m5.metric("Code Challenges", prog["code_challenges_completed"])

    st.divider()

    # Radar chart of mastery by week
    mastery = compute_week_mastery()

    if HAS_PLOTLY:
        st.markdown("#### Topic Mastery by Week")
        short_labels = [w.split(": ")[1] if ": " in w else w for w in mastery.keys()]
        values = list(mastery.values())

        fig = go.Figure()
        fig.add_trace(go.Scatterpolar(
            r=values + [values[0]],  # close the polygon
            theta=short_labels + [short_labels[0]],
            fill="toself",
            fillcolor="rgba(108, 99, 255, 0.25)",
            line=dict(color="#6C63FF", width=2),
            name="Mastery %",
        ))
        fig.update_layout(
            polar=dict(
                radialaxis=dict(visible=True, range=[0, 100]),
                bgcolor="rgba(0,0,0,0)",
            ),
            showlegend=False,
            height=450,
            margin=dict(t=30, b=30),
        )
        st.plotly_chart(fig, use_container_width=True)

        # Bar chart of scores by topic
        if prog["quiz_scores"]:
            st.markdown("#### Quiz Scores by Topic & Difficulty")
            topics_list = []
            scores_list = []
            colors_list = []
            diff_colors = {"Beginner": "#2ECC71", "Intermediate": "#F39C12", "Advanced": "#E74C3C"}
            for key, val in prog["quiz_scores"].items():
                parts = key.rsplit("|", 1)
                t = parts[0]
                d = parts[1] if len(parts) > 1 else "Unknown"
                pct = round(val["correct"] / val["total"] * 100, 1) if val["total"] > 0 else 0
                topics_list.append(f"{t} ({d})")
                scores_list.append(pct)
                colors_list.append(diff_colors.get(d, "#3498DB"))

            fig2 = go.Figure(go.Bar(
                x=scores_list,
                y=topics_list,
                orientation="h",
                marker_color=colors_list,
                text=[f"{s}%" for s in scores_list],
                textposition="auto",
            ))
            fig2.update_layout(
                xaxis_title="Accuracy %",
                xaxis=dict(range=[0, 100]),
                height=max(300, len(topics_list) * 40),
                margin=dict(l=20, r=20, t=20, b=40),
            )
            st.plotly_chart(fig2, use_container_width=True)
    else:
        st.warning("Install `plotly` for interactive charts: `pip install plotly`")
        st.markdown("#### Mastery by Week")
        for week, pct in mastery.items():
            st.markdown(f"**{week}**: {pct}%")
            st.progress(pct / 100)

    # Recent activity
    st.divider()
    st.markdown("#### Recent Activity")
    history = prog.get("history", [])
    if history:
        for entry in reversed(history[-20:]):
            date_str = entry.get("date", "")[:10]
            if entry["type"] == "quiz":
                pct = round(entry["score"] / entry["total"] * 100) if entry["total"] > 0 else 0
                st.markdown(
                    f"- **{date_str}** | Quiz: *{entry['topic']}* ({entry['difficulty']}) "
                    f"-- {entry['score']}/{entry['total']} ({pct}%)"
                )
    else:
        st.info("No activity yet. Start a quiz or Socratic session to track your progress!")

    # Topics studied list
    st.divider()
    st.markdown("#### Topics Studied")
    if prog["topics_studied"]:
        cols = st.columns(3)
        for i, topic in enumerate(sorted(prog["topics_studied"])):
            cols[i % 3].markdown(f"- {topic}")
    else:
        st.info("No topics studied yet. Pick a topic from the sidebar and get started!")

    # Export / reset
    st.divider()
    col_export, col_clear = st.columns(2)
    with col_export:
        if st.button("Export Progress as JSON", use_container_width=True):
            st.download_button(
                "Download",
                data=json.dumps(prog, indent=2, default=str),
                file_name="ai_study_buddy_progress.json",
                mime="application/json",
            )
    with col_clear:
        if st.button("Reset All Progress", use_container_width=True, type="secondary"):
            st.session_state.progress = {
                "quiz_scores": {},
                "topics_studied": [],
                "flashcards_reviewed": 0,
                "code_challenges_completed": 0,
                "socratic_sessions": 0,
                "history": [],
            }
            save_progress(st.session_state.progress)
            st.success("Progress reset.")
            st.rerun()
