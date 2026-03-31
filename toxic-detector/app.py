"""
Toxic Comment Detector - Streamlit App
Built by Jaswanthi Boyapati

Analyze text for toxicity using rule-based heuristics or AI-powered deep analysis.
"""

import os
import json
from textwrap import dedent

import streamlit as st
import plotly.graph_objects as go
from dotenv import load_dotenv

from analyzer import RuleBasedAnalyzer, ToxicityResult

load_dotenv()

# ---------------------------------------------------------------------------
# Page config & custom CSS
# ---------------------------------------------------------------------------
st.set_page_config(
    page_title="Toxic Comment Detector",
    page_icon="\U0001f6e1\ufe0f",
    layout="wide",
)

CUSTOM_CSS = """
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&family=Space+Grotesk:wght@400;500;600;700&display=swap" rel="stylesheet">
<style>
    /* ---------- global ---------- */
    @keyframes pulse-toxic {
        0%, 100% { opacity: 1; box-shadow: 0 0 15px rgba(231,76,60,0.3); }
        50% { opacity: 0.92; box-shadow: 0 0 25px rgba(231,76,60,0.5); }
    }
    @keyframes pulse-severe {
        0%, 100% { opacity: 1; border-left-color: #e74c3c; box-shadow: 0 0 20px rgba(231,76,60,0.4); }
        50% { opacity: 0.9; border-left-color: #ff6b6b; box-shadow: 0 0 35px rgba(231,76,60,0.7); }
    }

    .main {
        background-color: #0a0a12;
        background-image: radial-gradient(ellipse at 90% 0%, rgba(233,69,96,0.06) 0%, transparent 60%);
    }
    .stApp {
        background-color: #0a0a12;
        background-image: radial-gradient(ellipse at 90% 0%, rgba(233,69,96,0.06) 0%, transparent 60%);
    }
    body, p, span, li, label, div { font-family: 'Inter', sans-serif; }
    h1, h2, h3, h4, h5, h6 { font-family: 'Space Grotesk', sans-serif; }

    /* ---------- scrollbar ---------- */
    ::-webkit-scrollbar { width: 6px; }
    ::-webkit-scrollbar-track { background: #0a0a12; }
    ::-webkit-scrollbar-thumb { background: #1e1e30; border-radius: 3px; }

    /* ---------- header banner ---------- */
    .header-banner {
        background: rgba(233,69,96,0.08);
        backdrop-filter: blur(15px);
        -webkit-backdrop-filter: blur(15px);
        padding: 2rem 2.2rem;
        border-radius: 16px;
        margin-bottom: 1.8rem;
        border: 1px solid rgba(233,69,96,0.12);
        border-left: 4px solid;
        border-image: linear-gradient(to bottom, #e94560, #f39c12) 1;
        border-image-slice: 1;
        position: relative;
        overflow: hidden;
        transition: box-shadow 0.3s ease;
    }
    .header-banner::before {
        content: '';
        position: absolute;
        top: 0; left: 0; right: 0; bottom: 0;
        background: linear-gradient(135deg, rgba(233,69,96,0.04) 0%, transparent 50%);
        pointer-events: none;
    }
    .header-banner:hover {
        box-shadow: 0 8px 32px rgba(233,69,96,0.12);
    }
    .header-banner h1 {
        color: #ffffff;
        margin: 0;
        font-size: 2.1rem;
        font-weight: 700;
        text-shadow: 0 0 30px rgba(233,69,96,0.35);
        font-family: 'Space Grotesk', sans-serif;
    }
    .header-banner p {
        color: #94a3b8;
        margin: 0.5rem 0 0 0;
        font-size: 0.95rem;
        font-weight: 400;
        letter-spacing: 0.2px;
    }

    /* ---------- verdict cards ---------- */
    .verdict-safe {
        background: rgba(46,204,113,0.08);
        backdrop-filter: blur(12px);
        -webkit-backdrop-filter: blur(12px);
        border: 1px solid rgba(46,204,113,0.15);
        border-left: 4px solid #2ecc71;
        padding: 1.2rem 1.5rem;
        border-radius: 14px;
        box-shadow: 0 0 20px rgba(46,204,113,0.1);
        transition: all 0.3s ease;
    }
    .verdict-safe:hover { box-shadow: 0 0 30px rgba(46,204,113,0.18); }

    .verdict-mild {
        background: rgba(243,156,18,0.08);
        backdrop-filter: blur(12px);
        -webkit-backdrop-filter: blur(12px);
        border: 1px solid rgba(243,156,18,0.15);
        border-left: 4px solid #f39c12;
        padding: 1.2rem 1.5rem;
        border-radius: 14px;
        box-shadow: 0 0 20px rgba(243,156,18,0.1);
        transition: all 0.3s ease;
    }
    .verdict-mild:hover { box-shadow: 0 0 30px rgba(243,156,18,0.18); }

    .verdict-toxic {
        background: rgba(231,76,60,0.08);
        backdrop-filter: blur(12px);
        -webkit-backdrop-filter: blur(12px);
        border: 1px solid rgba(231,76,60,0.15);
        border-left: 4px solid #e74c3c;
        padding: 1.2rem 1.5rem;
        border-radius: 14px;
        animation: pulse-toxic 2s ease-in-out infinite;
        transition: all 0.3s ease;
    }

    .verdict-severe {
        background: rgba(231,76,60,0.12);
        backdrop-filter: blur(12px);
        -webkit-backdrop-filter: blur(12px);
        border: 1px solid rgba(231,76,60,0.25);
        border-left: 4px solid #e74c3c;
        padding: 1.2rem 1.5rem;
        border-radius: 14px;
        animation: pulse-severe 1.5s ease-in-out infinite;
    }

    /* ---------- metric cards ---------- */
    .metric-card {
        background: rgba(255,255,255,0.03);
        border: 1px solid rgba(255,255,255,0.06);
        border-radius: 14px;
        padding: 1.2rem 1rem;
        text-align: center;
        backdrop-filter: blur(10px);
        -webkit-backdrop-filter: blur(10px);
        transition: all 0.3s ease;
    }
    .metric-card:hover {
        background: rgba(255,255,255,0.05);
        border-color: rgba(233,69,96,0.2);
        box-shadow: 0 4px 20px rgba(233,69,96,0.08);
        transform: translateY(-2px);
    }
    .metric-card h3 {
        color: #ffffff;
        margin: 0;
        font-size: 1.8rem;
        font-weight: 700;
        font-family: 'Space Grotesk', sans-serif;
    }
    .metric-card p {
        color: #64748b;
        margin: 0.3rem 0 0 0;
        font-size: 0.8rem;
        font-weight: 500;
        text-transform: uppercase;
        letter-spacing: 0.8px;
    }

    /* ---------- category row ---------- */
    .category-label {
        font-weight: 600;
        color: #94a3b8;
        font-size: 0.82rem;
        text-transform: uppercase;
        letter-spacing: 1px;
        font-family: 'Inter', sans-serif;
    }

    /* ---------- progress bars ---------- */
    .progress-track {
        background: rgba(255,255,255,0.04);
        border-radius: 11px;
        height: 22px;
        width: 100%;
        margin-bottom: 0.7rem;
        overflow: hidden;
        border: 1px solid rgba(255,255,255,0.04);
    }
    .progress-fill {
        height: 100%;
        border-radius: 11px;
        display: flex;
        align-items: center;
        padding-left: 10px;
        font-size: 0.72rem;
        color: #fff;
        font-weight: 600;
        min-width: 42px;
        transition: width 0.6s cubic-bezier(0.22, 1, 0.36, 1);
        font-family: 'Space Grotesk', sans-serif;
    }

    /* ---------- info / edu boxes ---------- */
    .edu-box {
        background: rgba(255,255,255,0.02);
        border: 1px solid rgba(255,255,255,0.06);
        border-radius: 14px;
        padding: 1.5rem 1.6rem;
        margin-top: 1rem;
        backdrop-filter: blur(8px);
        -webkit-backdrop-filter: blur(8px);
        transition: all 0.3s ease;
    }
    .edu-box:hover {
        background: rgba(255,255,255,0.035);
        border-color: rgba(100,255,218,0.12);
    }
    .edu-box h4 {
        color: #64ffda;
        margin-top: 0;
        font-family: 'Space Grotesk', sans-serif;
        font-weight: 600;
        font-size: 1.1rem;
        letter-spacing: 0.3px;
    }
    .edu-box p, .edu-box li {
        color: #94a3b8;
        line-height: 1.7;
        font-size: 0.92rem;
    }
    .edu-box a { color: #64ffda; text-decoration: none; border-bottom: 1px solid rgba(100,255,218,0.3); transition: all 0.3s ease; }
    .edu-box a:hover { border-bottom-color: #64ffda; }
    .edu-box strong { color: #cbd5e1; }
    .edu-box ul { padding-left: 1.2rem; }
    .edu-box li { margin-bottom: 0.4rem; }

    /* ---------- sidebar ---------- */
    [data-testid="stSidebar"] {
        background-color: #0d0d18 !important;
    }
    [data-testid="stSidebar"] .metric-card {
        border-color: rgba(233,69,96,0.1);
    }
    [data-testid="stSidebar"] h2, [data-testid="stSidebar"] h3 {
        font-family: 'Space Grotesk', sans-serif;
    }

    /* ---------- buttons ---------- */
    .stButton > button[kind="primary"],
    .stButton > button[data-testid="stBaseButton-primary"] {
        background: linear-gradient(135deg, #e94560 0%, #c0392b 100%) !important;
        border: none !important;
        border-radius: 12px !important;
        color: #ffffff !important;
        font-weight: 700 !important;
        font-family: 'Inter', sans-serif !important;
        letter-spacing: 0.5px !important;
        padding: 0.6rem 1.5rem !important;
        transition: all 0.3s ease !important;
        box-shadow: 0 4px 15px rgba(233,69,96,0.25) !important;
    }
    .stButton > button[kind="primary"]:hover,
    .stButton > button[data-testid="stBaseButton-primary"]:hover {
        box-shadow: 0 6px 25px rgba(233,69,96,0.4) !important;
        transform: translateY(-1px) !important;
    }
    .stButton > button {
        border-radius: 10px !important;
        transition: all 0.3s ease !important;
        font-family: 'Inter', sans-serif !important;
    }

    /* ---------- tabs ---------- */
    .stTabs [data-baseweb="tab-list"] {
        gap: 0.5rem;
        border-bottom: 1px solid rgba(255,255,255,0.06);
    }
    .stTabs [data-baseweb="tab"] {
        font-family: 'Inter', sans-serif;
        text-transform: uppercase;
        font-size: 0.78rem;
        letter-spacing: 1.2px;
        font-weight: 600;
        color: #64748b;
        padding: 0.8rem 1.2rem;
        transition: all 0.3s ease;
    }
    .stTabs [aria-selected="true"] {
        color: #ffffff !important;
        border-bottom: 2px solid transparent !important;
        border-image: linear-gradient(90deg, #e94560, #f39c12) 1 !important;
    }

    /* ---------- text area ---------- */
    .stTextArea textarea {
        background: rgba(255,255,255,0.03) !important;
        border: 1px solid rgba(255,255,255,0.08) !important;
        border-radius: 12px !important;
        color: #e2e8f0 !important;
        font-family: 'Inter', sans-serif !important;
        transition: border-color 0.3s ease !important;
    }
    .stTextArea textarea:focus {
        border-color: rgba(233,69,96,0.4) !important;
        box-shadow: 0 0 20px rgba(233,69,96,0.08) !important;
    }

    /* ---------- dataframe / table ---------- */
    .stDataFrame {
        border-radius: 12px;
        overflow: hidden;
    }

    /* ---------- plotly chart bg ---------- */
    .js-plotly-plot .plotly .main-svg { border-radius: 12px; }

    /* ---------- general transitions ---------- */
    * { transition-property: background-color, border-color, box-shadow, opacity, transform;
        transition-duration: 0.3s;
        transition-timing-function: ease; }
    /* Exclude Streamlit internal animations */
    .stSpinner *, .stProgress * { transition: none; }
</style>
"""
st.markdown(CUSTOM_CSS, unsafe_allow_html=True)

