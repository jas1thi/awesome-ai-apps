"""
PromptDuel -- Side-by-side LLM prompt comparison tool.
Built by Jaswanthi Boyapati.
"""

import os
import time
from datetime import datetime

import streamlit as st
from openai import OpenAI
from dotenv import load_dotenv

from templates import PROMPT_TEMPLATES

# ---------------------------------------------------------------------------
# Config & Constants
# ---------------------------------------------------------------------------

load_dotenv()

MODELS = {
    "GPT-4o": "gpt-4o",
    "GPT-4o-mini": "gpt-4o-mini",
    "Claude Sonnet": "claude-sonnet-4-20250514",
    "Claude Haiku": "claude-haiku-4-20250414",
}

# Rough cost per 1K tokens (input / output) for estimation
COST_PER_1K = {
    "gpt-4o":                   {"input": 0.0025, "output": 0.0100},
    "gpt-4o-mini":              {"input": 0.00015, "output": 0.0006},
    "claude-sonnet-4-20250514":  {"input": 0.003, "output": 0.015},
    "claude-haiku-4-20250414":   {"input": 0.0008, "output": 0.004},
}

# ---------------------------------------------------------------------------
# Custom CSS
# ---------------------------------------------------------------------------

CUSTOM_CSS = """
<style>
/* ---------- Google Fonts ---------- */
@import url('https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@500;700&family=Inter:wght@400;500;600&family=JetBrains+Mono:wght@400;500;700&display=swap');

/* ---------- Animations ---------- */
@keyframes gradient-shift {
    0%   { background-position: 0% 50%; }
    50%  { background-position: 100% 50%; }
    100% { background-position: 0% 50%; }
}
@keyframes pulse-glow {
    0%, 100% { box-shadow: 0 0 8px rgba(250,204,21,0.4), 0 0 20px rgba(250,204,21,0.2); }
    50%      { box-shadow: 0 0 16px rgba(250,204,21,0.7), 0 0 40px rgba(250,204,21,0.35); }
}
@keyframes shake {
    0%, 100% { transform: scale(1.05) translateX(0); }
    20%  { transform: scale(1.05) translateX(-3px); }
    40%  { transform: scale(1.05) translateX(3px); }
    60%  { transform: scale(1.05) translateX(-2px); }
    80%  { transform: scale(1.05) translateX(2px); }
}
@keyframes vs-pulse {
    0%, 100% { text-shadow: 0 0 20px rgba(139,92,246,0.5), 0 0 40px rgba(59,130,246,0.3); }
    50%      { text-shadow: 0 0 30px rgba(139,92,246,0.8), 0 0 60px rgba(59,130,246,0.5); }
}

/* ---------- Global ---------- */
[data-testid="stAppViewContainer"] {
    background: #08081a !important;
    background-image:
        radial-gradient(ellipse at 0% 0%, rgba(59,130,246,0.08) 0%, transparent 50%),
        radial-gradient(ellipse at 100% 100%, rgba(139,92,246,0.08) 0%, transparent 50%),
        radial-gradient(ellipse at 100% 0%, rgba(236,72,153,0.05) 0%, transparent 50%) !important;
    font-family: 'Inter', sans-serif !important;
    color: #e2e8f0;
}

[data-testid="stSidebar"] {
    background: #0a0a1f !important;
    border-right: 1px solid rgba(139,92,246,0.15);
}

[data-testid="stSidebar"] * {
    font-family: 'Inter', sans-serif !important;
}

h1, h2, h3, h4 {
    font-family: 'Space Grotesk', sans-serif !important;
}

body, p, span, div, label {
    font-family: 'Inter', sans-serif !important;
}

/* Streamlit element overrides */
.stTextArea textarea, .stTextInput input {
    font-family: 'JetBrains Mono', monospace !important;
    background: rgba(255,255,255,0.03) !important;
    border: 1px solid rgba(255,255,255,0.08) !important;
    color: #e2e8f0 !important;
    border-radius: 10px !important;
    transition: border-color 0.3s ease, box-shadow 0.3s ease;
}
.stTextArea textarea:focus, .stTextInput input:focus {
    border-color: rgba(139,92,246,0.5) !important;
    box-shadow: 0 0 12px rgba(139,92,246,0.15) !important;
}

.stSelectbox > div > div {
    background: rgba(255,255,255,0.04) !important;
    border: 1px solid rgba(255,255,255,0.1) !important;
    border-radius: 10px !important;
    transition: border-color 0.3s ease;
}

/* ---------- Header ---------- */
.duel-header {
    text-align: center;
    padding: 2rem 0 1.5rem;
}
.duel-header h1 {
    background: linear-gradient(135deg, #3B82F6 0%, #8B5CF6 40%, #EC4899 100%);
    background-size: 200% 200%;
    animation: gradient-shift 4s ease infinite;
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    font-family: 'Space Grotesk', sans-serif !important;
    font-size: 3rem;
    font-weight: 700;
    margin-bottom: 0;
    letter-spacing: 2px;
}
.duel-header p {
    color: #64748b;
    font-family: 'Inter', sans-serif !important;
    font-size: 1.05rem;
    margin-top: 0.4rem;
    letter-spacing: 0.5px;
}

/* ---------- VS Divider ---------- */
.vs-divider {
    text-align: center;
    padding: 1rem 0;
}
.vs-divider span {
    font-family: 'Space Grotesk', sans-serif;
    font-size: 2.2rem;
    font-weight: 700;
    background: linear-gradient(135deg, #3B82F6, #8B5CF6);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    animation: vs-pulse 2s ease-in-out infinite;
    letter-spacing: 4px;
}

/* ---------- Cards ---------- */
.side-card {
    background: rgba(255,255,255,0.03);
    backdrop-filter: blur(12px);
    -webkit-backdrop-filter: blur(12px);
    border: 1px solid rgba(255,255,255,0.06);
    border-radius: 16px;
    padding: 1.25rem;
    margin-bottom: 1rem;
    transition: border-color 0.3s ease, box-shadow 0.3s ease;
}
.side-card:hover {
    border-color: rgba(255,255,255,0.12);
}
.side-card-left  { border-top: 3px solid #3B82F6; }
.side-card-right { border-top: 3px solid #8B5CF6; }

/* ---------- Duel Button ---------- */
.duel-btn-wrap { text-align: center; margin: 2rem 0; }
div.stButton > button[kind="primary"] {
    background: linear-gradient(135deg, #EF4444 0%, #F97316 100%) !important;
    color: white !important;
    font-family: 'Space Grotesk', sans-serif !important;
    font-size: 1.4rem !important;
    font-weight: 700 !important;
    letter-spacing: 5px !important;
    text-transform: uppercase !important;
    padding: 0.85rem 3.5rem !important;
    border: none !important;
    border-radius: 16px !important;
    box-shadow: 0 0 30px rgba(239,68,68,0.35), 0 0 60px rgba(249,115,22,0.15);
    transition: transform 0.2s ease, box-shadow 0.2s ease;
}
div.stButton > button[kind="primary"]:hover {
    transform: scale(1.05);
    box-shadow: 0 0 40px rgba(239,68,68,0.55), 0 0 80px rgba(249,115,22,0.25);
    animation: shake 0.4s ease;
}

/* ---------- Result cards ---------- */
.result-card {
    background: rgba(255,255,255,0.04);
    backdrop-filter: blur(16px);
    -webkit-backdrop-filter: blur(16px);
    border-radius: 14px;
    padding: 1.4rem;
    border: 1px solid rgba(255,255,255,0.07);
    min-height: 200px;
    color: #e2e8f0;
    white-space: pre-wrap;
    font-family: 'Inter', sans-serif;
    font-size: 0.95rem;
    line-height: 1.7;
    transition: border-color 0.3s ease;
}
.result-card-left {
    border-left: 3px solid rgba(59,130,246,0.5);
}
.result-card-right {
    border-left: 3px solid rgba(139,92,246,0.5);
}
.result-card:hover {
    border-color: rgba(255,255,255,0.15);
}

/* ---------- Winner Badge ---------- */
.winner-badge {
    display: inline-block;
    background: linear-gradient(135deg, #facc15, #f59e0b);
    color: #08081a;
    font-family: 'Space Grotesk', sans-serif;
    font-weight: 700;
    padding: 0.4rem 1.2rem;
    border-radius: 24px;
    font-size: 0.85rem;
    letter-spacing: 2px;
    animation: pulse-glow 2s ease-in-out infinite;
    margin-bottom: 0.6rem;
}

/* ---------- Metric pill ---------- */
.metric-pill {
    display: inline-block;
    background: rgba(255,255,255,0.04);
    backdrop-filter: blur(8px);
    border: 1px solid rgba(255,255,255,0.08);
    border-radius: 12px;
    padding: 0.6rem 1.1rem;
    margin: 0.3rem;
    text-align: center;
    min-width: 130px;
    transition: border-color 0.3s ease, transform 0.3s ease;
}
.metric-pill:hover {
    border-color: rgba(255,255,255,0.18);
    transform: translateY(-1px);
}
.metric-pill .label { color: #64748b; font-size: 0.73rem; text-transform: uppercase; letter-spacing: 1px; font-family: 'Inter', sans-serif; }
.metric-pill .value { color: #e2e8f0; font-size: 1.15rem; font-weight: 600; font-family: 'Space Grotesk', sans-serif; }
.metric-pill.winner { border-color: rgba(34,197,94,0.4); background: rgba(34,197,94,0.08); }
.metric-pill.winner .value { color: #4ade80; }

/* ---------- Vote buttons ---------- */
.vote-section { text-align: center; margin: 2rem 0 1rem; }

div.stButton > button {
    font-family: 'Space Grotesk', sans-serif !important;
    border-radius: 12px !important;
    font-weight: 600 !important;
    transition: all 0.3s ease !important;
    border: 1px solid rgba(255,255,255,0.1) !important;
}
div.stButton > button:hover {
    transform: translateY(-2px);
    box-shadow: 0 4px 20px rgba(139,92,246,0.2);
}

/* ---------- Template chip ---------- */
.tmpl-chip {
    display: inline-block;
    background: rgba(59,130,246,0.1);
    border: 1px solid rgba(59,130,246,0.2);
    border-radius: 10px;
    padding: 0.35rem 0.8rem;
    margin: 0.25rem;
    font-size: 0.8rem;
    color: #93c5fd;
    cursor: pointer;
    transition: all 0.3s ease;
}
.tmpl-chip:hover {
    transform: translateY(-2px);
    border-color: rgba(59,130,246,0.5);
    box-shadow: 0 4px 16px rgba(59,130,246,0.15);
    background: rgba(59,130,246,0.18);
}

/* ---------- History item ---------- */
.history-item {
    background: rgba(255,255,255,0.03);
    border-radius: 12px;
    padding: 0.7rem 0.9rem;
    margin-bottom: 0.6rem;
    border-left: 3px solid #8B5CF6;
    font-size: 0.82rem;
    color: #cbd5e1;
    transition: background 0.3s ease, border-color 0.3s ease;
}
.history-item:hover {
    background: rgba(255,255,255,0.06);
    border-left-color: #a78bfa;
}

/* ---------- Sidebar section ---------- */
.sidebar-section-title {
    font-family: 'Space Grotesk', sans-serif;
    font-size: 0.82rem;
    font-weight: 700;
    letter-spacing: 2.5px;
    color: #8B5CF6;
    margin-top: 1.8rem;
    margin-bottom: 0.5rem;
    text-transform: uppercase;
}

/* ---------- Footer ---------- */
.footer {
    text-align: center;
    color: #475569;
    font-size: 0.78rem;
    margin-top: 3rem;
    padding-bottom: 1rem;
    font-family: 'Inter', sans-serif;
    letter-spacing: 0.5px;
}

/* ---------- Scrollbar ---------- */
::-webkit-scrollbar { width: 6px; }
::-webkit-scrollbar-track { background: #08081a; }
::-webkit-scrollbar-thumb { background: rgba(139,92,246,0.3); border-radius: 3px; }
::-webkit-scrollbar-thumb:hover { background: rgba(139,92,246,0.5); }

/* ---------- Horizontal rule ---------- */
hr { border-color: rgba(255,255,255,0.06) !important; }
</style>
"""

