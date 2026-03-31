"""
Multi-Agent Company Research Team
----------------------------------
A Streamlit app where specialized AI agents research a company from different
angles and produce a unified pre-interview briefing document.

Agents: Culture Scout, Tech Stack Analyst, Interview Intel,
        News & Strategy, and a Team Coordinator that synthesizes everything.
"""

import streamlit as st
import os
import sys
import datetime
import pathlib
from openai import OpenAI

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from shared_theme import inject_theme, app_header, stat_card, badge

# ---------------------------------------------------------------------------
# Page config & custom CSS
# ---------------------------------------------------------------------------
st.set_page_config(
    page_title="Company Research Team",
    page_icon="🔍",
    layout="wide",
    initial_sidebar_state="expanded",
)

inject_theme()

# ---------------------------------------------------------------------------
# Target companies
# ---------------------------------------------------------------------------
TARGET_COMPANIES = [
    "Google", "Amazon", "Meta", "Anthropic", "Salesforce",
    "Capital One", "Palantir", "Apple", "Microsoft", "Netflix",
    "OpenAI", "Scale AI", "Databricks", "Tesla", "NVIDIA",
]

# ---------------------------------------------------------------------------
# Agent system prompts
# ---------------------------------------------------------------------------
USER_CONTEXT = (
    "The researcher is Jaswanthi, an AI/ML engineer who recently graduated "
    "with a Master's degree from the University of Houston. Tailor insights "
    "to be relevant for someone with her background."
)


def _system_prompt_culture(company: str, role: str) -> str:
    return f"""You are the **Culture Scout Agent** on a multi-agent company research team.

Your mission: produce a thorough, well-structured research briefing about the
*culture, values, and people experience* at **{company}**{f' (for a {role} role)' if role else ''}.

Cover these areas with specific, concrete details:
1. Core values and mission statement
2. Work-life balance reputation (cite specifics)
3. DEI initiatives and employee resource groups
4. Management style and org structure tendencies
5. Employee sentiment highlights (Glassdoor/Blind-style insights)
6. Unique cultural rituals, perks, or traditions
7. Red flags or common criticisms

{USER_CONTEXT}

Format with markdown headers and bullet points. Be factual; note when
something is anecdotal vs widely reported. Keep it to ~400-500 words."""


def _system_prompt_tech(company: str, role: str) -> str:
    return f"""You are the **Tech Stack Analyst Agent** on a multi-agent company research team.

Your mission: produce a thorough research briefing about the *technology,
engineering culture, and technical decisions* at **{company}**{f' (for a {role} role)' if role else ''}.

Cover:
1. Primary tech stack and languages used
2. Notable open-source projects and contributions
3. Engineering blog highlights and technical philosophy
4. Infrastructure and cloud choices
5. AI/ML tools, frameworks, and research focus areas
6. Developer experience and internal tooling reputation
7. Technical interview expectations tied to their stack

{USER_CONTEXT}

Format with markdown headers and bullet points. ~400-500 words."""


def _system_prompt_interview(company: str, role: str) -> str:
    return f"""You are the **Interview Intel Agent** on a multi-agent company research team.

Your mission: produce a thorough briefing about the *interview process,
questions, and preparation tips* at **{company}**{f' (for a {role} role)' if role else ''}.

Cover:
1. Interview stages and timeline
2. Types of questions (coding, system design, behavioral, ML-specific)
3. Commonly reported questions or themes
4. Difficulty level and pass rates (if known)
5. Tips from past candidates
6. What interviewers value most
7. Common mistakes to avoid

{USER_CONTEXT}

Format with markdown headers and bullet points. ~400-500 words."""