# ---------------------------------------------------------------------------
# Session state defaults
# ---------------------------------------------------------------------------
if "history" not in st.session_state:
    st.session_state.history = []  # list of (text, ToxicityResult)

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------
CATEGORIES = ["Toxic", "Severe Toxic", "Obscene", "Threat", "Insult", "Identity Hate"]

EXAMPLE_COMMENTS = {
    "Safe - friendly feedback": "Great work on this project! I really appreciate your effort and attention to detail.",
    "Safe - constructive criticism": "I think the design could be improved. Maybe try a different color palette?",
    "Mild - frustrated tone": "This is so annoying! Why can't anyone do this right? Ridiculous!",
    "Toxic - insult": "You are such a stupid idiot. What a pathetic loser, completely worthless.",
    "Toxic - threat": "I'll get you for this. You're gonna regret it. Better watch out!",
    "Toxic - identity hate": "People like you don't belong here. Your kind are all the same, inferior.",
}

# ---------------------------------------------------------------------------
# Helper functions
# ---------------------------------------------------------------------------

def color_for_score(score: float) -> str:
    if score < 30:
        return "#2ecc71"
    elif score < 60:
        return "#f39c12"
    return "#e74c3c"


def verdict_css_class(verdict: str) -> str:
    mapping = {"Safe": "safe", "Mild": "mild", "Toxic": "toxic", "Severely Toxic": "severe"}
    return f"verdict-{mapping.get(verdict, 'safe')}"


