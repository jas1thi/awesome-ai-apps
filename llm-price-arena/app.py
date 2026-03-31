"""
LLM Price Arena -- Interactive LLM Pricing Comparison Dashboard
Built by Jaswanthi Boyapati
"""

import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd
from datetime import date

# ---------------------------------------------------------------------------
# Page config
# ---------------------------------------------------------------------------
st.set_page_config(
    page_title="LLM Price Arena",
    page_icon="⚔️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ---------------------------------------------------------------------------
# Custom CSS
# ---------------------------------------------------------------------------
st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&family=Space+Grotesk:wght@400;500;600;700;800&display=swap');

    /* ===== Global ===== */
    .stApp {
        background: #0a0a1a;
        background-image: radial-gradient(ellipse at 20% 50%, rgba(79,70,229,0.08) 0%, transparent 50%),
                          radial-gradient(ellipse at 80% 20%, rgba(124,58,237,0.06) 0%, transparent 50%),
                          radial-gradient(ellipse at 50% 80%, rgba(236,72,153,0.05) 0%, transparent 50%);
    }
    html, body, .stApp, .stMarkdown, .stMarkdown p, .stMarkdown li,
    div[data-testid="stText"], .stCaption, label, .stSelectbox, .stMultiSelect,
    .stNumberInput, .stSlider {
        font-family: 'Inter', sans-serif !important;
    }
    h1, h2, h3, h4, h5, h6,
    .stMarkdown h1, .stMarkdown h2, .stMarkdown h3, .stMarkdown h4 {
        font-family: 'Space Grotesk', sans-serif !important;
        color: #e2e8f0 !important;
    }
    .block-container {
        padding-top: 1.5rem;
        max-width: 1200px;
    }

    /* ===== Hero header ===== */
    .hero-title {
        font-family: 'Space Grotesk', sans-serif;
        font-size: 3.2rem;
        font-weight: 800;
        background: linear-gradient(135deg, #4F46E5 0%, #7C3AED 40%, #EC4899 100%);
        background-size: 200% 200%;
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        animation: gradient-shift 6s ease infinite;
        margin-bottom: 0;
        line-height: 1.15;
        filter: drop-shadow(0 0 30px rgba(124,58,237,0.3));
    }
    @keyframes gradient-shift {
        0%   { background-position: 0% 50%; }
        50%  { background-position: 100% 50%; }
        100% { background-position: 0% 50%; }
    }
    .hero-sub {
        font-family: 'Inter', sans-serif;
        color: #94a3b8;
        font-size: 1.1rem;
        margin-top: 4px;
        font-weight: 400;
        letter-spacing: 0.2px;
    }

    /* ===== Gradient dividers ===== */
    hr, .stDivider > div {
        border: none !important;
        height: 1px !important;
        background: linear-gradient(90deg, transparent, rgba(79,70,229,0.4), rgba(124,58,237,0.4), rgba(236,72,153,0.3), transparent) !important;
        margin: 1.5rem 0 !important;
    }

    /* ===== Metric cards (glassmorphism) ===== */
    div[data-testid="stMetric"] {
        background: rgba(255,255,255,0.03);
        backdrop-filter: blur(10px);
        -webkit-backdrop-filter: blur(10px);
        border: 1px solid rgba(255,255,255,0.08);
        border-radius: 16px;
        padding: 20px 24px;
        box-shadow: 0 8px 32px rgba(0,0,0,0.3), inset 0 1px 0 rgba(255,255,255,0.05);
        transition: transform 0.3s ease, box-shadow 0.3s ease;
    }
    div[data-testid="stMetric"]:hover {
        transform: translateY(-2px);
        box-shadow: 0 12px 40px rgba(79,70,229,0.15), inset 0 1px 0 rgba(255,255,255,0.08);
    }
    div[data-testid="stMetric"] label {
        color: #64748b !important;
        font-size: 0.82rem;
        font-family: 'Inter', sans-serif !important;
        text-transform: uppercase;
        letter-spacing: 0.5px;
        font-weight: 500;
    }
    div[data-testid="stMetric"] div[data-testid="stMetricValue"] {
        color: #f1f5f9 !important;
        font-family: 'Space Grotesk', sans-serif !important;
        font-weight: 700;
    }

    /* ===== Sidebar ===== */
    section[data-testid="stSidebar"] {
        background: #0f0f23 !important;
        border-right: 1px solid rgba(255,255,255,0.06);
    }
    section[data-testid="stSidebar"] .stMarkdown h1,
    section[data-testid="stSidebar"] .stMarkdown h2,
    section[data-testid="stSidebar"] .stMarkdown h3 {
        color: #c4b5fd !important;
        font-family: 'Space Grotesk', sans-serif !important;
    }
    section[data-testid="stSidebar"] label {
        color: #94a3b8 !important;
    }

    /* ===== Buttons ===== */
    .stButton > button {
        background: linear-gradient(135deg, #4F46E5, #7C3AED) !important;
        color: #fff !important;
        border: none !important;
        border-radius: 12px !important;
        font-weight: 700 !important;
        font-family: 'Inter', sans-serif !important;
        padding: 0.5rem 1.5rem !important;
        transition: transform 0.3s ease, box-shadow 0.3s ease !important;
        letter-spacing: 0.3px;
    }
    .stButton > button:hover {
        transform: scale(1.02) !important;
        box-shadow: 0 6px 24px rgba(79,70,229,0.35) !important;
    }

    /* ===== Tables / DataFrames ===== */
    .stDataFrame {
        border-radius: 16px !important;
        overflow: hidden !important;
        border: 1px solid rgba(255,255,255,0.06) !important;
    }
    .stDataFrame [data-testid="stDataFrameResizable"] {
        background: rgba(15,15,35,0.8) !important;
    }

    /* ===== Tabs ===== */
    .stTabs [data-baseweb="tab-list"] {
        gap: 8px;
        border-bottom: 1px solid rgba(255,255,255,0.08);
    }
    .stTabs [data-baseweb="tab"] {
        color: #94a3b8 !important;
        text-transform: uppercase;
        letter-spacing: 1px;
        font-size: 0.8rem;
        font-weight: 600;
        font-family: 'Inter', sans-serif !important;
        transition: color 0.3s ease;
        border-bottom: 2px solid transparent;
        padding-bottom: 8px;
    }
    .stTabs [data-baseweb="tab"][aria-selected="true"] {
        color: #e2e8f0 !important;
        border-image: linear-gradient(90deg, #4F46E5, #7C3AED) 1;
    }
    .stTabs [data-baseweb="tab"]:hover {
        color: #c4b5fd !important;
    }

    /* ===== Expanders ===== */
    .streamlit-expanderHeader {
        background: rgba(255,255,255,0.03) !important;
        border-radius: 12px !important;
        font-family: 'Space Grotesk', sans-serif !important;
        color: #c4b5fd !important;
        transition: background 0.3s ease;
    }
    .streamlit-expanderHeader:hover {
        background: rgba(255,255,255,0.06) !important;
    }

    /* ===== Progress bars ===== */
    .stProgress > div > div > div > div {
        background: linear-gradient(90deg, #4F46E5, #7C3AED, #EC4899) !important;
        border-radius: 8px;
    }

    /* ===== Section headings ===== */
    .stMarkdown h3 {
        font-size: 1.4rem !important;
        font-weight: 700 !important;
        letter-spacing: -0.3px;
        padding-top: 0.5rem;
    }

    /* ===== Number input / select styling ===== */
    input, .stSelectbox > div, .stMultiSelect > div {
        border-radius: 10px !important;
    }

    /* ===== Footer ===== */
    .footer-container {
        text-align: center;
        color: #475569;
        font-size: 0.85rem;
        padding: 2rem 0 2.5rem 0;
        font-family: 'Inter', sans-serif;
    }
    .footer-container strong {
        color: #94a3b8;
    }
    .footer-container .footer-brand {
        background: linear-gradient(90deg, #4F46E5, #7C3AED);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        font-weight: 700;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# ---------------------------------------------------------------------------
# LLM pricing data  (prices in USD per 1 M tokens)
# ---------------------------------------------------------------------------
LAST_UPDATED = "2026-03-28"

MODELS = [
    # OpenAI
    {"provider": "OpenAI",    "model": "GPT-4o",         "input_price": 2.50,  "output_price": 10.00, "context_window": 128_000,   "speed": 4, "use_cases": ["chat", "coding", "reasoning"]},
    {"provider": "OpenAI",    "model": "GPT-4o-mini",    "input_price": 0.15,  "output_price": 0.60,  "context_window": 128_000,   "speed": 5, "use_cases": ["chat", "coding"]},
    {"provider": "OpenAI",    "model": "GPT-4.1",        "input_price": 2.00,  "output_price": 8.00,  "context_window": 1_047_576, "speed": 4, "use_cases": ["chat", "coding", "reasoning"]},
    {"provider": "OpenAI",    "model": "o3",             "input_price": 10.00, "output_price": 40.00, "context_window": 200_000,   "speed": 2, "use_cases": ["reasoning", "coding"]},
    {"provider": "OpenAI",    "model": "o4-mini",        "input_price": 1.10,  "output_price": 4.40,  "context_window": 200_000,   "speed": 3, "use_cases": ["reasoning", "coding"]},
    # Anthropic
    {"provider": "Anthropic", "model": "Claude Opus 4",  "input_price": 15.00, "output_price": 75.00, "context_window": 200_000,   "speed": 2, "use_cases": ["reasoning", "coding", "chat"]},
    {"provider": "Anthropic", "model": "Claude Sonnet 4","input_price": 3.00,  "output_price": 15.00, "context_window": 200_000,   "speed": 4, "use_cases": ["chat", "coding", "reasoning"]},
    {"provider": "Anthropic", "model": "Claude Haiku 3.5","input_price": 0.80, "output_price": 4.00,  "context_window": 200_000,   "speed": 5, "use_cases": ["chat", "coding"]},
    # Google
    {"provider": "Google",    "model": "Gemini 2.5 Pro", "input_price": 1.25,  "output_price": 10.00, "context_window": 1_048_576, "speed": 4, "use_cases": ["chat", "coding", "reasoning"]},
    {"provider": "Google",    "model": "Gemini 2.5 Flash","input_price": 0.15, "output_price": 0.60,  "context_window": 1_048_576, "speed": 5, "use_cases": ["chat", "coding"]},
    {"provider": "Google",    "model": "Gemini Flash Lite","input_price": 0.075,"output_price": 0.30, "context_window": 1_048_576, "speed": 5, "use_cases": ["chat"]},
    # Meta (open-source, typical hosted pricing)
    {"provider": "Meta",      "model": "Llama 3.3 70B",  "input_price": 0.00,  "output_price": 0.00,  "context_window": 128_000,   "speed": 4, "use_cases": ["chat", "coding"]},
    {"provider": "Meta",      "model": "Llama 4 Scout",  "input_price": 0.00,  "output_price": 0.00,  "context_window": 512_000,   "speed": 4, "use_cases": ["chat", "coding", "reasoning"]},
    {"provider": "Meta",      "model": "Llama 4 Maverick","input_price": 0.00, "output_price": 0.00,  "context_window": 1_048_576, "speed": 3, "use_cases": ["chat", "coding", "reasoning"]},
    # Mistral
    {"provider": "Mistral",   "model": "Mistral Large",  "input_price": 2.00,  "output_price": 6.00,  "context_window": 128_000,   "speed": 3, "use_cases": ["chat", "coding", "reasoning"]},
    {"provider": "Mistral",   "model": "Mistral Medium",  "input_price": 0.40, "output_price": 2.00,  "context_window": 128_000,   "speed": 4, "use_cases": ["chat", "coding"]},
    {"provider": "Mistral",   "model": "Mistral Small",  "input_price": 0.10,  "output_price": 0.30,  "context_window": 128_000,   "speed": 5, "use_cases": ["chat"]},
    # DeepSeek
    {"provider": "DeepSeek",  "model": "DeepSeek V3",    "input_price": 0.27,  "output_price": 1.10,  "context_window": 128_000,   "speed": 4, "use_cases": ["chat", "coding"]},
    {"provider": "DeepSeek",  "model": "DeepSeek R1",    "input_price": 0.55,  "output_price": 2.19,  "context_window": 128_000,   "speed": 3, "use_cases": ["reasoning", "coding"]},
]

PROVIDER_COLORS = {
    "OpenAI": "#10a37f",
    "Anthropic": "#d97706",
    "Google": "#4285F4",
    "Meta": "#1877F2",
    "Mistral": "#FF7000",
    "DeepSeek": "#7C3AED",
}

SPEED_LABELS = {1: "Very Slow", 2: "Slow", 3: "Medium", 4: "Fast", 5: "Very Fast"}

# ---------------------------------------------------------------------------
# Build DataFrame
# ---------------------------------------------------------------------------

@st.cache_data
def build_df():
    df = pd.DataFrame(MODELS)
    df["use_cases_str"] = df["use_cases"].apply(lambda x: ", ".join(x))
    df["speed_label"] = df["speed"].map(SPEED_LABELS)
    df["context_k"] = df["context_window"].apply(lambda x: f"{x // 1000}K")
    return df


df = build_df()

# ---------------------------------------------------------------------------
# Sidebar filters
# ---------------------------------------------------------------------------
st.sidebar.markdown("## Filters")

use_case_opts = sorted({uc for row in MODELS for uc in row["use_cases"]})
selected_use_cases = st.sidebar.multiselect(
    "Use Case", use_case_opts, default=use_case_opts, help="Filter models that support these use cases"
)

providers = sorted(df["provider"].unique())
selected_providers = st.sidebar.multiselect("Provider", providers, default=providers)

budget_max = st.sidebar.slider(
    "Max Input Price ($/1M tokens)", 0.0, 20.0, 20.0, step=0.5,
    help="Hide models above this input price"
)

min_context = st.sidebar.select_slider(
    "Min Context Window",
    options=[0, 32_000, 64_000, 128_000, 200_000, 512_000, 1_000_000],
    format_func=lambda x: f"{x // 1000}K" if x else "Any",
    value=0,
)

# Apply filters
mask = (
    df["provider"].isin(selected_providers)
    & (df["input_price"] <= budget_max)
    & (df["context_window"] >= min_context)
    & df["use_cases"].apply(lambda ucs: bool(set(ucs) & set(selected_use_cases)))
)
filtered = df[mask].copy()

# ---------------------------------------------------------------------------
# Header
# ---------------------------------------------------------------------------
st.markdown('<h1 class="hero-title">LLM Price Arena</h1>', unsafe_allow_html=True)
st.markdown(
    '<p class="hero-sub">Compare pricing across every major LLM provider &mdash; find the best model for your budget and use case.</p>',
    unsafe_allow_html=True,
)

# ---------------------------------------------------------------------------
# Top metrics row
# ---------------------------------------------------------------------------
col1, col2, col3, col4 = st.columns(4)
col1.metric("Models Tracked", len(df))
col2.metric("Providers", df["provider"].nunique())
cheapest = filtered.loc[filtered["input_price"] > 0, "input_price"].min() if len(filtered[filtered["input_price"] > 0]) else 0
col3.metric("Cheapest Paid Input", f"${cheapest:.2f}/1M" if cheapest else "N/A")
col4.metric("Last Updated", LAST_UPDATED)

st.divider()

# ---------------------------------------------------------------------------
# Cost Calculator
# ---------------------------------------------------------------------------
st.markdown("### Monthly Cost Calculator")
st.caption("Enter your expected monthly token volumes to see projected costs per model.")

calc_c1, calc_c2 = st.columns(2)
monthly_input_m = calc_c1.number_input(
    "Monthly Input Tokens (millions)", min_value=0.0, value=10.0, step=1.0, format="%.1f"
)
monthly_output_m = calc_c2.number_input(
    "Monthly Output Tokens (millions)", min_value=0.0, value=2.0, step=0.5, format="%.1f"
)

if len(filtered):
    cost_df = filtered.copy()
    cost_df["monthly_cost"] = (
        cost_df["input_price"] * monthly_input_m
        + cost_df["output_price"] * monthly_output_m
    )
    cost_df = cost_df.sort_values("monthly_cost")

    # Bar chart
    fig_cost = px.bar(
        cost_df,
        x="model",
        y="monthly_cost",
        color="provider",
        color_discrete_map=PROVIDER_COLORS,
        labels={"monthly_cost": "Est. Monthly Cost ($)", "model": ""},
        title="Estimated Monthly Cost (sorted cheapest first)",
        text_auto="$.2f",
    )
    fig_cost.update_layout(
        plot_bgcolor="rgba(0,0,0,0)",
        paper_bgcolor="rgba(0,0,0,0)",
        font_color="#ccc",
        xaxis_tickangle=-40,
        height=450,
        showlegend=True,
        legend_title_text="Provider",
    )
    fig_cost.update_traces(textposition="outside")
    st.plotly_chart(fig_cost, use_container_width=True)

    # Cost table
    with st.expander("View detailed cost table"):
        display_cols = ["provider", "model", "input_price", "output_price", "context_k", "speed_label", "monthly_cost"]
        display_df = cost_df[display_cols].rename(columns={
            "provider": "Provider",
            "model": "Model",
            "input_price": "Input ($/1M)",
            "output_price": "Output ($/1M)",
            "context_k": "Context",
            "speed_label": "Speed",
            "monthly_cost": "Monthly Cost ($)",
        })
        st.dataframe(
            display_df.style.format({"Input ($/1M)": "${:.2f}", "Output ($/1M)": "${:.2f}", "Monthly Cost ($)": "${:,.2f}"}),
            use_container_width=True,
            hide_index=True,
        )
else:
    st.warning("No models match the current filters. Adjust the sidebar to see results.")

st.divider()

# ---------------------------------------------------------------------------
# Price vs Performance scatter
# ---------------------------------------------------------------------------
st.markdown("### Price vs Speed Analysis")

if len(filtered):
    scatter_df = filtered.copy()
    scatter_df["avg_price"] = (scatter_df["input_price"] + scatter_df["output_price"]) / 2

    fig_scatter = px.scatter(
        scatter_df,
        x="avg_price",
        y="speed",
        size="context_window",
        color="provider",
        color_discrete_map=PROVIDER_COLORS,
        hover_name="model",
        hover_data={"input_price": ":.2f", "output_price": ":.2f", "context_k": True, "avg_price": False, "speed": False},
        labels={"avg_price": "Avg Token Price ($/1M)", "speed": "Speed Rating (1-5)"},
        title="Lower price + higher speed = better value (bubble size = context window)",
        size_max=55,
    )
    fig_scatter.update_layout(
        plot_bgcolor="rgba(0,0,0,0)",
        paper_bgcolor="rgba(0,0,0,0)",
        font_color="#ccc",
        height=480,
        yaxis=dict(tickvals=[1, 2, 3, 4, 5], ticktext=["Very Slow", "Slow", "Medium", "Fast", "Very Fast"]),
    )
    st.plotly_chart(fig_scatter, use_container_width=True)

st.divider()

# ---------------------------------------------------------------------------
# Best Value Recommendation Engine
# ---------------------------------------------------------------------------
st.markdown("### Best Value Recommendations")
st.caption("Tailored picks based on your selected filters and token volumes.")

if len(filtered):
    cost_df_rec = filtered.copy()
    cost_df_rec["monthly_cost"] = (
        cost_df_rec["input_price"] * monthly_input_m
        + cost_df_rec["output_price"] * monthly_output_m
    )

    # Scoring: normalize cost (inverted) and speed, then blend
    max_cost = cost_df_rec["monthly_cost"].max()
    if max_cost > 0:
        cost_df_rec["cost_score"] = 1 - (cost_df_rec["monthly_cost"] / max_cost)
    else:
        cost_df_rec["cost_score"] = 1.0
    cost_df_rec["speed_score"] = cost_df_rec["speed"] / 5.0
    cost_df_rec["context_score"] = cost_df_rec["context_window"] / cost_df_rec["context_window"].max()
    cost_df_rec["value_score"] = (
        cost_df_rec["cost_score"] * 0.45
        + cost_df_rec["speed_score"] * 0.30
        + cost_df_rec["context_score"] * 0.25
    )
    top3 = cost_df_rec.sort_values("value_score", ascending=False).head(3)

    rec_cols = st.columns(3)
    medals = ["Best Value", "Runner-Up", "Third Pick"]
    medal_icons = ["🥇", "🥈", "🥉"]
    for idx, (_, row) in enumerate(top3.iterrows()):
        with rec_cols[idx]:
            st.markdown(f"#### {medal_icons[idx]} {medals[idx]}")
            st.metric(row["model"], f"${row['monthly_cost']:,.2f}/mo")
            st.caption(
                f"**{row['provider']}** | {row['speed_label']} | {row['context_k']} context"
            )
            st.progress(min(row["value_score"], 1.0), text=f"Value score: {row['value_score']:.0%}")

    st.divider()

    # ---------------------------------------------------------------------------
    # Provider cost breakdown (grouped bar)
    # ---------------------------------------------------------------------------
    st.markdown("### Input vs Output Pricing by Model")

    price_melt = filtered.melt(
        id_vars=["model", "provider"],
        value_vars=["input_price", "output_price"],
        var_name="price_type",
        value_name="price",
    )
    price_melt["price_type"] = price_melt["price_type"].map(
        {"input_price": "Input", "output_price": "Output"}
    )

    fig_group = px.bar(
        price_melt,
        x="model",
        y="price",
        color="price_type",
        barmode="group",
        color_discrete_map={"Input": "#6C63FF", "Output": "#FF6584"},
        labels={"price": "Price ($/1M tokens)", "model": ""},
        title="Input vs Output token pricing across models",
    )
    fig_group.update_layout(
        plot_bgcolor="rgba(0,0,0,0)",
        paper_bgcolor="rgba(0,0,0,0)",
        font_color="#ccc",
        xaxis_tickangle=-40,
        height=450,
        legend_title_text="Token Type",
    )
    st.plotly_chart(fig_group, use_container_width=True)

    st.divider()

    # ---------------------------------------------------------------------------
    # Context Window Comparison
    # ---------------------------------------------------------------------------
    st.markdown("### Context Window Comparison")

    ctx_df = filtered.sort_values("context_window", ascending=True)
    fig_ctx = px.bar(
        ctx_df,
        y="model",
        x="context_window",
        color="provider",
        color_discrete_map=PROVIDER_COLORS,
        orientation="h",
        labels={"context_window": "Tokens", "model": ""},
        title="Context window size by model",
        text="context_k",
    )
    fig_ctx.update_layout(
        plot_bgcolor="rgba(0,0,0,0)",
        paper_bgcolor="rgba(0,0,0,0)",
        font_color="#ccc",
        height=max(350, len(ctx_df) * 36),
        showlegend=True,
    )
    st.plotly_chart(fig_ctx, use_container_width=True)

# ---------------------------------------------------------------------------
# Full data table
# ---------------------------------------------------------------------------
st.divider()
st.markdown("### Full Model Directory")

show_df = filtered[["provider", "model", "input_price", "output_price", "context_k", "speed_label", "use_cases_str"]].rename(columns={
    "provider": "Provider",
    "model": "Model",
    "input_price": "Input ($/1M)",
    "output_price": "Output ($/1M)",
    "context_k": "Context",
    "speed_label": "Speed",
    "use_cases_str": "Use Cases",
})
st.dataframe(
    show_df.style.format({"Input ($/1M)": "${:.2f}", "Output ($/1M)": "${:.2f}"}),
    use_container_width=True,
    hide_index=True,
)

# ---------------------------------------------------------------------------
# Footer
# ---------------------------------------------------------------------------
st.divider()
st.markdown(
    f"""
    <div class="footer-container">
        <span class="footer-brand">LLM Price Arena</span> &mdash; Built by <strong>Jaswanthi Boyapati</strong> | Data last updated {LAST_UPDATED}<br>
        Prices sourced from official provider documentation. Open-source models shown at $0 (self-host cost varies).
    </div>
    """,
    unsafe_allow_html=True,
)
