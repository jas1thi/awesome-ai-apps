"""
Startup Validator AI
Built by Jaswanthi Boyapati | AI Engineer

Analyze any startup idea with AI-powered insights:
viability scoring, market sizing, competition analysis,
go-to-market strategy, and VC funding verdict.
"""

import json
import streamlit as st
import plotly.graph_objects as go
from openai import OpenAI
from dotenv import load_dotenv
import os

load_dotenv()

# ---------------------------------------------------------------------------
# Page config
# ---------------------------------------------------------------------------
st.set_page_config(
    page_title="Startup Validator AI",
    page_icon="🚀",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ---------------------------------------------------------------------------
# Custom CSS
# ---------------------------------------------------------------------------
st.markdown(
    """
    <link href="https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@400;500;600;700&family=Inter:wght@300;400;500;600;700&display=swap" rel="stylesheet">
    <style>
    /* ---------- Global ---------- */
    @keyframes gradientShift {
        0% { background-position: 0% 50%; }
        50% { background-position: 100% 50%; }
        100% { background-position: 0% 50%; }
    }
    .stApp {
        background: #0a0815;
        background-image: radial-gradient(ellipse at 20% 50%, rgba(139,92,246,0.12) 0%, transparent 50%),
                          radial-gradient(ellipse at 80% 20%, rgba(59,130,246,0.08) 0%, transparent 50%),
                          radial-gradient(ellipse at 50% 80%, rgba(236,72,153,0.06) 0%, transparent 50%);
        color: #e2e8f0;
        font-family: 'Inter', sans-serif;
    }

    h1, h2, h3, h4, h5, h6 {
        font-family: 'Space Grotesk', sans-serif !important;
    }

    /* ---------- Header ---------- */
    .hero-banner {
        text-align: center;
        padding: 1.5rem 0 0.5rem 0;
    }
    .hero-title {
        font-family: 'Space Grotesk', sans-serif;
        font-size: 2.8rem;
        font-weight: 700;
        background: linear-gradient(135deg, #8B5CF6, #EC4899, #F97316, #8B5CF6);
        background-size: 300% 300%;
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        animation: gradientShift 4s ease infinite;
        margin-bottom: 0;
        line-height: 1.2;
    }
    .hero-sub {
        text-align: center;
        color: #94a3b8;
        font-family: 'Inter', sans-serif;
        font-size: 1.1rem;
        font-weight: 400;
        margin-top: 0.3rem;
        margin-bottom: 2rem;
    }

    /* ---------- Cards ---------- */
    .card {
        background: rgba(255, 255, 255, 0.04);
        border: 1px solid rgba(255, 255, 255, 0.08);
        border-radius: 16px;
        padding: 1.5rem;
        margin-bottom: 1rem;
        backdrop-filter: blur(12px);
        -webkit-backdrop-filter: blur(12px);
        transition: all 0.3s ease;
    }
    .card:hover {
        background: rgba(255, 255, 255, 0.06);
        border-color: rgba(139,92,246,0.3);
    }
    .card h3 {
        margin-top: 0;
        font-family: 'Space Grotesk', sans-serif;
        color: #c4b5fd;
    }
    .card-strengths {
        border-left: 3px solid #10B981;
    }
    .card-strengths h3 { color: #10B981; }
    .card-risks {
        border-left: 3px solid #EF4444;
    }
    .card-risks h3 { color: #EF4444; }
    .card-market {
        border-left: 3px solid #3B82F6;
    }
    .card-market h3 { color: #3B82F6; }
    .card-strategy {
        border-left: 3px solid #8B5CF6;
    }
    .card-strategy h3 { color: #8B5CF6; }

    /* ---------- Score ring ---------- */
    .score-ring {
        width: 140px;
        height: 140px;
        border-radius: 50%;
        display: flex;
        align-items: center;
        justify-content: center;
        margin: 0.5rem auto;
        position: relative;
    }
    .score-ring-green {
        background: conic-gradient(#10B981 0%, transparent 0%);
        box-shadow: 0 0 30px rgba(16,185,129,0.25);
        border: 3px solid #10B981;
    }
    .score-ring-amber {
        background: conic-gradient(#F59E0B 0%, transparent 0%);
        box-shadow: 0 0 30px rgba(245,158,11,0.25);
        border: 3px solid #F59E0B;
    }
    .score-ring-red {
        background: conic-gradient(#EF4444 0%, transparent 0%);
        box-shadow: 0 0 30px rgba(239,68,68,0.25);
        border: 3px solid #EF4444;
    }
    .score-ring-inner {
        width: 120px;
        height: 120px;
        border-radius: 50%;
        background: #0a0815;
        display: flex;
        align-items: center;
        justify-content: center;
    }
    .big-metric {
        font-family: 'Space Grotesk', sans-serif;
        font-size: 3rem;
        font-weight: 700;
        text-align: center;
        line-height: 1;
    }
    .metric-label {
        text-align: center;
        font-size: 0.95rem;
        color: #94a3b8;
        font-family: 'Inter', sans-serif;
        margin-top: 0.5rem;
    }

    /* ---------- Verdict badge ---------- */
    .verdict-yes {
        background: linear-gradient(135deg, #059669, #10B981);
        color: #fff;
        padding: 1rem 2.2rem;
        border-radius: 50px;
        font-weight: 700;
        font-size: 1.4rem;
        font-family: 'Space Grotesk', sans-serif;
        display: inline-block;
        box-shadow: 0 0 25px rgba(16,185,129,0.4), 0 0 50px rgba(16,185,129,0.15);
        transition: all 0.3s ease;
    }
    .verdict-maybe {
        background: linear-gradient(135deg, #D97706, #F59E0B);
        color: #fff;
        padding: 1rem 2.2rem;
        border-radius: 50px;
        font-weight: 700;
        font-size: 1.4rem;
        font-family: 'Space Grotesk', sans-serif;
        display: inline-block;
        box-shadow: 0 0 25px rgba(245,158,11,0.4), 0 0 50px rgba(245,158,11,0.15);
        transition: all 0.3s ease;
    }
    .verdict-no {
        background: linear-gradient(135deg, #DC2626, #EF4444);
        color: #fff;
        padding: 1rem 2.2rem;
        border-radius: 50px;
        font-weight: 700;
        font-size: 1.4rem;
        font-family: 'Space Grotesk', sans-serif;
        display: inline-block;
        box-shadow: 0 0 25px rgba(239,68,68,0.4), 0 0 50px rgba(239,68,68,0.15);
        transition: all 0.3s ease;
    }

    /* ---------- Bullet sections ---------- */
    .bullet-section ul {
        padding-left: 1.2rem;
    }
    .bullet-section li {
        margin-bottom: 0.5rem;
        color: #cbd5e1;
        line-height: 1.5;
    }

    /* ---------- Pivot cards ---------- */
    .pivot-card {
        background: rgba(255, 255, 255, 0.04);
        border: 1px solid rgba(245,158,11,0.2);
        border-radius: 16px;
        padding: 1.5rem;
        margin-bottom: 1rem;
        backdrop-filter: blur(12px);
        -webkit-backdrop-filter: blur(12px);
        transition: all 0.3s ease;
    }
    .pivot-card:hover {
        border-color: rgba(245,158,11,0.5);
        background: rgba(245,158,11,0.05);
    }
    .pivot-number {
        font-family: 'Space Grotesk', sans-serif;
        font-size: 1.8rem;
        font-weight: 700;
        color: #F59E0B;
        margin-bottom: 0.3rem;
    }
    .pivot-card h3 {
        margin-top: 0;
        font-family: 'Space Grotesk', sans-serif;
        color: #fbbf24;
        font-size: 1.1rem;
    }
    .pivot-card p {
        color: #94a3b8;
    }

    /* ---------- Sidebar ---------- */
    [data-testid="stSidebar"] {
        background: #0d0a1a !important;
        border-right: 1px solid rgba(139,92,246,0.15);
    }

    /* ---------- Tabs ---------- */
    .stTabs [data-baseweb="tab-list"] {
        gap: 4px;
        border-bottom: 1px solid rgba(255,255,255,0.06);
    }
    .stTabs [data-baseweb="tab"] {
        background: transparent;
        border-radius: 0;
        color: #94a3b8;
        padding: 0.6rem 1.2rem;
        text-transform: uppercase;
        font-size: 0.8rem;
        font-weight: 600;
        font-family: 'Space Grotesk', sans-serif;
        letter-spacing: 0.05em;
        border-bottom: 2px solid transparent;
        transition: all 0.3s ease;
    }
    .stTabs [aria-selected="true"] {
        background: transparent !important;
        color: #c4b5fd !important;
        font-weight: 700;
        border-bottom: 2px solid transparent !important;
        border-image: linear-gradient(90deg, #8B5CF6, #EC4899) 1 !important;
    }

    /* ---------- Buttons ---------- */
    .stButton > button {
        background: linear-gradient(135deg, #8B5CF6, #EC4899) !important;
        color: #fff !important;
        font-weight: 600;
        font-size: 1.05rem;
        font-family: 'Space Grotesk', sans-serif;
        border: none;
        border-radius: 12px;
        padding: 0.7rem 2rem;
        width: 100%;
        transition: all 0.3s ease;
        box-shadow: 0 4px 15px rgba(139,92,246,0.3);
    }
    .stButton > button:hover {
        transform: scale(1.02);
        box-shadow: 0 6px 25px rgba(139,92,246,0.45);
    }

    /* ---------- Input fields ---------- */
    .stTextInput > div > div > input,
    .stTextArea > div > div > textarea,
    .stSelectbox > div > div {
        background: rgba(255,255,255,0.04) !important;
        border: 1px solid rgba(255,255,255,0.1) !important;
        border-radius: 10px !important;
        color: #e2e8f0 !important;
        font-family: 'Inter', sans-serif !important;
        transition: all 0.3s ease;
    }
    .stTextInput > div > div > input:focus,
    .stTextArea > div > div > textarea:focus {
        border-color: #8B5CF6 !important;
        box-shadow: 0 0 0 2px rgba(139,92,246,0.25) !important;
    }

    /* ---------- Form container ---------- */
    [data-testid="stForm"] {
        background: rgba(255,255,255,0.03);
        border: 1px solid rgba(255,255,255,0.06);
        border-radius: 16px;
        padding: 1.5rem;
        backdrop-filter: blur(12px);
        -webkit-backdrop-filter: blur(12px);
    }

    /* ---------- Misc ---------- */
    .separator {
        border-top: 1px solid rgba(139,92,246,0.15);
        margin: 2rem 0;
    }

    /* ---------- Progress bars ---------- */
    .stProgress > div > div > div > div {
        background: linear-gradient(90deg, #8B5CF6, #EC4899) !important;
    }

    /* ---------- Download button ---------- */
    .stDownloadButton > button {
        background: rgba(139,92,246,0.15) !important;
        border: 1px solid rgba(139,92,246,0.3) !important;
        color: #c4b5fd !important;
        border-radius: 12px;
        font-family: 'Space Grotesk', sans-serif;
        transition: all 0.3s ease;
    }
    .stDownloadButton > button:hover {
        background: rgba(139,92,246,0.25) !important;
        border-color: #8B5CF6 !important;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------
REVENUE_MODELS = ["SaaS", "Marketplace", "Freemium", "Ads", "API", "Hardware"]
INDUSTRIES = [
    "AI / Machine Learning",
    "EdTech",
    "FinTech",
    "HealthTech",
    "E-Commerce",
    "Developer Tools",
    "Climate / CleanTech",
    "Enterprise Software",
    "Consumer Social",
    "Logistics / Supply Chain",
    "Real Estate / PropTech",
    "FoodTech",
    "Cybersecurity",
    "Gaming",
    "Other",
]

EXAMPLE_IDEAS = {
    "AI tutor for coding": {
        "name": "CodeMentor AI",
        "oneliner": "An AI-powered personal coding tutor that adapts to your learning style",
        "description": (
            "An AI tutor that watches you code in real-time, identifies gaps in your "
            "understanding, and creates personalized lessons. It integrates into VS Code "
            "and offers pair-programming sessions where the AI guides you through "
            "progressively harder challenges. Targets bootcamp grads and self-taught devs "
            "who want to level up fast."
        ),
        "audience": "Bootcamp graduates, self-taught developers, CS students",
        "revenue": "Freemium",
        "industry": "EdTech",
    },
    "Vertical SaaS for dentists": {
        "name": "DentFlow",
        "oneliner": "All-in-one practice management platform built exclusively for dental clinics",
        "description": (
            "DentFlow replaces 5+ tools dentists juggle today: scheduling, patient records, "
            "billing, insurance claims, and marketing. Built with dental-specific workflows "
            "like treatment plan tracking, X-ray annotation with AI, and automated insurance "
            "pre-authorizations. Targets independent dental practices and small DSOs."
        ),
        "audience": "Independent dental practices, small dental service organizations",
        "revenue": "SaaS",
        "industry": "HealthTech",
    },
    "Marketplace for freelance AI engineers": {
        "name": "AILancer",
        "oneliner": "The go-to marketplace connecting companies with vetted freelance AI/ML engineers",
        "description": (
            "AILancer is a curated marketplace where companies can hire pre-vetted AI/ML "
            "engineers for project-based work. Engineers go through a rigorous skills "
            "assessment. The platform handles scoping, milestones, code review, and "
            "payments. Targets startups and mid-market companies that need AI talent but "
            "can't afford full-time hires."
        ),
        "audience": "Startups, mid-market companies needing AI talent",
        "revenue": "Marketplace",
        "industry": "AI / Machine Learning",
    },
}

# ---------------------------------------------------------------------------
# System prompt for OpenAI
# ---------------------------------------------------------------------------
SYSTEM_PROMPT = """You are Startup Validator AI, an expert startup analyst with deep knowledge
of venture capital, market sizing, competitive analysis, and go-to-market strategy.

Given a startup idea, return a JSON object (and ONLY valid JSON, no markdown fences) with
exactly this structure:

{
  "viability_score": <int 0-100>,
  "scores": {
    "innovation": <int 0-100>,
    "market_size": <int 0-100>,
    "feasibility": <int 0-100>,
    "revenue_potential": <int 0-100>,
    "defensibility": <int 0-100>
  },
  "market": {
    "tam": "<Total Addressable Market estimate with dollar figure>",
    "sam": "<Serviceable Addressable Market estimate>",
    "som": "<Serviceable Obtainable Market estimate>"
  },
  "competition": {
    "competitors": ["<competitor 1>", "<competitor 2>", "<competitor 3>"],
    "differentiation": "<How this idea differentiates from competitors>"
  },
  "strengths": ["<strength 1>", "<strength 2>", "<strength 3>", "<strength 4>"],
  "risks": ["<risk 1>", "<risk 2>", "<risk 3>", "<risk 4>"],
  "go_to_market": ["<strategy 1>", "<strategy 2>", "<strategy 3>"],
  "monetization": ["<recommendation 1>", "<recommendation 2>", "<recommendation 3>"],
  "vc_verdict": {
    "would_fund": "<Yes / Maybe / No>",
    "reasoning": "<2-3 sentence reasoning>"
  },
  "pivot_suggestions": [
    {"angle": "<pivot name>", "description": "<1-2 sentence description>"},
    {"angle": "<pivot name>", "description": "<1-2 sentence description>"},
    {"angle": "<pivot name>", "description": "<1-2 sentence description>"}
  ]
}

Be specific, data-informed, and brutally honest. Use real competitor names when possible.
Provide realistic TAM/SAM/SOM numbers grounded in public market data."""

# ---------------------------------------------------------------------------
# Helper: call OpenAI
# ---------------------------------------------------------------------------
def analyze_startup(name, oneliner, description, audience, revenue_model, industry):
    api_key = os.getenv("OPENAI_API_KEY", "").strip()
    if not api_key:
        st.error("Missing OPENAI_API_KEY. Add it to your .env file or set it in the sidebar.")
        return None

    client = OpenAI(api_key=api_key)

    user_msg = f"""Startup Name: {name}
One-liner: {oneliner}
Detailed Description: {description}
Target Audience: {audience}
Revenue Model: {revenue_model}
Industry: {industry}"""

    try:
        response = client.chat.completions.create(
            model="gpt-4o",
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": user_msg},
            ],
            temperature=0.7,
            max_tokens=2000,
        )
        raw = response.choices[0].message.content.strip()
        # Strip markdown code fences if present
        if raw.startswith("```"):
            raw = raw.split("\n", 1)[1]
        if raw.endswith("```"):
            raw = raw.rsplit("```", 1)[0]
        raw = raw.strip()
        return json.loads(raw)
    except json.JSONDecodeError:
        st.error("Failed to parse AI response. Please try again.")
        return None
    except Exception as e:
        st.error(f"OpenAI API error: {e}")
        return None

# ---------------------------------------------------------------------------
# Helper: build radar chart
# ---------------------------------------------------------------------------
def build_radar(scores: dict):
    categories = list(scores.keys())
    labels = [c.replace("_", " ").title() for c in categories]
    values = [scores[c] for c in categories]
    # close the polygon
    labels.append(labels[0])
    values.append(values[0])

    fig = go.Figure(
        data=[
            go.Scatterpolar(
                r=values,
                theta=labels,
                fill="toself",
                fillcolor="rgba(139,92,246,0.2)",
                line=dict(color="#8B5CF6", width=2),
                marker=dict(size=6, color="#EC4899"),
            )
        ]
    )
    fig.update_layout(
        polar=dict(
            bgcolor="rgba(0,0,0,0)",
            radialaxis=dict(
                visible=True,
                range=[0, 100],
                tickfont=dict(color="#888"),
                gridcolor="rgba(255,255,255,0.1)",
            ),
            angularaxis=dict(
                tickfont=dict(color="#e0e0e0", size=13),
                gridcolor="rgba(255,255,255,0.1)",
            ),
        ),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        margin=dict(l=60, r=60, t=40, b=40),
        height=420,
    )
    return fig

# ---------------------------------------------------------------------------
# Helper: score color
# ---------------------------------------------------------------------------
def score_color(score):
    if score >= 75:
        return "#10B981"
    if score >= 50:
        return "#F59E0B"
    return "#EF4444"

def score_ring_class(score):
    if score >= 75:
        return "score-ring-green"
    if score >= 50:
        return "score-ring-amber"
    return "score-ring-red"

# ---------------------------------------------------------------------------
# Helper: export report as text
# ---------------------------------------------------------------------------
def build_report_text(name, data):
    lines = []
    lines.append("=" * 60)
    lines.append(f"  STARTUP VALIDATION REPORT: {name.upper()}")
    lines.append("  Generated by Startup Validator AI")
    lines.append("=" * 60)
    lines.append("")
    lines.append(f"Viability Score: {data['viability_score']} / 100")
    lines.append("")

    lines.append("--- Dimension Scores ---")
    for k, v in data["scores"].items():
        lines.append(f"  {k.replace('_',' ').title()}: {v}/100")
    lines.append("")

    lines.append("--- Market Sizing ---")
    lines.append(f"  TAM: {data['market']['tam']}")
    lines.append(f"  SAM: {data['market']['sam']}")
    lines.append(f"  SOM: {data['market']['som']}")
    lines.append("")

    lines.append("--- Competition ---")
    lines.append(f"  Competitors: {', '.join(data['competition']['competitors'])}")
    lines.append(f"  Differentiation: {data['competition']['differentiation']}")
    lines.append("")

    lines.append("--- Strengths ---")
    for s in data["strengths"]:
        lines.append(f"  + {s}")
    lines.append("")

    lines.append("--- Risks & Challenges ---")
    for r in data["risks"]:
        lines.append(f"  - {r}")
    lines.append("")

    lines.append("--- Go-to-Market Strategy ---")
    for g in data["go_to_market"]:
        lines.append(f"  > {g}")
    lines.append("")

    lines.append("--- Monetization Recommendations ---")
    for m in data["monetization"]:
        lines.append(f"  $ {m}")
    lines.append("")

    v = data["vc_verdict"]
    lines.append("--- VC Verdict ---")
    lines.append(f"  Would a VC fund this? {v['would_fund']}")
    lines.append(f"  Reasoning: {v['reasoning']}")
    lines.append("")

    lines.append("--- Pivot Suggestions ---")
    for i, p in enumerate(data["pivot_suggestions"], 1):
        lines.append(f"  {i}. {p['angle']}: {p['description']}")
    lines.append("")
    lines.append("=" * 60)
    lines.append("Built by Jaswanthi Boyapati | Startup Validator AI")
    lines.append("=" * 60)
    return "\n".join(lines)

# ---------------------------------------------------------------------------
# UI: Header
# ---------------------------------------------------------------------------
st.markdown(
    '<div class="hero-banner">'
    '<p class="hero-title">&#128640; Startup Validator AI</p>'
    '<p class="hero-sub">Would a VC fund your idea?</p>'
    '</div>',
    unsafe_allow_html=True,
)

# ---------------------------------------------------------------------------
# Sidebar: API key + examples
# ---------------------------------------------------------------------------
with st.sidebar:
    st.markdown("### Settings")
    api_key_input = st.text_input(
        "OpenAI API Key",
        type="password",
        help="Your key is never stored. Alternatively, set OPENAI_API_KEY in .env",
    )
    if api_key_input:
        os.environ["OPENAI_API_KEY"] = api_key_input

    st.markdown('<div class="separator"></div>', unsafe_allow_html=True)
    st.markdown("### Quick-load Examples")
    for label in EXAMPLE_IDEAS:
        if st.button(label, key=f"ex_{label}"):
            st.session_state["example"] = EXAMPLE_IDEAS[label]

    st.markdown('<div class="separator"></div>', unsafe_allow_html=True)
    st.markdown(
        "<small>Built by <b>Jaswanthi Boyapati</b></small>",
        unsafe_allow_html=True,
    )

# ---------------------------------------------------------------------------
# Prefill from example if selected
# ---------------------------------------------------------------------------
ex = st.session_state.get("example", {})

# ---------------------------------------------------------------------------
# Input form
# ---------------------------------------------------------------------------
with st.form("idea_form"):
    col1, col2 = st.columns(2)
    with col1:
        startup_name = st.text_input("Startup Name", value=ex.get("name", ""), placeholder="e.g. CodeMentor AI")
    with col2:
        oneliner = st.text_input("One-liner", value=ex.get("oneliner", ""), placeholder="Describe your idea in one sentence")

    description = st.text_area(
        "Detailed Description",
        value=ex.get("description", ""),
        height=140,
        placeholder="What does it do? Who is it for? What problem does it solve?",
    )

    col3, col4, col5 = st.columns(3)
    with col3:
        audience = st.text_input("Target Audience", value=ex.get("audience", ""), placeholder="e.g. SMBs, developers")
    with col4:
        revenue_idx = REVENUE_MODELS.index(ex["revenue"]) if "revenue" in ex else 0
        revenue_model = st.selectbox("Revenue Model", REVENUE_MODELS, index=revenue_idx)
    with col5:
        industry_idx = INDUSTRIES.index(ex["industry"]) if "industry" in ex else 0
        industry = st.selectbox("Industry", INDUSTRIES, index=industry_idx)

    submitted = st.form_submit_button("Validate My Startup Idea")

# Clear example after form renders so it doesn't stick
if "example" in st.session_state:
    del st.session_state["example"]

# ---------------------------------------------------------------------------
# Run analysis
# ---------------------------------------------------------------------------
if submitted:
    if not startup_name or not description:
        st.warning("Please provide at least a startup name and detailed description.")
    else:
        with st.spinner("Analyzing your startup idea with AI..."):
            data = analyze_startup(startup_name, oneliner, description, audience, revenue_model, industry)

        if data:
            st.session_state["result"] = data
            st.session_state["result_name"] = startup_name

# ---------------------------------------------------------------------------
# Display results
# ---------------------------------------------------------------------------
if "result" in st.session_state:
    data = st.session_state["result"]
    name = st.session_state["result_name"]

    st.markdown('<div class="separator"></div>', unsafe_allow_html=True)

    # ---- Top metrics row ----
    mcol1, mcol2, mcol3 = st.columns([1, 1, 1])
    with mcol1:
        color = score_color(data["viability_score"])
        ring_cls = score_ring_class(data["viability_score"])
        st.markdown(
            f'<div class="card" style="text-align:center;">'
            f'<div class="score-ring {ring_cls}">'
            f'<div class="score-ring-inner">'
            f'<span class="big-metric" style="color:{color}">{data["viability_score"]}</span>'
            f'</div></div>'
            f'<p class="metric-label">Viability Score</p></div>',
            unsafe_allow_html=True,
        )
    with mcol2:
        verdict = data["vc_verdict"]["would_fund"]
        css_class = "verdict-yes" if verdict == "Yes" else ("verdict-maybe" if verdict == "Maybe" else "verdict-no")
        verdict_label = "Fund It!" if verdict == "Yes" else ("Maybe" if verdict == "Maybe" else "Pass")
        st.markdown(
            f'<div class="card" style="text-align:center;padding-top:2.5rem;">'
            f'<span class="{css_class}">{verdict_label}</span>'
            f'<p class="metric-label" style="margin-top:1rem;">VC Verdict</p></div>',
            unsafe_allow_html=True,
        )
    with mcol3:
        st.markdown('<div class="card">', unsafe_allow_html=True)
        st.plotly_chart(build_radar(data["scores"]), use_container_width=True, key="radar_top")
        st.markdown("</div>", unsafe_allow_html=True)

    # ---- Tabs ----
    tab_overview, tab_market, tab_competition, tab_strategy, tab_verdict = st.tabs(
        ["Overview", "Market", "Competition", "Strategy", "Verdict"]
    )

    # -- Overview --
    with tab_overview:
        ocol1, ocol2 = st.columns(2)
        with ocol1:
            st.markdown('<div class="card card-strengths bullet-section"><h3>Strengths</h3><ul>', unsafe_allow_html=True)
            for s in data["strengths"]:
                st.markdown(f"<li>{s}</li>", unsafe_allow_html=True)
            st.markdown("</ul></div>", unsafe_allow_html=True)
        with ocol2:
            st.markdown('<div class="card card-risks bullet-section"><h3>Risks & Challenges</h3><ul>', unsafe_allow_html=True)
            for r in data["risks"]:
                st.markdown(f"<li>{r}</li>", unsafe_allow_html=True)
            st.markdown("</ul></div>", unsafe_allow_html=True)

        st.markdown('<div class="card">', unsafe_allow_html=True)
        st.markdown("#### Dimension Scores")
        for k, v in data["scores"].items():
            label = k.replace("_", " ").title()
            st.progress(v / 100, text=f"{label}: {v}/100")
        st.markdown("</div>", unsafe_allow_html=True)

    # -- Market --
    with tab_market:
        m = data["market"]
        mcols = st.columns(3)
        for i, (key, title) in enumerate([("tam", "TAM"), ("sam", "SAM"), ("som", "SOM")]):
            with mcols[i]:
                st.markdown(
                    f'<div class="card card-market"><h3>{title}</h3><p>{m[key]}</p></div>',
                    unsafe_allow_html=True,
                )

    # -- Competition --
    with tab_competition:
        ccol1, ccol2 = st.columns(2)
        with ccol1:
            st.markdown('<div class="card card-risks bullet-section"><h3>Key Competitors</h3><ul>', unsafe_allow_html=True)
            for c in data["competition"]["competitors"]:
                st.markdown(f"<li><b>{c}</b></li>", unsafe_allow_html=True)
            st.markdown("</ul></div>", unsafe_allow_html=True)
        with ccol2:
            st.markdown(
                f'<div class="card card-strengths"><h3>Your Differentiation</h3>'
                f'<p>{data["competition"]["differentiation"]}</p></div>',
                unsafe_allow_html=True,
            )

    # -- Strategy --
    with tab_strategy:
        scol1, scol2 = st.columns(2)
        with scol1:
            st.markdown('<div class="card card-strategy bullet-section"><h3>Go-to-Market Strategy</h3><ul>', unsafe_allow_html=True)
            for g in data["go_to_market"]:
                st.markdown(f"<li>{g}</li>", unsafe_allow_html=True)
            st.markdown("</ul></div>", unsafe_allow_html=True)
        with scol2:
            st.markdown('<div class="card card-market bullet-section"><h3>Monetization Recommendations</h3><ul>', unsafe_allow_html=True)
            for m in data["monetization"]:
                st.markdown(f"<li>{m}</li>", unsafe_allow_html=True)
            st.markdown("</ul></div>", unsafe_allow_html=True)

    # -- Verdict --
    with tab_verdict:
        verdict = data["vc_verdict"]
        css_class = (
            "verdict-yes"
            if verdict["would_fund"] == "Yes"
            else ("verdict-maybe" if verdict["would_fund"] == "Maybe" else "verdict-no")
        )
        v_label = "Fund It!" if verdict["would_fund"] == "Yes" else ("Maybe" if verdict["would_fund"] == "Maybe" else "Pass")
        st.markdown(
            f'<div class="card" style="text-align:center;padding:2.5rem 1.5rem;">'
            f'<span class="{css_class}">{v_label}</span>'
            f'<p style="margin-top:1.5rem;font-size:1.1rem;color:#cbd5e1;max-width:600px;margin-left:auto;margin-right:auto;">{verdict["reasoning"]}</p></div>',
            unsafe_allow_html=True,
        )

    # ---- Pivot Suggestions ----
    st.markdown('<div class="separator"></div>', unsafe_allow_html=True)
    st.markdown("### Pivot Suggestions")
    pcols = st.columns(3)
    for i, p in enumerate(data["pivot_suggestions"]):
        with pcols[i]:
            st.markdown(
                f'<div class="pivot-card">'
                f'<div class="pivot-number">0{i+1}</div>'
                f'<h3>{p["angle"]}</h3><p>{p["description"]}</p></div>',
                unsafe_allow_html=True,
            )

    # ---- Export ----
    st.markdown('<div class="separator"></div>', unsafe_allow_html=True)
    report_text = build_report_text(name, data)
    st.download_button(
        label="Download Validation Report (.txt)",
        data=report_text,
        file_name=f"{name.lower().replace(' ', '_')}_validation_report.txt",
        mime="text/plain",
    )