def render_progress_bar(label: str, score: float):
    color = color_for_score(score)
    st.markdown(f'<span class="category-label">{label}</span>', unsafe_allow_html=True)
    st.markdown(
        f"""
        <div class="progress-track">
            <div class="progress-fill" style="background:linear-gradient(90deg, {color}cc, {color});width:{score:.1f}%;box-shadow:0 0 12px {color}40;">
                {score:.1f}%
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def build_bar_chart(result: ToxicityResult) -> go.Figure:
    scores = result.to_dict()
    cats = list(scores.keys())
    vals = list(scores.values())
    colors = [color_for_score(v) for v in vals]

    fig = go.Figure(go.Bar(
        x=vals, y=cats, orientation="h",
        marker_color=colors,
        text=[f"{v:.1f}%" for v in vals],
        textposition="outside",
    ))
    fig.update_layout(
        xaxis=dict(range=[0, 105], title="Confidence %", color="#94a3b8", gridcolor="rgba(255,255,255,0.04)"),
        yaxis=dict(color="#cbd5e1", autorange="reversed"),
        plot_bgcolor="rgba(10,10,18,0)",
        paper_bgcolor="rgba(10,10,18,0)",
        font=dict(color="#cbd5e1", family="Space Grotesk, Inter, sans-serif"),
        height=320,
        margin=dict(l=10, r=30, t=20, b=40),
    )
    return fig


def openai_analysis(text: str) -> ToxicityResult | None:
    """Use OpenAI for nuanced toxicity analysis. Returns None on failure."""
    api_key = os.getenv("OPENAI_API_KEY", "")
    if not api_key or api_key.startswith("sk-your"):
        return None
    try:
        from openai import OpenAI
        client = OpenAI(api_key=api_key)
        prompt = dedent(f"""\
            Analyze the following comment for toxicity. Return ONLY valid JSON with these keys
            (each a float 0-100 representing confidence percentage):
            toxic, severe_toxic, obscene, threat, insult, identity_hate

            Comment: \"\"\"{text}\"\"\"
        """)
        resp = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[
                {"role": "system", "content": "You are a toxicity analysis assistant. Return ONLY valid JSON."},
                {"role": "user", "content": prompt},
            ],
            temperature=0.0,
            max_tokens=200,
        )
        data = json.loads(resp.choices[0].message.content)
        return ToxicityResult(
            toxic=max(0, min(100, float(data.get("toxic", 0)))),
            severe_toxic=max(0, min(100, float(data.get("severe_toxic", 0)))),
            obscene=max(0, min(100, float(data.get("obscene", 0)))),
            threat=max(0, min(100, float(data.get("threat", 0)))),
            insult=max(0, min(100, float(data.get("insult", 0)))),
            identity_hate=max(0, min(100, float(data.get("identity_hate", 0)))),
        )
    except Exception as exc:
        st.warning(f"OpenAI analysis failed: {exc}")
        return None


# ---------------------------------------------------------------------------
# Sidebar
# ---------------------------------------------------------------------------
with st.sidebar:
    st.markdown("## \U0001f4ca Session Stats")

    total = len(st.session_state.history)
    toxic_count = sum(1 for _, r in st.session_state.history if r.verdict in ("Toxic", "Severely Toxic"))
    pct_toxic = (toxic_count / total * 100) if total else 0

    st.markdown(
        f"""
        <div class="metric-card"><h3>{total}</h3><p>Comments Analyzed</p></div>
        """, unsafe_allow_html=True,
    )
    st.markdown("")
    st.markdown(
        f"""
        <div class="metric-card"><h3>{pct_toxic:.0f}%</h3><p>Flagged Toxic</p></div>
        """, unsafe_allow_html=True,
    )

    if total > 0:
        # Most common top category
        from collections import Counter
        top_cats = []
        for _, r in st.session_state.history:
            scores = r.to_dict()
            top_cats.append(max(scores, key=scores.get))
        most_common = Counter(top_cats).most_common(1)[0][0]
        st.markdown("")
        st.markdown(
            f"""
            <div class="metric-card"><h3>{most_common}</h3><p>Most Common Category</p></div>
            """, unsafe_allow_html=True,
        )

    st.markdown("---")
    st.markdown("### \u2699\ufe0f Settings")
    analysis_mode = st.radio(
        "Analysis Mode",
        ["Rule-Based (no API needed)", "AI-Powered (OpenAI)"],
        index=0,
    )
    if analysis_mode == "AI-Powered (OpenAI)":
        api_key_input = st.text_input("OpenAI API Key", type="password", help="Stored in session only.")
        if api_key_input:
            os.environ["OPENAI_API_KEY"] = api_key_input

    st.markdown("---")
    if st.button("Clear History"):
        st.session_state.history = []
        st.rerun()

    st.markdown(
        "<p style='color:#555;font-size:0.75rem;text-align:center;margin-top:2rem;'>"
        "Built by Jaswanthi Boyapati</p>",
        unsafe_allow_html=True,
    )

# ---------------------------------------------------------------------------
# Header
# ---------------------------------------------------------------------------
st.markdown(
    """
    <div class="header-banner">
        <h1>\U0001f6e1\ufe0f Toxic Comment Detector</h1>
        <p>Analyze text for toxicity across 6 categories using rule-based heuristics or AI-powered deep analysis</p>
    </div>
    """,
    unsafe_allow_html=True,
)

# ---------------------------------------------------------------------------
# Analysis engine wrapper
# ---------------------------------------------------------------------------
analyzer = RuleBasedAnalyzer()


def run_analysis(text: str) -> ToxicityResult:
    if analysis_mode == "AI-Powered (OpenAI)":
        result = openai_analysis(text)
        if result:
            return result
        st.info("Falling back to rule-based analysis (OpenAI unavailable).")
    return analyzer.analyze(text)

# ---------------------------------------------------------------------------
# Tabs
# ---------------------------------------------------------------------------
tab_single, tab_batch, tab_learn = st.tabs([
    "\U0001f50d Single Analysis",
    "\U0001f4cb Batch Analysis",
    "\U0001f4d6 How It Works",
])

# ---- Single Analysis ---- #
with tab_single:
    col_input, col_examples = st.columns([3, 1])
    with col_examples:
        st.markdown("**Example Comments**")
        selected_example = None
        for label, text in EXAMPLE_COMMENTS.items():
            if st.button(label, key=f"ex_{label}", use_container_width=True):
                selected_example = text

    with col_input:
        default_text = selected_example if selected_example else ""
        user_text = st.text_area(
            "Enter a comment to analyze:",
            value=default_text,
            height=120,
            placeholder="Type or paste a comment here...",
        )

    if st.button("\U0001f50d Analyze Comment", type="primary", use_container_width=True):
        if user_text.strip():
            with st.spinner("Analyzing..."):
                result = run_analysis(user_text)
            st.session_state.history.append((user_text, result))

            # Verdict banner
            v = result.verdict
            css_cls = verdict_css_class(v)
            st.markdown(
                f'<div class="{css_cls}"><h3 style="margin:0;color:white;">'
                f'Verdict: {result.verdict_label}</h3></div>',
                unsafe_allow_html=True,
            )

            col_bars, col_chart = st.columns(2)
            with col_bars:
                st.markdown("#### Category Scores")
                for cat, score in result.to_dict().items():
                    render_progress_bar(cat, score)

            with col_chart:
                st.markdown("#### Score Distribution")
                st.plotly_chart(build_bar_chart(result), use_container_width=True)
        else:
            st.warning("Please enter a comment to analyze.")

# ---- Batch Analysis ---- #
with tab_batch:
    st.markdown("Paste multiple comments, **one per line**, then click Analyze.")
    batch_text = st.text_area("Comments (one per line):", height=200, key="batch_input")

    if st.button("\U0001f4cb Analyze Batch", type="primary", use_container_width=True):
        lines = [l.strip() for l in batch_text.splitlines() if l.strip()]
        if not lines:
            st.warning("Please enter at least one comment.")
        else:
            with st.spinner(f"Analyzing {len(lines)} comments..."):
                results = [run_analysis(t) for t in lines]
            for t, r in zip(lines, results):
                st.session_state.history.append((t, r))

            # Summary table
            import pandas as pd
            rows = []
            for i, (t, r) in enumerate(zip(lines, results), 1):
                row = {"#": i, "Comment": t[:80] + ("..." if len(t) > 80 else "")}
                row.update(r.to_dict())
                row["Verdict"] = r.verdict_label
                rows.append(row)
            df = pd.DataFrame(rows)

            def _highlight(val):
                if isinstance(val, (int, float)):
                    color = color_for_score(val)
                    return f"color: {color}; font-weight: 600"
                return ""

            st.dataframe(
                df.style.applymap(_highlight, subset=CATEGORIES),
                use_container_width=True,
                hide_index=True,
            )

            # Aggregate chart
            avg_scores = {cat: sum(getattr(r, cat.lower().replace(" ", "_")) for r in results) / len(results) for cat in CATEGORIES}
            avg_result = ToxicityResult(**{cat.lower().replace(" ", "_"): v for cat, v in avg_scores.items()})
            st.markdown("#### Average Scores Across Batch")
            st.plotly_chart(build_bar_chart(avg_result), use_container_width=True)

# ---- Educational Section ---- #
with tab_learn:
    st.markdown(
        """
        <div class="edu-box">
        <h4>What is Toxicity Detection?</h4>
        <p>Toxicity detection is a Natural Language Processing (NLP) task that identifies harmful,
        offensive, or inappropriate content in text. It is widely used in content moderation
        on social media, forums, and online communities.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown(
        """
        <div class="edu-box">
        <h4>The 6 Toxicity Categories</h4>
        <ul>
            <li><strong>Toxic</strong> &mdash; Generally rude, disrespectful, or unreasonable language that may make someone want to leave a conversation.</li>
            <li><strong>Severe Toxic</strong> &mdash; Extremely hateful or aggressive content that goes beyond typical rudeness.</li>
            <li><strong>Obscene</strong> &mdash; Content containing profanity, vulgar language, or explicit material.</li>
            <li><strong>Threat</strong> &mdash; Language expressing intent to inflict harm, violence, or damage.</li>
            <li><strong>Insult</strong> &mdash; Content that demeans, belittles, or attacks someone personally.</li>
            <li><strong>Identity Hate</strong> &mdash; Hateful content targeting someone based on their identity (race, religion, gender, etc.).</li>
        </ul>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown(
        """
        <div class="edu-box">
        <h4>How Does This App Work?</h4>
        <p><strong>Rule-Based Mode:</strong> Uses keyword matching, regular expressions,
        and sentiment heuristics (caps/exclamation detection, positive-word dampening)
        to estimate toxicity scores. Fast, transparent, and requires no API.</p>
        <p><strong>AI-Powered Mode:</strong> Sends text to OpenAI's GPT model for nuanced,
        context-aware analysis. Better at understanding sarcasm, implicit toxicity, and
        subtle threats, but requires an API key.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown(
        """
        <div class="edu-box">
        <h4>Real-World Applications</h4>
        <ul>
            <li>Social media content moderation (Twitter/X, Reddit, YouTube)</li>
            <li>Online gaming chat filtering</li>
            <li>Customer support quality assurance</li>
            <li>Forum and community management</li>
            <li>Email and messaging safety filters</li>
        </ul>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown(
        """
        <div class="edu-box">
        <h4>Limitations & Responsible AI</h4>
        <p>No toxicity detector is perfect. Common challenges include:</p>
        <ul>
            <li><strong>Context sensitivity</strong> &mdash; Sarcasm and jokes can be misclassified.</li>
            <li><strong>Cultural bias</strong> &mdash; What is considered toxic varies across cultures.</li>
            <li><strong>Adversarial evasion</strong> &mdash; Users may deliberately misspell words to evade detection.</li>
            <li><strong>False positives</strong> &mdash; Legitimate discussions about sensitive topics may be flagged.</li>
        </ul>
        <p>Always combine automated detection with human review for high-stakes decisions.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown(
        """
        <div class="edu-box">
        <h4>Further Reading</h4>
        <ul>
            <li><a href="https://www.kaggle.com/c/jigsaw-toxic-comment-classification-challenge" style="color:#64ffda;">Jigsaw Toxic Comment Classification Challenge (Kaggle)</a></li>
            <li><a href="https://perspectiveapi.com/" style="color:#64ffda;">Google Perspective API</a></li>
            <li><a href="https://arxiv.org/abs/2009.11462" style="color:#64ffda;">Challenges in Automated Toxicity Detection (arXiv)</a></li>
        </ul>
        </div>
        """,
        unsafe_allow_html=True,
    )
