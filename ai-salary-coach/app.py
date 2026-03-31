import os
import sys
import streamlit as st
import json
from openai import OpenAI
import plotly.graph_objects as go

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from shared_theme import inject_theme, app_header

# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------

st.set_page_config(
    page_title="AI Salary Negotiation Coach",
    page_icon="💼",
    layout="wide",
)

inject_theme()
app_header("AI Salary Coach", "Salary research, negotiation scripts, and offer analysis", "job")

USER_CONTEXT = (
    "The user is Jaswanthi, who holds an MS in Data Science and has approximately "
    "2 years of professional experience. She is targeting AI/ML Engineer roles in "
    "Houston TX, Remote positions, and the Bay Area. Target companies include FAANG "
    "(Meta, Apple, Amazon, Netflix, Google), well-funded AI startups, and Houston-based "
    "companies. Always factor this background into your responses."
)

SYSTEM_BASE = (
    "You are an expert AI salary negotiation coach specializing in AI/ML engineering "
    "compensation. You have deep knowledge of current market rates, equity structures, "
    "negotiation tactics, and hiring practices at tech companies. Be specific, data-driven, "
    "and actionable. Use dollar amounts and percentages whenever possible.\n\n"
    f"User context: {USER_CONTEXT}"
)


def get_client() -> OpenAI:
    api_key = st.session_state.get("openai_api_key", "")
    if not api_key:
        st.error("Please enter your OpenRouter API key in the sidebar to continue.")
        st.stop()
    return OpenAI(api_key=api_key, base_url="https://openrouter.ai/api/v1")


def chat(system: str, user: str, model: str = "anthropic/claude-sonnet-4.6") -> str:
    client = get_client()
    response = client.chat.completions.create(
        model=model,
        messages=[
            {"role": "system", "content": system},
            {"role": "user", "content": user},
        ],
        temperature=0.7,
    )
    return response.choices[0].message.content


def chat_multi(system: str, messages: list, model: str = "anthropic/claude-sonnet-4.6") -> str:
    client = get_client()
    response = client.chat.completions.create(
        model=model,
        messages=[{"role": "system", "content": system}] + messages,
        temperature=0.8,
    )
    return response.choices[0].message.content


# ---------------------------------------------------------------------------
# Sidebar
# ---------------------------------------------------------------------------

with st.sidebar:
    st.title("AI Salary Coach")
    st.caption("Negotiation prep for AI/ML roles")
    st.divider()
    api_key_input = st.text_input(
        "OpenRouter API Key", type="password", placeholder="sk-...",
        help="Your OpenRouter API key (openrouter.ai)"
    )
    if api_key_input:
        st.session_state["openai_api_key"] = api_key_input
    st.divider()
    st.markdown(
        "**Your Profile**\n"
        "- Jaswanthi\n"
        "- MS Data Science\n"
        "- ~2 years experience\n"
        "- Target: AI/ML Engineer\n"
        "- Locations: Houston, Remote, Bay Area\n"
        "- Companies: FAANG, startups, Houston cos"
    )

# ---------------------------------------------------------------------------
# Tabs
# ---------------------------------------------------------------------------

tab_research, tab_analyzer, tab_scripts, tab_practice, tab_compare = st.tabs(
    [
        "Salary Research",
        "Offer Analyzer",
        "Negotiation Scripts",
        "Practice",
        "Compare Offers",
    ]
)

# ===================== TAB 1: SALARY RESEARCH ==============================

