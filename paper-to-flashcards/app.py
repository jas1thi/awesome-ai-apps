"""
AI Paper-to-Flashcard Generator
================================
A Streamlit app that converts ML/AI papers into study flashcards
using OpenRouter and spaced repetition principles.
"""

import streamlit as st
import json
import os
import sys
import csv
import io
import time
import random
from datetime import datetime, timedelta
from pathlib import Path
from openai import OpenAI

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from shared_theme import inject_theme, app_header

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

DECKS_DIR = Path(__file__).parent / "flashcard_decks"
DECKS_DIR.mkdir(exist_ok=True)

FAMOUS_PAPERS = [
    "(select a paper)",
    "Attention Is All You Need",
    "BERT",
    "GPT-3",
    "ResNet",
    "AlexNet",
    "Dropout",
    "BatchNorm",
    "Adam Optimizer",
    "LoRA",
    "RAG",
    "RLHF (InstructGPT)",
    "Diffusion Models (DDPM)",
    "Vision Transformer (ViT)",
    "Mixture of Experts",
    "Flash Attention",
]

CARD_TYPES = ["Concept", "Compare", "Math", "Code", "Application", "Interview"]
DIFFICULTIES = ["Easy", "Medium", "Hard"]

DIFFICULTY_COLORS = {
    "Easy": "#22c55e",
    "Medium": "#f59e0b",
    "Hard": "#ef4444",
}

CATEGORY_EMOJI = {
    "Concept": "💡",
    "Compare": "⚖️",
    "Math": "📐",
    "Code": "💻",
    "Application": "🔧",
    "Interview": "🎤",
}

# ---------------------------------------------------------------------------
# Page config & CSS
# ---------------------------------------------------------------------------

st.set_page_config(page_title="Paper-to-Flashcards", page_icon="🧠", layout="wide")

inject_theme()
app_header("Paper to Flashcards", "Turn ML research papers into spaced-repetition study cards", "learning")

st.markdown(
    """
<style>
/* ---- Flashcard ---- */
.flashcard-container {
    perspective: 1000px;
    width: 100%;
    max-width: 700px;
    margin: 2rem auto;
    min-height: 320px;
}
.flashcard {
    position: relative;
    width: 100%;
    min-height: 320px;
    border-radius: 18px;
    box-shadow: 0 8px 32px rgba(0,0,0,0.12);
    transition: transform 0.6s cubic-bezier(.4,0,.2,1);
    transform-style: preserve-3d;
}
.flashcard.flipped { transform: rotateY(180deg); }
.flashcard-face {
    position: absolute;
    inset: 0;
    backface-visibility: hidden;
    border-radius: 18px;
    padding: 2.5rem 2rem;
    display: flex;
    flex-direction: column;
    justify-content: center;
    align-items: center;
    text-align: center;
}
.flashcard-front {
    background: linear-gradient(145deg, #6366f1 0%, #8b5cf6 100%);
    color: #ffffff;
    font-size: 1.25rem;
    line-height: 1.6;
    border-radius: 20px;
}
.flashcard-back {
    background: linear-gradient(145deg, #ffffff 0%, #f0f4ff 100%);
    color: #1e293b;
    transform: rotateY(180deg);
    font-size: 1.1rem;
    line-height: 1.7;
    overflow-y: auto;
    border: 1px solid #e2e8f0;
    border-radius: 20px;
}
.flashcard-back pre {
    text-align: left;
    background: #f8fafc;
    color: #334155;
    padding: 1rem;
    border-radius: 10px;
    border: 1px solid #e2e8f0;
    font-size: 0.85rem;
    overflow-x: auto;
    max-width: 100%;
}
</style>
""",
    unsafe_allow_html=True,
)

# ---------------------------------------------------------------------------
# Session state helpers
# ---------------------------------------------------------------------------


def _init_state():
    defaults = {
        # study
        "study_deck": [],
        "study_index": 0,
        "show_answer": False,
        "study_history": [],  # list of {card_id, rating, timestamp}
        "session_ratings": {},  # card_id -> list of ratings this session
        # stats
        "cards_studied_today": 0,
        "correct_today": 0,
        "study_dates": [],  # list of date strings
        # generation
        "generated_cards": [],
    }
    for k, v in defaults.items():
        if k not in st.session_state:
            st.session_state[k] = v


_init_state()

# ---------------------------------------------------------------------------
# OpenAI helper
# ---------------------------------------------------------------------------