def _system_prompt_news(company: str, role: str) -> str:
    return f"""You are the **News & Strategy Agent** on a multi-agent company research team.

Your mission: produce a thorough briefing about *recent news, strategy,
market position, and business direction* at **{company}**{f' (for a {role} role)' if role else ''}.

Cover:
1. Latest funding, earnings, or valuation news
2. Recent product launches or major announcements
3. Strategic direction and growth areas
4. Competitive landscape and positioning
5. Leadership changes or notable hires
6. Industry analyst sentiment
7. Potential challenges or headwinds

{USER_CONTEXT}

Format with markdown headers and bullet points. ~400-500 words."""


def _system_prompt_coordinator(company: str, role: str) -> str:
    return f"""You are the **Team Coordinator Agent**. You have received research from
four specialist agents about **{company}**{f' (for a {role} role)' if role else ''}.

Your job is to synthesize their outputs into THREE sections. Output ONLY the
content described below, nothing else.

---

**SECTION 1 - KEY HIGHLIGHTS**
Write 5-7 bullet points capturing THE most important things Jaswanthi
absolutely must know before her interview. These should be the highest-signal
insights across all agent reports.

**SECTION 2 - TALKING POINTS**
Write 5-6 specific, impressive things Jaswanthi can mention during the
interview to show she did deep homework. Each should reference something
concrete (a project, value, technical decision, recent news) and suggest
how she can tie it to her AI/ML background.

**SECTION 3 - QUESTIONS TO ASK THEM**
Write 5-6 thoughtful, intelligent questions Jaswanthi can ask her
interviewers. These should NOT be generic; they should reference real
specifics about {company} and demonstrate genuine research.

{USER_CONTEXT}

Use markdown formatting. Label each section with a ## header."""


# ---------------------------------------------------------------------------
# Agent runner
# ---------------------------------------------------------------------------
def run_agent(client: OpenAI, system_prompt: str, user_message: str, model: str) -> str:
    """Call OpenAI chat completion for a single agent."""
    response = client.chat.completions.create(
        model=model,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_message},
        ],
        temperature=0.7,
        max_tokens=1500,
    )
    return response.choices[0].message.content


# ---------------------------------------------------------------------------
# Sidebar
# ---------------------------------------------------------------------------
with st.sidebar:
    st.markdown("### Settings")
    api_key = st.text_input(
        "OpenRouter API Key",
        type="password",
        placeholder="sk-...",
        help="Your OpenRouter API key (openrouter.ai)",
    )
    model_choice = st.selectbox(
        "Model",
        ["anthropic/claude-sonnet-4.6", "anthropic/claude-opus-4.6", "openai/gpt-5.4", "openai/gpt-5.4-mini", "google/gemini-3-flash-preview"],
        index=0,
    )
    st.divider()
    st.markdown("### About")
    st.markdown(
        "**Multi-Agent Company Research Team**\n\n"
        "Five specialized AI agents collaborate to build a comprehensive "
        "pre-interview briefing.\n\n"
        "Built for **Jaswanthi** -- AI/ML Engineer, UH Masters grad."
    )
    st.markdown(
        '<p style="color:#6b7280;font-size:0.8rem;margin-top:2rem;">'
        "Inspired by multi-agent patterns in awesome-llm-apps</p>",
        unsafe_allow_html=True,
    )

# ---------------------------------------------------------------------------
# Main header
# ---------------------------------------------------------------------------
app_header("Company Research Team", "Five AI agents research your target company before the interview", "job")

# ---------------------------------------------------------------------------
# Input row
# ---------------------------------------------------------------------------
col_company, col_role, col_btn = st.columns([2, 2, 1])

with col_company:
    company_options = ["-- Type a custom company --"] + TARGET_COMPANIES
    selected = st.selectbox("Target Company", company_options)
    if selected == "-- Type a custom company --":
        company_name = st.text_input("Company name", placeholder="e.g. Stripe")
    else:
        company_name = selected

with col_role:
    role_input = st.text_input(
        "Role (optional)",
        placeholder="e.g. ML Engineer, SDE II, Data Scientist",
    )

with col_btn:
    st.markdown("<br>", unsafe_allow_html=True)
    run_research = st.button("Run Research", type="primary", use_container_width=True)