with tab_research:
    st.header("Salary Research")
    st.write("Get detailed compensation data for a specific role, company, and location.")

    col1, col2 = st.columns(2)
    with col1:
        role = st.text_input("Job Title / Role", value="AI/ML Engineer", key="sr_role")
        company = st.text_input("Company (optional)", placeholder="e.g. Google, Startup", key="sr_company")
    with col2:
        location = st.selectbox(
            "Location",
            ["Houston, TX", "Remote (US)", "San Francisco / Bay Area", "New York, NY", "Seattle, WA", "Austin, TX", "Other"],
            key="sr_location",
        )
        experience = st.selectbox(
            "Experience Level",
            ["Entry-level (0-1 yr)", "Early career (1-3 yrs)", "Mid-level (3-5 yrs)", "Senior (5-8 yrs)", "Staff+ (8+ yrs)"],
            index=1,
            key="sr_exp",
        )

    if st.button("Research Salary", type="primary", key="sr_btn"):
        prompt = (
            f"Provide a comprehensive salary research report for:\n"
            f"- Role: {role}\n"
            f"- Company: {company if company else 'General market'}\n"
            f"- Location: {location}\n"
            f"- Experience: {experience}\n\n"
            "Include the following sections with specific dollar amounts:\n"
            "1. **Salary Range** - base, bonus, equity, and total compensation at 25th, 50th, 75th, and 90th percentiles.\n"
            "2. **Market Comparison** - how this role/level compares to the broader AI/ML market.\n"
            "3. **Cost of Living Adjustment** - compare to a baseline (e.g., national average) and note effective purchasing power.\n"
            "4. **Compensation Breakdown** - typical base salary, signing bonus, annual bonus (%), RSU/equity grant value and vesting.\n"
            "5. **Sources & Methodology** - mention data sources like levels.fyi, Glassdoor, Blind, public H1B data, etc.\n\n"
            "Format with markdown headers and bullet points. Be specific with numbers."
        )
        with st.spinner("Researching compensation data..."):
            result = chat(SYSTEM_BASE, prompt)
        st.markdown(result)

        # Quick visual
        st.subheader("Estimated Total Comp Distribution")
        fig = go.Figure()
        # Placeholder percentile data - the LLM response has the real numbers
        fig.add_trace(go.Bar(
            x=["25th %ile", "50th %ile", "75th %ile", "90th %ile"],
            y=[120_000, 155_000, 200_000, 260_000],
            marker_color=["#636EFA", "#00CC96", "#EF553B", "#AB63FA"],
            text=["$120K", "$155K", "$200K", "$260K"],
            textposition="outside",
        ))
        fig.update_layout(
            yaxis_title="Total Compensation (USD)",
            template="plotly_white",
            height=350,
            margin=dict(t=20),
        )
        st.plotly_chart(fig, use_container_width=True)
        st.caption("Chart shows approximate percentiles for early-career AI/ML roles. Refer to the report above for role-specific numbers.")


# ===================== TAB 2: OFFER ANALYZER ===============================

with tab_analyzer:
    st.header("Offer Analyzer")
    st.write("Paste your offer details and get a thorough breakdown with actionable advice.")

    offer_text = st.text_area(
        "Paste your offer details here",
        height=250,
        placeholder=(
            "Example:\n"
            "Company: Acme AI\n"
            "Role: ML Engineer II\n"
            "Base: $160,000\n"
            "Signing Bonus: $20,000\n"
            "Annual Bonus: 15%\n"
            "RSU: $200,000 over 4 years, 1-year cliff\n"
            "Location: Remote\n"
            "Benefits: 401k match 50% up to 6%, health/dental/vision, unlimited PTO"
        ),
        key="oa_offer",
    )

    if st.button("Analyze Offer", type="primary", key="oa_btn"):
        if not offer_text.strip():
            st.warning("Please paste your offer details first.")
        else:
            prompt = (
                f"Analyze the following job offer in detail:\n\n{offer_text}\n\n"
                "Provide these sections:\n"
                "1. **Total Compensation Calculation** - year-by-year breakdown for years 1-4, "
                "including base, bonus, equity vesting, signing bonus. Show annual and cumulative totals.\n"
                "2. **Market Rate Comparison** - how does this compare to market for the role/level/location? "
                "Is it below, at, or above market? By how much?\n"
                "3. **Red Flags** - anything concerning or unusual in the offer.\n"
                "4. **Negotiable vs Non-Negotiable** - categorize each component.\n"
                "5. **Equity Deep Dive** - vesting schedule, cliff, valuation considerations, "
                "liquidity risk (public vs private), tax implications (RSU vs ISO vs NSO).\n"
                "6. **Recommended Counter** - specific numbers to counter with and justification.\n\n"
                "Be specific with dollar amounts. Use tables where helpful."
            )
            with st.spinner("Analyzing your offer..."):
                result = chat(SYSTEM_BASE, prompt)
            st.markdown(result)