# ---------------------------------------------------------------------------
# Session State Initialization
# ---------------------------------------------------------------------------

def init_state():
    defaults = {
        "history": [],
        "favorites": [],
        "votes": {"left": 0, "right": 0, "tie": 0},
        "last_results": None,
    }
    for k, v in defaults.items():
        if k not in st.session_state:
            st.session_state[k] = v

# ---------------------------------------------------------------------------
# API Call Helper
# ---------------------------------------------------------------------------

def call_llm(prompt: str, model_id: str, temperature: float, max_tokens: int) -> dict:
    """Call an LLM via the OpenAI SDK and return result dict."""
    api_key = os.getenv("OPENAI_API_KEY", "")
    if not api_key:
        return {
            "text": "[Error] No API key found. Set OPENAI_API_KEY in your .env file.",
            "time_s": 0,
            "prompt_tokens": 0,
            "completion_tokens": 0,
            "total_tokens": 0,
            "cost": 0.0,
        }

    client = OpenAI(api_key=api_key)

    start = time.perf_counter()
    try:
        response = client.chat.completions.create(
            model=model_id,
            messages=[{"role": "user", "content": prompt}],
            temperature=temperature,
            max_tokens=max_tokens,
        )
        elapsed = time.perf_counter() - start

        usage = response.usage
        prompt_tok = usage.prompt_tokens if usage else 0
        comp_tok = usage.completion_tokens if usage else 0
        total_tok = prompt_tok + comp_tok

        costs = COST_PER_1K.get(model_id, {"input": 0, "output": 0})
        est_cost = (prompt_tok / 1000) * costs["input"] + (comp_tok / 1000) * costs["output"]

        return {
            "text": response.choices[0].message.content,
            "time_s": round(elapsed, 2),
            "prompt_tokens": prompt_tok,
            "completion_tokens": comp_tok,
            "total_tokens": total_tok,
            "cost": round(est_cost, 6),
        }
    except Exception as exc:
        elapsed = time.perf_counter() - start
        return {
            "text": f"[Error] {exc}",
            "time_s": round(elapsed, 2),
            "prompt_tokens": 0,
            "completion_tokens": 0,
            "total_tokens": 0,
            "cost": 0.0,
        }