def get_client() -> OpenAI:
    api_key = st.session_state.get("openai_api_key", "") or os.environ.get(
        "OPENAI_API_KEY", ""
    )
    if not api_key:
        st.error("Please enter your OpenRouter API key in the sidebar.")
        st.stop()
    return OpenAI(api_key=api_key, base_url="https://openrouter.ai/api/v1")


SYSTEM_PROMPT = """\
You are an expert AI/ML educator. Given the title or text of a research paper, \
generate high-quality study flashcards.

Return ONLY a JSON array. Each element must be an object with these keys:
  "front"            - the question (string)
  "back"             - the answer (string, may include markdown / code blocks)
  "difficulty"       - one of "Easy", "Medium", "Hard"
  "category"         - one of "Concept", "Compare", "Math", "Code", "Application", "Interview"
  "related_concepts" - list of 1-3 related topic strings

Guidelines:
- Generate between 10 and 30 cards.
- Mix all six category types.
- For Math cards, use LaTeX inside $...$ delimiters.
- For Code cards, provide short PyTorch snippets in ```python blocks.
- For Interview cards, phrase both question and ideal answer as if in a technical interview.
- Ensure a spread of difficulties (roughly 30% Easy, 40% Medium, 30% Hard).
- Answers should be concise but complete (2-6 sentences or a short code block).
"""


def generate_flashcards(topic: str, extra_text: str = "") -> list[dict]:
    client = get_client()
    user_msg = f"Paper: {topic}"
    if extra_text:
        user_msg += f"\n\nAdditional text/abstract:\n{extra_text}"

    with st.spinner("Generating flashcards ..."):
        resp = client.chat.completions.create(
            model="anthropic/claude-sonnet-4.6",
            temperature=0.7,
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT + "\n\nRespond in valid JSON."},
                {"role": "user", "content": user_msg},
            ],
        )
    raw = resp.choices[0].message.content
    data = json.loads(raw)
    # The model may wrap in {"cards": [...]} or return a bare list.
    if isinstance(data, list):
        cards = data
    elif isinstance(data, dict):
        cards = next(
            (v for v in data.values() if isinstance(v, list)),
            [],
        )
    else:
        cards = []

    # Assign ids
    for i, c in enumerate(cards):
        c["id"] = f"{topic[:20].replace(' ', '_')}_{i}_{int(time.time())}"
    return cards


# ---------------------------------------------------------------------------
# Deck persistence
# ---------------------------------------------------------------------------


def save_deck(name: str, cards: list[dict]):
    path = DECKS_DIR / f"{name}.json"
    with open(path, "w") as f:
        json.dump({"name": name, "created": datetime.now().isoformat(), "cards": cards}, f, indent=2)


def load_deck(path: Path) -> dict:
    with open(path) as f:
        return json.load(f)


def list_decks() -> list[Path]:
    return sorted(DECKS_DIR.glob("*.json"), key=os.path.getmtime, reverse=True)


def export_csv(cards: list[dict]) -> str:
    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(["front", "back", "tags"])
    for c in cards:
        tags = f"{c.get('difficulty', '')} {c.get('category', '')}"
        writer.writerow([c["front"], c["back"], tags.strip()])
    return buf.getvalue()


# ---------------------------------------------------------------------------
# Spaced repetition scheduler (simplified Leitner-style)
# ---------------------------------------------------------------------------


def build_study_queue(cards: list[dict]) -> list[dict]:
    """Order cards so that harder-rated ones appear sooner."""
    ratings = st.session_state.session_ratings
    buckets = {"again": [], "hard": [], "unrated": [], "good": [], "easy": []}
    for c in cards:
        history = ratings.get(c["id"], [])
        if not history:
            buckets["unrated"].append(c)
        else:
            last = history[-1]
            buckets[last].append(c)

    ordered = (
        buckets["again"]
        + buckets["hard"]
        + buckets["unrated"]
        + buckets["good"]
        + buckets["easy"]
    )
    # Shuffle within each bucket for variety
    for bucket in buckets.values():
        random.shuffle(bucket)
    return ordered


# ---------------------------------------------------------------------------
# UI Components
# ---------------------------------------------------------------------------


def render_difficulty_badge(difficulty: str) -> str:
    color = DIFFICULTY_COLORS.get(difficulty, "#64748b")
    return f'<span class="badge" style="background:{color}">{difficulty}</span>'