# ===================== TAB 3: NEGOTIATION SCRIPTS ==========================

with tab_scripts:
    st.header("Negotiation Script Generator")
    st.write("Get word-for-word scripts tailored to your situation.")

    script_type = st.selectbox(
        "Script Type",
        [
            "Initial Counter-Offer Email",
            "Phone Negotiation Talking Points",
            "Competing Offer Leverage Script",
            '"I Need More Time" Response',
            "Acceptance with Conditions Email",
            "Graceful Decline Email",
        ],
        key="ns_type",
    )

    col1, col2 = st.columns(2)
    with col1:
        ns_company = st.text_input("Company Name", key="ns_company")
        ns_role = st.text_input("Role", value="AI/ML Engineer", key="ns_role")
        ns_offered = st.text_input("Offered Comp (brief)", placeholder="e.g. $150K base + $100K RSU/4yr", key="ns_offered")
    with col2:
        ns_target = st.text_input("Your Target Comp", placeholder="e.g. $175K base + $200K RSU/4yr", key="ns_target")
        ns_leverage = st.text_input("Leverage / Competing Offer (optional)", placeholder="e.g. Have an offer from Google at $180K", key="ns_leverage")
        ns_tone = st.selectbox("Tone", ["Professional & Confident", "Warm & Collaborative", "Direct & Assertive"], key="ns_tone")

    if st.button("Generate Script", type="primary", key="ns_btn"):
        prompt = (
            f"Generate a word-for-word {script_type} with the following details:\n"
            f"- Company: {ns_company or 'a tech company'}\n"
            f"- Role: {ns_role}\n"
            f"- Current Offer: {ns_offered or 'not specified'}\n"
            f"- Target: {ns_target or 'not specified'}\n"
            f"- Leverage: {ns_leverage or 'none specified'}\n"
            f"- Tone: {ns_tone}\n\n"
            "Requirements:\n"
            "- Provide the COMPLETE script, not a template with blanks.\n"
            "- Include subject line for emails.\n"
            "- Add [PAUSE] markers for phone scripts where the user should stop and let the recruiter respond.\n"
            "- Include alternative phrasings for key sentences.\n"
            "- Add coaching notes in *italics* explaining the strategy behind each section.\n"
            "- End with DO's and DON'Ts for delivery."
        )
        with st.spinner("Crafting your script..."):
            result = chat(SYSTEM_BASE, prompt)
        st.markdown(result)


# ===================== TAB 4: NEGOTIATION PRACTICE =========================