# ---------------------------------------------------------------------------
# UI Helpers
# ---------------------------------------------------------------------------

def render_metric(label: str, value: str):
    return f'<div class="metric-pill"><div class="label">{label}</div><div class="value">{value}</div></div>'


def render_results(left: dict, right: dict, left_label: str, right_label: str):
    """Render the duel results section."""

    # Determine winners per metric
    time_winner = "left" if left["time_s"] < right["time_s"] else ("right" if right["time_s"] < left["time_s"] else "tie")
    cost_winner = "left" if left["cost"] < right["cost"] else ("right" if right["cost"] < left["cost"] else "tie")

    st.markdown("---")
    st.markdown(
        '<div class="vs-divider"><span>VS</span></div>'
        '<h2 style="text-align:center; background:linear-gradient(135deg,#3B82F6,#8B5CF6);'
        '-webkit-background-clip:text;-webkit-text-fill-color:transparent;font-family:Space Grotesk,sans-serif;">'
        'RESULTS</h2>',
        unsafe_allow_html=True,
    )

    col_l, col_r = st.columns(2)

    for col, side, data, label, color in [
        (col_l, "left", left, left_label, "#3B82F6"),
        (col_r, "right", right, right_label, "#8B5CF6"),
    ]:
        with col:
            # Winner badge
            is_faster = (time_winner == side)
            is_cheaper = (cost_winner == side)
            if is_faster and is_cheaper:
                st.markdown('<div class="winner-badge">\U0001f451 WINNER</div>', unsafe_allow_html=True)

            st.markdown(f"<h4 style='color:{color};'>{label}</h4>", unsafe_allow_html=True)

            # Metrics row
            speed_class = " winner" if (time_winner == side) else ""
            cost_class = " winner" if (cost_winner == side) else ""
            speed_badge = " &#9889;" if (time_winner == side) else ""
            cost_badge = " &#128176;" if (cost_winner == side) else ""

            metrics_html = (
                f'<div class="metric-pill{speed_class}"><div class="label">Time{speed_badge}</div><div class="value">{data["time_s"]}s</div></div>'
                + render_metric("Tokens", str(data["total_tokens"]))
                + f'<div class="metric-pill{cost_class}"><div class="label">Est. Cost{cost_badge}</div><div class="value">${data["cost"]:.5f}</div></div>'
            )
            st.markdown(metrics_html, unsafe_allow_html=True)

            card_side_class = "result-card-left" if side == "left" else "result-card-right"
            st.markdown(f'<div class="result-card {card_side_class}">{data["text"]}</div>', unsafe_allow_html=True)

    # ---- Vote Section ----
    st.markdown("---")
    st.markdown(
        '<div class="vote-section"><h3 style="background:linear-gradient(135deg,#facc15,#f59e0b);'
        '-webkit-background-clip:text;-webkit-text-fill-color:transparent;'
        'font-family:Space Grotesk,sans-serif;">CAST YOUR VOTE</h3></div>',
        unsafe_allow_html=True,
    )

    vcol1, vcol2, vcol3 = st.columns([1, 1, 1])
    with vcol1:
        if st.button(f"Left Wins ({left_label})", use_container_width=True):
            st.session_state.votes["left"] += 1
            st.toast(f"Vote recorded for {left_label}!", icon="\U0001f3c6")
    with vcol2:
        if st.button("It's a Tie", use_container_width=True):
            st.session_state.votes["tie"] += 1
            st.toast("Tie recorded!", icon="\U0001f91d")
    with vcol3:
        if st.button(f"Right Wins ({right_label})", use_container_width=True):
            st.session_state.votes["right"] += 1
            st.toast(f"Vote recorded for {right_label}!", icon="\U0001f3c6")

    # Show cumulative vote tally
    v = st.session_state.votes
    total_votes = v["left"] + v["right"] + v["tie"]
    if total_votes > 0:
        st.markdown(
            f"<p style='text-align:center;color:#94a3b8;font-size:0.85rem;'>"
            f"Session tally &mdash; Left: {v['left']} | Tie: {v['tie']} | Right: {v['right']}"
            f"</p>",
            unsafe_allow_html=True,
        )