def render_category_badge(category: str) -> str:
    emoji = CATEGORY_EMOJI.get(category, "")
    return f'<span class="badge" style="background:#6366f1">{emoji} {category}</span>'


def render_flashcard(card: dict, show_back: bool):
    flipped_class = "flipped" if show_back else ""
    back_html = card["back"].replace("\n", "<br>")
    # Render code blocks properly
    if "```" in card["back"]:
        parts = card["back"].split("```")
        rendered = []
        for idx, part in enumerate(parts):
            if idx % 2 == 1:
                lang_and_code = part.split("\n", 1)
                code = lang_and_code[1] if len(lang_and_code) > 1 else lang_and_code[0]
                rendered.append(f"<pre><code>{code}</code></pre>")
            else:
                rendered.append(part.replace("\n", "<br>"))
        back_html = "".join(rendered)

    badges = render_difficulty_badge(card.get("difficulty", "Medium")) + render_category_badge(
        card.get("category", "Concept")
    )

    st.markdown(
        f"""
    <div class="flashcard-container">
        <div class="flashcard {flipped_class}">
            <div class="flashcard-face flashcard-front">
                <div style="margin-bottom:1rem">{badges}</div>
                <div>{card["front"]}</div>
            </div>
            <div class="flashcard-face flashcard-back">
                <div style="margin-bottom:1rem">{badges}</div>
                <div>{back_html}</div>
            </div>
        </div>
    </div>
    """,
        unsafe_allow_html=True,
    )


# ---------------------------------------------------------------------------
# Sidebar
# ---------------------------------------------------------------------------

with st.sidebar:
    st.title("Settings")
    api_key_input = st.text_input("OpenRouter API Key", type="password", key="openai_api_key",
                                      help="Your OpenRouter API key (openrouter.ai)")
    st.caption("Your key is never stored on disk.")
    st.divider()
    st.markdown("**Paper-to-Flashcards**")
    st.caption("Generate, study, and manage AI/ML flashcard decks with spaced repetition.")

# ---------------------------------------------------------------------------
# Tabs
# ---------------------------------------------------------------------------

tab_gen, tab_study, tab_decks, tab_stats = st.tabs(
    ["Generate", "Study", "My Decks", "Stats"]
)

# ========================== GENERATE TAB ==========================
with tab_gen:
    st.header("Generate Flashcards")

    input_method = st.radio(
        "Input method",
        ["Famous paper", "Paper title", "Paste text"],
        horizontal=True,
    )

    topic = ""
    extra_text = ""

    if input_method == "Famous paper":
        selection = st.selectbox("Choose a well-known paper", FAMOUS_PAPERS)
        if selection != FAMOUS_PAPERS[0]:
            topic = selection

    elif input_method == "Paper title":
        topic = st.text_input("Enter the paper title")

    else:
        topic = st.text_input("Paper title (optional, for labeling)")
        extra_text = st.text_area("Paste abstract or full text", height=250)
        if not topic and extra_text:
            topic = extra_text[:60] + "..."

    num_cards = st.slider("Target number of cards", 10, 30, 15)

    if st.button("Generate Flashcards", type="primary", disabled=not topic):
        cards = generate_flashcards(topic, extra_text)
        # Trim to requested count (model may over/under generate)
        if len(cards) > num_cards:
            cards = cards[:num_cards]
        st.session_state.generated_cards = cards
        st.success(f"Generated {len(cards)} flashcards for **{topic}**")

    # Preview generated cards
    cards = st.session_state.generated_cards
    if cards:
        st.subheader(f"Preview ({len(cards)} cards)")

        # Filters
        col_f1, col_f2 = st.columns(2)
        with col_f1:
            diff_filter = st.multiselect("Filter by difficulty", DIFFICULTIES, default=DIFFICULTIES)
        with col_f2:
            cat_filter = st.multiselect("Filter by category", CARD_TYPES, default=CARD_TYPES)

        filtered = [
            c
            for c in cards
            if c.get("difficulty", "Medium") in diff_filter
            and c.get("category", "Concept") in cat_filter
        ]

        for i, card in enumerate(filtered):
            with st.expander(
                f"{CATEGORY_EMOJI.get(card.get('category',''), '')} "
                f"[{card.get('difficulty','Medium')}] {card['front'][:80]}"
            ):
                st.markdown(f"**Answer:** {card['back']}")
                if card.get("related_concepts"):
                    st.caption(f"Related: {', '.join(card['related_concepts'])}")

        st.divider()

        # Save deck
        col_s1, col_s2 = st.columns([3, 1])
        with col_s1:
            deck_name = st.text_input(
                "Deck name",
                value=topic.replace(" ", "_").replace("/", "-")[:50] if topic else "my_deck",
            )
        with col_s2:
            st.write("")  # spacer
            st.write("")
            if st.button("Save Deck"):
                save_deck(deck_name, cards)
                st.success(f"Saved **{deck_name}** ({len(cards)} cards)")