with tab_practice:
    st.header("Negotiation Simulator")
    st.write(
        "Practice negotiating with an AI recruiter. The AI will use realistic pushback "
        "tactics. Type 'FEEDBACK' at any time to get coaching notes on your performance."
    )

    # Simulator setup
    with st.expander("Scenario Setup", expanded=True):
        col1, col2 = st.columns(2)
        with col1:
            sim_company = st.text_input("Company", value="Google", key="sim_company")
            sim_role = st.text_input("Role", value="ML Engineer L4", key="sim_role")
        with col2:
            sim_offer = st.text_input("Their Offer", value="$165K base, $150K RSU/4yr, $30K signing", key="sim_offer")
            sim_your_target = st.text_input("Your Target", value="$185K base, $250K RSU/4yr, $50K signing", key="sim_target")

    RECRUITER_SYSTEM = (
        f"{SYSTEM_BASE}\n\n"
        "You are now role-playing as a recruiter/hiring manager for the negotiation simulation.\n"
        f"Company: {st.session_state.get('sim_company', 'Google')}\n"
        f"Role: {st.session_state.get('sim_role', 'ML Engineer L4')}\n"
        f"Initial offer: {st.session_state.get('sim_offer', '$165K base, $150K RSU/4yr, $30K signing')}\n\n"
        "Rules:\n"
        "- Stay in character as the recruiter. Be realistic.\n"
        "- Use common pushback tactics: budget constraints, internal equity, 'that is our best offer', "
        "policy limits, band caps, needing manager approval, etc.\n"
        "- Be willing to move somewhat but make the candidate work for it.\n"
        "- Do NOT immediately cave. Push back 2-3 times before conceding on anything.\n"
        "- Keep responses concise (2-4 sentences) like a real conversation.\n"
        "- If the user says 'FEEDBACK', break character and provide detailed coaching on their "
        "negotiation performance so far: what they did well, what to improve, and specific suggestions."
    )

    # Initialize chat history
    if "sim_messages" not in st.session_state:
        st.session_state.sim_messages = []

    if st.button("Start New Simulation", key="sim_start"):
        st.session_state.sim_messages = [
            {
                "role": "assistant",
                "content": (
                    f"Hi Jaswanthi! Thanks for taking the time to chat. We are really excited about "
                    f"extending you an offer for the {st.session_state.get('sim_role', 'ML Engineer L4')} "
                    f"position at {st.session_state.get('sim_company', 'Google')}. "
                    f"As discussed, we would like to offer you {st.session_state.get('sim_offer', '$165K base, $150K RSU/4yr, $30K signing')}. "
                    "We think this is a very competitive package. How does that sound to you?"
                ),
            }
        ]

    # Display messages
    for msg in st.session_state.sim_messages:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])

    # Chat input
    if user_input := st.chat_input("Your response...", key="sim_input"):
        st.session_state.sim_messages.append({"role": "user", "content": user_input})
        with st.chat_message("user"):
            st.markdown(user_input)

        with st.chat_message("assistant"):
            with st.spinner("Recruiter is thinking..."):
                reply = chat_multi(RECRUITER_SYSTEM, st.session_state.sim_messages)
            st.markdown(reply)
        st.session_state.sim_messages.append({"role": "assistant", "content": reply})


# ===================== TAB 5: COMPARE OFFERS ===============================