# ---------------------------------------------------------------------------
# Agent definitions (label, emoji, badge class, prompt builder)
# ---------------------------------------------------------------------------
AGENTS = [
    ("Culture Scout", "badge-culture", _system_prompt_culture),
    ("Tech Stack Analyst", "badge-tech", _system_prompt_tech),
    ("Interview Intel", "badge-interview", _system_prompt_interview),
    ("News & Strategy", "badge-news", _system_prompt_news),
]

AGENT_ICONS = {
    "Culture Scout": ":violet[Culture Scout]",
    "Tech Stack Analyst": ":blue[Tech Stack Analyst]",
    "Interview Intel": ":orange[Interview Intel]",
    "News & Strategy": ":green[News & Strategy]",
}

# ---------------------------------------------------------------------------
# Research execution
# ---------------------------------------------------------------------------
if run_research:
    # Validation
    if not api_key:
        st.error("Please enter your OpenRouter API key in the sidebar.")
        st.stop()
    if not company_name:
        st.error("Please select or type a company name.")
        st.stop()

    client = OpenAI(api_key=api_key, base_url="https://openrouter.ai/api/v1")
    role_str = role_input.strip() if role_input else ""
    user_msg = (
        f"Research {company_name}"
        + (f" for a {role_str} role." if role_str else ".")
        + " Provide your specialist analysis."
    )

    agent_results: dict[str, str] = {}

    # ---- Run each specialist agent sequentially ----
    for agent_name, badge_cls, prompt_fn in AGENTS:
        with st.status(f"Agent: {agent_name} is researching...", expanded=True) as status:
            st.write(f"Querying AI as **{agent_name}**...")
            try:
                result = run_agent(
                    client,
                    prompt_fn(company_name, role_str),
                    user_msg,
                    model_choice,
                )
                agent_results[agent_name] = result
                status.update(
                    label=f"Agent: {agent_name} -- complete",
                    state="complete",
                    expanded=False,
                )
            except Exception as exc:
                agent_results[agent_name] = f"*Error: {exc}*"
                status.update(
                    label=f"Agent: {agent_name} -- error",
                    state="error",
                    expanded=False,
                )

    # ---- Run coordinator ----
    with st.status("Team Coordinator is synthesizing the briefing...", expanded=True) as status:
        st.write("Combining all agent research into a unified briefing...")
        combined_input = "\n\n---\n\n".join(
            f"## {name} Report\n\n{text}" for name, text in agent_results.items()
        )
        try:
            coordinator_output = run_agent(
                client,
                _system_prompt_coordinator(company_name, role_str),
                combined_input,
                model_choice,
            )
            status.update(
                label="Team Coordinator -- briefing ready",
                state="complete",
                expanded=False,
            )
        except Exception as exc:
            coordinator_output = f"*Error: {exc}*"
            status.update(
                label="Team Coordinator -- error",
                state="error",
                expanded=False,
            )

    # ---- Store results in session state ----
    st.session_state["company"] = company_name
    st.session_state["role"] = role_str
    st.session_state["agent_results"] = agent_results
    st.session_state["coordinator"] = coordinator_output