# ========================== STUDY TAB ==========================
with tab_study:
    st.header("Study Mode")

    # Deck selection
    deck_files = list_decks()
    if not deck_files and not st.session_state.study_deck:
        st.info("No decks found. Generate some flashcards first, save a deck, then come back here.")
    else:
        deck_options = ["-- select a deck --"] + [p.stem for p in deck_files]
        if st.session_state.generated_cards:
            deck_options.insert(1, "(use just-generated cards)")

        chosen = st.selectbox("Choose a deck to study", deck_options, key="study_deck_select")

        load_clicked = st.button("Load Deck for Study")

        if load_clicked:
            if chosen == "(use just-generated cards)":
                st.session_state.study_deck = list(st.session_state.generated_cards)
            elif chosen != "-- select a deck --":
                path = DECKS_DIR / f"{chosen}.json"
                data = load_deck(path)
                st.session_state.study_deck = data.get("cards", [])
            st.session_state.study_index = 0
            st.session_state.show_answer = False
            st.session_state.session_ratings = {}
            st.rerun()

        deck = st.session_state.study_deck
        if deck:
            queue = build_study_queue(deck)
            idx = st.session_state.study_index

            if idx >= len(queue):
                st.balloons()
                st.success("You have reviewed all cards in this session!")
                total = len(st.session_state.session_ratings)
                if total:
                    good_count = sum(
                        1
                        for ratings in st.session_state.session_ratings.values()
                        if ratings[-1] in ("easy", "good")
                    )
                    st.metric("Accuracy", f"{good_count / total * 100:.0f}%")
                if st.button("Restart Deck"):
                    st.session_state.study_index = 0
                    st.session_state.show_answer = False
                    st.session_state.session_ratings = {}
                    st.rerun()
            else:
                card = queue[idx]

                # Progress
                progress = idx / len(queue)
                st.progress(progress, text=f"Card {idx + 1} of {len(queue)}")

                # Render card
                render_flashcard(card, st.session_state.show_answer)

                if not st.session_state.show_answer:
                    col_center = st.columns([1, 2, 1])[1]
                    with col_center:
                        if st.button("Reveal Answer", use_container_width=True, type="primary"):
                            st.session_state.show_answer = True
                            st.rerun()
                else:
                    st.markdown("#### How well did you know this?")
                    cols = st.columns(4)
                    labels = ["Again", "Hard", "Good", "Easy"]
                    colors_map = {
                        "Again": "secondary",
                        "Hard": "secondary",
                        "Good": "primary",
                        "Easy": "primary",
                    }
                    for ci, label in enumerate(labels):
                        with cols[ci]:
                            if st.button(label, use_container_width=True):
                                cid = card["id"]
                                if cid not in st.session_state.session_ratings:
                                    st.session_state.session_ratings[cid] = []
                                st.session_state.session_ratings[cid].append(label.lower())

                                # Stats tracking
                                st.session_state.cards_studied_today += 1
                                if label.lower() in ("easy", "good"):
                                    st.session_state.correct_today += 1
                                today_str = datetime.now().strftime("%Y-%m-%d")
                                if today_str not in st.session_state.study_dates:
                                    st.session_state.study_dates.append(today_str)

                                st.session_state.study_index += 1
                                st.session_state.show_answer = False
                                st.rerun()