# ---------------------------------------------------------------------------
# Sidebar
# ---------------------------------------------------------------------------

def render_sidebar():
    with st.sidebar:
        st.markdown('<div class="sidebar-section-title">TEMPLATE LIBRARY</div>', unsafe_allow_html=True)

        category = st.selectbox("Category", list(PROMPT_TEMPLATES.keys()))
        templates_in_cat = PROMPT_TEMPLATES[category]
        template_name = st.selectbox("Template", list(templates_in_cat.keys()))

        tmpl = templates_in_cat[template_name]
        st.caption(tmpl["description"])
        st.code(tmpl["prompt"][:200] + ("..." if len(tmpl["prompt"]) > 200 else ""), language="text")

        lcol, rcol = st.columns(2)
        with lcol:
            if st.button("Load Left", use_container_width=True):
                st.session_state["load_left"] = tmpl["prompt"]
        with rcol:
            if st.button("Load Right", use_container_width=True):
                st.session_state["load_right"] = tmpl["prompt"]

        # ---- Favorites ----
        st.markdown('<div class="sidebar-section-title">FAVORITES</div>', unsafe_allow_html=True)
        if st.session_state.favorites:
            for i, fav in enumerate(st.session_state.favorites):
                label = fav[:50] + "..." if len(fav) > 50 else fav
                st.markdown(f'<div class="tmpl-chip">{label}</div>', unsafe_allow_html=True)
        else:
            st.caption("No favorites yet. Save prompts from the main area.")

        # ---- History ----
        st.markdown('<div class="sidebar-section-title">DUEL HISTORY</div>', unsafe_allow_html=True)
        if st.session_state.history:
            for entry in reversed(st.session_state.history[-10:]):
                st.markdown(
                    f'<div class="history-item">'
                    f'<strong>{entry["timestamp"]}</strong><br>'
                    f'{entry["left_model"]} vs {entry["right_model"]}<br>'
                    f'Time: {entry["left_time"]}s / {entry["right_time"]}s'
                    f'</div>',
                    unsafe_allow_html=True,
                )
        else:
            st.caption("No duels yet. Hit DUEL! to get started.")

        # ---- Vote Scoreboard ----
        st.markdown('<div class="sidebar-section-title">VOTE SCOREBOARD</div>', unsafe_allow_html=True)
        v = st.session_state.votes
        st.markdown(
            f"Left wins: **{v['left']}** &nbsp;|&nbsp; Ties: **{v['tie']}** &nbsp;|&nbsp; Right wins: **{v['right']}**"
        )

        # ---- Footer ----
        st.markdown("---")
        st.markdown(
            '<p style="color:#64748b;font-size:0.75rem;text-align:center;">'
            "Built by Jaswanthi Boyapati</p>",
            unsafe_allow_html=True,
        )