# ---------------------------------------------------------------------------
# Display results (persisted in session state)
# ---------------------------------------------------------------------------
if "agent_results" in st.session_state:
    company_name = st.session_state["company"]
    role_str = st.session_state["role"]
    agent_results = st.session_state["agent_results"]
    coordinator_output = st.session_state["coordinator"]

    st.divider()
    st.markdown(
        f"## Briefing: **{company_name}**"
        + (f"  --  _{role_str}_" if role_str else "")
    )

    # ---- Parse coordinator output into three sections ----
    highlights_text = ""
    talking_text = ""
    questions_text = ""

    sections = coordinator_output.split("##")
    for sec in sections:
        lower = sec.lower()
        if "highlight" in lower or "key" in lower and "highlight" in lower:
            highlights_text = sec.split("\n", 1)[-1].strip() if "\n" in sec else sec.strip()
        elif "talking" in lower:
            talking_text = sec.split("\n", 1)[-1].strip() if "\n" in sec else sec.strip()
        elif "question" in lower:
            questions_text = sec.split("\n", 1)[-1].strip() if "\n" in sec else sec.strip()

    # Fallback: if parsing didn't work, show the whole thing in highlights
    if not highlights_text and not talking_text and not questions_text:
        highlights_text = coordinator_output

    # ---- Key Highlights ----
    st.markdown(
        f'<div class="highlights-box"><h2>Key Highlights</h2>\n\n{""}</div>',
        unsafe_allow_html=True,
    )
    st.markdown(highlights_text)

    # ---- Talking Points ----
    st.markdown(
        '<div class="tp-box"><h2>Talking Points</h2></div>',
        unsafe_allow_html=True,
    )
    st.markdown(talking_text)

    # ---- Questions to Ask ----
    st.markdown(
        '<div class="qa-box"><h2>Questions to Ask Them</h2></div>',
        unsafe_allow_html=True,
    )
    st.markdown(questions_text)

    # ---- Individual Agent Reports ----
    st.divider()
    st.markdown("### Individual Agent Reports")

    badge_map = {
        "Culture Scout": "badge-culture",
        "Tech Stack Analyst": "badge-tech",
        "Interview Intel": "badge-interview",
        "News & Strategy": "badge-news",
    }
    icon_map = {
        "Culture Scout": "🏢",
        "Tech Stack Analyst": "⚙️",
        "Interview Intel": "🎯",
        "News & Strategy": "📰",
    }

    for agent_name, report in agent_results.items():
        icon = icon_map.get(agent_name, "📋")
        with st.expander(f"{icon}  {agent_name}", expanded=False):
            st.markdown(report)

    # ---- Build full markdown for export ----
    now_str = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
    full_md = (
        f"# Company Research Briefing: {company_name}\n"
        + (f"**Role:** {role_str}\n" if role_str else "")
        + f"**Generated:** {now_str}\n\n"
        + "---\n\n"
        + "## Key Highlights\n\n" + highlights_text + "\n\n"
        + "## Talking Points\n\n" + talking_text + "\n\n"
        + "## Questions to Ask Them\n\n" + questions_text + "\n\n"
        + "---\n\n"
    )
    for agent_name, report in agent_results.items():
        full_md += f"## {agent_name} Report\n\n{report}\n\n---\n\n"

    full_md += (
        "\n\n*Generated by Multi-Agent Company Research Team -- "
        "built for Jaswanthi, AI/ML Engineer*\n"
    )

    # ---- Export buttons ----
    st.divider()
    col_dl, col_save = st.columns(2)

    with col_dl:
        st.download_button(
            label="Download as Markdown",
            data=full_md,
            file_name=f"{company_name.lower().replace(' ', '_')}_briefing.md",
            mime="text/markdown",
            use_container_width=True,
        )

    with col_save:
        if st.button("Save to briefings/ folder", use_container_width=True):
            briefings_dir = pathlib.Path(__file__).parent / "briefings"
            briefings_dir.mkdir(exist_ok=True)
            safe_name = company_name.lower().replace(" ", "_")
            date_str = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
            filepath = briefings_dir / f"{safe_name}_{date_str}.md"
            filepath.write_text(full_md, encoding="utf-8")
            st.success(f"Saved to `{filepath}`")

# ---------------------------------------------------------------------------
# Footer
# ---------------------------------------------------------------------------
st.markdown("---")
st.markdown(
    '<p style="text-align:center;color:#6b7280;font-size:0.82rem;">'
    "Multi-Agent Company Research Team &nbsp;|&nbsp; "
    "Built for Jaswanthi &nbsp;|&nbsp; "
    "Powered by OpenRouter"
    "</p>",
    unsafe_allow_html=True,
)