# ========================== MY DECKS TAB ==========================
with tab_decks:
    st.header("My Decks")

    deck_files = list_decks()
    if not deck_files:
        st.info("No saved decks yet. Generate and save some flashcards first.")
    else:
        for dp in deck_files:
            data = load_deck(dp)
            card_count = len(data.get("cards", []))
            created = data.get("created", "unknown")[:10]

            col1, col2, col3, col4 = st.columns([3, 1, 1, 1])
            with col1:
                st.markdown(f"**{data.get('name', dp.stem)}**")
                st.caption(f"{card_count} cards | Created {created}")
            with col2:
                if st.button("View", key=f"view_{dp.stem}"):
                    st.session_state[f"viewing_{dp.stem}"] = not st.session_state.get(
                        f"viewing_{dp.stem}", False
                    )
            with col3:
                csv_data = export_csv(data.get("cards", []))
                st.download_button(
                    "CSV",
                    csv_data,
                    file_name=f"{dp.stem}.csv",
                    mime="text/csv",
                    key=f"csv_{dp.stem}",
                )
            with col4:
                if st.button("Delete", key=f"del_{dp.stem}"):
                    dp.unlink()
                    st.rerun()

            if st.session_state.get(f"viewing_{dp.stem}", False):
                deck_cards = data.get("cards", [])
                diff_filter_d = st.multiselect(
                    "Difficulty",
                    DIFFICULTIES,
                    default=DIFFICULTIES,
                    key=f"df_{dp.stem}",
                )
                cat_filter_d = st.multiselect(
                    "Category",
                    CARD_TYPES,
                    default=CARD_TYPES,
                    key=f"cf_{dp.stem}",
                )
                for c in deck_cards:
                    if (
                        c.get("difficulty", "Medium") in diff_filter_d
                        and c.get("category", "Concept") in cat_filter_d
                    ):
                        with st.expander(f"{c['front'][:90]}"):
                            st.markdown(c["back"])

            st.divider()

        # Combine decks
        st.subheader("Combine Decks")
        selected_decks = st.multiselect(
            "Select decks to combine",
            [dp.stem for dp in deck_files],
            key="combine_select",
        )
        combine_name = st.text_input("Combined deck name", value="combined_deck")
        if st.button("Combine", disabled=len(selected_decks) < 2):
            all_cards = []
            for name in selected_decks:
                d = load_deck(DECKS_DIR / f"{name}.json")
                all_cards.extend(d.get("cards", []))
            save_deck(combine_name, all_cards)
            st.success(f"Combined {len(all_cards)} cards into **{combine_name}**")
            st.rerun()

# ========================== STATS TAB ==========================
with tab_stats:
    st.header("Study Statistics")

    studied = st.session_state.cards_studied_today
    correct = st.session_state.correct_today
    accuracy = (correct / studied * 100) if studied else 0
    dates = st.session_state.study_dates
    streak = len(dates)

    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.markdown(
            f'<div class="stat-card"><h2>{studied}</h2><p>Cards Studied Today</p></div>',
            unsafe_allow_html=True,
        )
    with col2:
        st.markdown(
            f'<div class="stat-card"><h2>{accuracy:.0f}%</h2><p>Accuracy Rate</p></div>',
            unsafe_allow_html=True,
        )
    with col3:
        st.markdown(
            f'<div class="stat-card"><h2>{streak}</h2><p>Day Streak</p></div>',
            unsafe_allow_html=True,
        )
    with col4:
        total_decks = len(list_decks())
        st.markdown(
            f'<div class="stat-card"><h2>{total_decks}</h2><p>Saved Decks</p></div>',
            unsafe_allow_html=True,
        )

    st.divider()

    # Most challenging topics
    st.subheader("Most Challenging Cards")
    ratings = st.session_state.session_ratings
    if ratings:
        hard_cards = []
        for cid, rats in ratings.items():
            hard_count = sum(1 for r in rats if r in ("hard", "again"))
            if hard_count > 0:
                # Find card text
                card_text = cid  # fallback
                for c in st.session_state.study_deck:
                    if c.get("id") == cid:
                        card_text = c["front"]
                        break
                hard_cards.append({"card": card_text, "hard_count": hard_count})

        hard_cards.sort(key=lambda x: x["hard_count"], reverse=True)
        if hard_cards:
            for hc in hard_cards[:10]:
                st.markdown(
                    f"- **{hc['hard_count']}x** marked hard/again: {hc['card'][:100]}"
                )
        else:
            st.info("No difficult cards recorded yet. Keep studying!")
    else:
        st.info("Start a study session to see which topics challenge you most.")

    st.divider()

    # Session breakdown
    st.subheader("Session Breakdown")
    if ratings:
        all_ratings = [r for rats in ratings.values() for r in rats]
        rating_counts = {label: all_ratings.count(label) for label in ["easy", "good", "hard", "again"]}
        import pandas as pd

        df = pd.DataFrame(
            {"Rating": list(rating_counts.keys()), "Count": list(rating_counts.values())}
        )
        st.bar_chart(df.set_index("Rating"))
    else:
        st.info("No study data yet for this session.")