# ---------------------------------------------------------------------------
# Main App
# ---------------------------------------------------------------------------

def main():
    st.set_page_config(
        page_title="PromptDuel",
        page_icon="\u2694\ufe0f",
        layout="wide",
        initial_sidebar_state="expanded",
    )

    init_state()

    st.markdown(CUSTOM_CSS, unsafe_allow_html=True)

    # Header
    st.markdown(
        '<div class="duel-header">'
        '<h1>\u2694\ufe0f PromptDuel</h1>'
        '<p>A/B test your prompts</p>'
        '</div>',
        unsafe_allow_html=True,
    )

    render_sidebar()

    # ---- Two-column prompt input ----
    col_left, col_right = st.columns(2)

    with col_left:
        st.markdown('<div class="side-card side-card-left">', unsafe_allow_html=True)
        st.markdown("<h4 style='color:#3B82F6;'>\u2694\ufe0f LEFT CHALLENGER</h4>", unsafe_allow_html=True)

        left_model_label = st.selectbox("Model", list(MODELS.keys()), key="left_model_sel")
        left_model = MODELS[left_model_label]
        left_temp = st.slider("Temperature", 0.0, 2.0, 0.7, 0.1, key="left_temp")
        left_tokens = st.slider("Max Tokens", 64, 4096, 1024, 64, key="left_tokens")

        default_left = st.session_state.pop("load_left", "")
        left_prompt = st.text_area("Prompt", value=default_left, height=180, key="left_prompt", placeholder="Enter your prompt here...")

        if st.button("Save to Favorites", key="fav_left"):
            if left_prompt.strip():
                st.session_state.favorites.append(left_prompt.strip())
                st.toast("Saved to favorites!", icon="\u2b50")

        st.markdown("</div>", unsafe_allow_html=True)

    with col_right:
        st.markdown('<div class="side-card side-card-right">', unsafe_allow_html=True)
        st.markdown("<h4 style='color:#8B5CF6;'>\u2694\ufe0f RIGHT CHALLENGER</h4>", unsafe_allow_html=True)

        right_model_label = st.selectbox("Model", list(MODELS.keys()), key="right_model_sel")
        right_model = MODELS[right_model_label]
        right_temp = st.slider("Temperature", 0.0, 2.0, 0.7, 0.1, key="right_temp")
        right_tokens = st.slider("Max Tokens", 64, 4096, 1024, 64, key="right_tokens")

        default_right = st.session_state.pop("load_right", "")
        right_prompt = st.text_area("Prompt", value=default_right, height=180, key="right_prompt", placeholder="Enter your prompt here...")

        if st.button("Save to Favorites", key="fav_right"):
            if right_prompt.strip():
                st.session_state.favorites.append(right_prompt.strip())
                st.toast("Saved to favorites!", icon="\u2b50")

        st.markdown("</div>", unsafe_allow_html=True)

    # ---- DUEL Button ----
    st.markdown('<div class="duel-btn-wrap">', unsafe_allow_html=True)
    duel_clicked = st.button("DUEL!", type="primary", use_container_width=False)
    st.markdown("</div>", unsafe_allow_html=True)

    if duel_clicked:
        if not left_prompt.strip() or not right_prompt.strip():
            st.warning("Both prompts are required to start a duel.")
        else:
            with st.spinner("Dueling in progress..."):
                left_result = call_llm(left_prompt, left_model, left_temp, left_tokens)
                right_result = call_llm(right_prompt, right_model, right_temp, right_tokens)

            st.session_state.last_results = {
                "left": left_result,
                "right": right_result,
                "left_label": left_model_label,
                "right_label": right_model_label,
            }

            # Save to history
            st.session_state.history.append({
                "timestamp": datetime.now().strftime("%H:%M:%S"),
                "left_model": left_model_label,
                "right_model": right_model_label,
                "left_time": left_result["time_s"],
                "right_time": right_result["time_s"],
                "left_cost": left_result["cost"],
                "right_cost": right_result["cost"],
            })

    # ---- Show Results ----
    if st.session_state.last_results:
        r = st.session_state.last_results
        render_results(r["left"], r["right"], r["left_label"], r["right_label"])

    # Footer
    st.markdown(
        '<div class="footer">PromptDuel -- Built by Jaswanthi Boyapati | AI Engineer</div>',
        unsafe_allow_html=True,
    )


if __name__ == "__main__":
    main()