with tab_compare:
    st.header("Compensation Comparison")
    st.write("Compare up to 3 offers side by side.")

    num_offers = st.radio("Number of offers to compare", [2, 3], horizontal=True, key="co_num")

    offers_data = []
    cols = st.columns(num_offers)

    for i, col in enumerate(cols):
        with col:
            st.subheader(f"Offer {i + 1}")
            company = st.text_input("Company", key=f"co_company_{i}")
            base = st.number_input("Base Salary ($)", min_value=0, value=150_000, step=5_000, key=f"co_base_{i}")
            signing = st.number_input("Signing Bonus ($)", min_value=0, value=20_000, step=5_000, key=f"co_signing_{i}")
            annual_bonus_pct = st.number_input("Annual Bonus (%)", min_value=0, value=15, step=1, key=f"co_bonus_{i}")
            equity_total = st.number_input("Total Equity / RSU ($, 4yr)", min_value=0, value=200_000, step=10_000, key=f"co_equity_{i}")
            benefits_value = st.number_input("Est. Benefits Value ($/yr)", min_value=0, value=15_000, step=1_000, key=f"co_benefits_{i}")
            location = st.text_input("Location", value="Remote", key=f"co_loc_{i}")
            growth = st.slider("Growth Potential (1-10)", 1, 10, 7, key=f"co_growth_{i}")

            annual_bonus = base * annual_bonus_pct / 100
            equity_annual = equity_total / 4
            year1_total = base + signing + annual_bonus + equity_annual + benefits_value
            annual_total = base + annual_bonus + equity_annual + benefits_value

            offers_data.append({
                "company": company or f"Offer {i+1}",
                "base": base,
                "signing": signing,
                "annual_bonus": annual_bonus,
                "equity_annual": equity_annual,
                "equity_total": equity_total,
                "benefits": benefits_value,
                "year1": year1_total,
                "annual": annual_total,
                "location": location,
                "growth": growth,
            })

    if st.button("Compare Offers", type="primary", key="co_btn"):
        st.divider()
        company_names = [o["company"] for o in offers_data]

        # --- Chart 1: Total Comp Breakdown ---
        st.subheader("Year 1 Total Compensation Breakdown")
        fig1 = go.Figure()
        components = [
            ("Base Salary", "base", "#636EFA"),
            ("Annual Bonus", "annual_bonus", "#00CC96"),
            ("Equity (Annual)", "equity_annual", "#EF553B"),
            ("Signing Bonus", "signing", "#FFA15A"),
            ("Benefits", "benefits", "#AB63FA"),
        ]
        for label, key, color in components:
            fig1.add_trace(go.Bar(
                name=label,
                x=company_names,
                y=[o[key] for o in offers_data],
                marker_color=color,
                text=[f"${o[key]:,.0f}" for o in offers_data],
                textposition="inside",
            ))
        fig1.update_layout(
            barmode="stack",
            yaxis_title="USD ($)",
            template="plotly_white",
            height=450,
            legend=dict(orientation="h", yanchor="bottom", y=1.02),
        )
        st.plotly_chart(fig1, use_container_width=True)

        # --- Chart 2: Annual Total (no signing) ---
        st.subheader("Annualized Total Compensation (Years 2-4)")
        fig2 = go.Figure()
        fig2.add_trace(go.Bar(
            x=company_names,
            y=[o["annual"] for o in offers_data],
            marker_color=["#636EFA", "#00CC96", "#EF553B"][:num_offers],
            text=[f"${o['annual']:,.0f}" for o in offers_data],
            textposition="outside",
        ))
        fig2.update_layout(
            yaxis_title="USD ($)",
            template="plotly_white",
            height=350,
            margin=dict(t=20),
        )
        st.plotly_chart(fig2, use_container_width=True)

        # --- Chart 3: Growth Potential ---
        st.subheader("Growth Potential Rating")
        fig3 = go.Figure()
        fig3.add_trace(go.Bar(
            x=company_names,
            y=[o["growth"] for o in offers_data],
            marker_color=["#636EFA", "#00CC96", "#EF553B"][:num_offers],
            text=[str(o["growth"]) for o in offers_data],
            textposition="outside",
        ))
        fig3.update_layout(
            yaxis_title="Rating (1-10)",
            yaxis_range=[0, 11],
            template="plotly_white",
            height=300,
            margin=dict(t=20),
        )
        st.plotly_chart(fig3, use_container_width=True)

        # --- 4-year projection table ---
        st.subheader("4-Year Cumulative Earnings")
        table_data = {}
        for o in offers_data:
            four_year = o["year1"] + o["annual"] * 3
            table_data[o["company"]] = {
                "Year 1": f"${o['year1']:,.0f}",
                "Year 2": f"${o['year1'] + o['annual']:,.0f}",
                "Year 3": f"${o['year1'] + o['annual'] * 2:,.0f}",
                "Year 4 (Cumulative)": f"${four_year:,.0f}",
            }
        st.table(table_data)

        # --- AI Analysis ---
        st.subheader("AI Analysis")
        comparison_prompt = (
            "Compare these job offers and give a recommendation:\n\n"
        )
        for o in offers_data:
            comparison_prompt += (
                f"**{o['company']}** ({o['location']}): "
                f"Base ${o['base']:,}, Signing ${o['signing']:,}, "
                f"Bonus ${o['annual_bonus']:,.0f}/yr, Equity ${o['equity_total']:,}/4yr, "
                f"Benefits ~${o['benefits']:,}/yr, Growth rating {o['growth']}/10\n"
            )
        comparison_prompt += (
            "\nProvide:\n"
            "1. **Winner by Pure Compensation** - which offer pays the most over 4 years?\n"
            "2. **Winner by Career Growth** - which is best for long-term career trajectory?\n"
            "3. **Winner Overall** - your balanced recommendation and why.\n"
            "4. **Negotiation Strategy** - which offer has the most room to negotiate up, and how?\n"
            "5. **Key Trade-offs** - what you gain/lose with each choice.\n"
        )
        with st.spinner("Generating AI comparison analysis..."):
            analysis = chat(SYSTEM_BASE, comparison_prompt)
        st.markdown(analysis)

# ---------------------------------------------------------------------------
# Footer
# ---------------------------------------------------------------------------
st.divider()
st.caption(
    "AI Salary Negotiation Coach | Built for Jaswanthi | "
    "Data is AI-generated and should be verified with sources like levels.fyi, Glassdoor, and Blind."
)
