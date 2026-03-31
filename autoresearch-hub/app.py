"""
AI AutoResearch Hub
Inspired by Karpathy's autoresearch pattern + awesome-llm-apps.

Three autonomous research modes:
1. Job Market Intelligence - Research companies, roles, and interview prep
2. AI/ML Learning Research - Deep-dive into any AI/ML topic with study materials
3. SaaS Idea Validator - Research and validate startup ideas

The Karpathy Loop applied: each research cycle iteratively improves results,
keeps improvements, discards regressions, and logs everything.
"""

import streamlit as st
import json
import os
import sys
import time
from datetime import datetime
from pathlib import Path

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from shared_theme import inject_theme, app_header, stat_card, badge
from research_engine import AutoResearchEngine

# --- Page Config ---
st.set_page_config(
    page_title="AutoResearch Hub",
    page_icon="?",
    layout="wide",
    initial_sidebar_state="expanded",
)

inject_theme()

# --- Paths ---
HISTORY_DIR = Path(__file__).parent / "research_history"
OUTPUT_DIR = Path(__file__).parent / "research_outputs"
HISTORY_DIR.mkdir(exist_ok=True)
OUTPUT_DIR.mkdir(exist_ok=True)


def load_research_history():
    """Load all past research sessions."""
    history = []
    for f in sorted(HISTORY_DIR.glob("*.json"), reverse=True):
        try:
            with open(f) as fh:
                history.append(json.load(fh))
        except Exception:
            pass
    return history


def save_research(mode, query, result, metadata=None):
    """Save a research result to history."""
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    entry = {
        "timestamp": datetime.now().isoformat(),
        "mode": mode,
        "query": query,
        "result": result,
        "metadata": metadata or {},
    }
    filename = f"{timestamp}_{mode.lower().replace(' ', '_')}.json"
    with open(HISTORY_DIR / filename, "w") as f:
        json.dump(entry, f, indent=2)
    return entry


def export_to_markdown(result, query, mode):
    """Export research result to a markdown file."""
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"{timestamp}_{mode.lower().replace(' ', '_')}.md"
    filepath = OUTPUT_DIR / filename
    content = f"# AutoResearch: {mode}\n"
    content += f"**Query:** {query}\n"
    content += f"**Date:** {datetime.now().strftime('%Y-%m-%d %H:%M')}\n\n"
    content += "---\n\n"
    content += result
    with open(filepath, "w") as f:
        f.write(content)
    return filepath


# --- Sidebar ---
with st.sidebar:
    st.markdown("### Settings")

    api_key = st.text_input(
        "OpenRouter API Key",
        type="password",
        help="Your OpenRouter API key (openrouter.ai)",
    )

    if api_key:
        st.success("API key set")
    else:
        st.info("Enter your OpenRouter API key to start researching")

    st.markdown("---")

    st.markdown("### Research Depth")
    research_depth = st.select_slider(
        "How deep should the research go?",
        options=["Quick (1 cycle)", "Standard (3 cycles)", "Deep (5 cycles)", "Exhaustive (10 cycles)"],
        value="Standard (3 cycles)",
    )
    depth_map = {
        "Quick (1 cycle)": 1,
        "Standard (3 cycles)": 3,
        "Deep (5 cycles)": 5,
        "Exhaustive (10 cycles)": 10,
    }
    num_cycles = depth_map[research_depth]

    st.markdown("---")

    st.markdown("### Model")
    model = st.selectbox(
        "LLM Model",
        ["anthropic/claude-sonnet-4.6", "anthropic/claude-opus-4.6", "openai/gpt-5.4", "openai/gpt-5.4-mini", "google/gemini-3-flash-preview"],
        index=0,
    )

    st.markdown("---")
    st.markdown("### Research Stats")
    history = load_research_history()
    st.metric("Total Research Sessions", len(history))
    if history:
        modes = [h["mode"] for h in history]
        for m in set(modes):
            st.metric(f"{m}", modes.count(m))

    st.markdown("---")
    st.markdown(
        "*Inspired by [Karpathy's autoresearch](https://github.com/karpathy/autoresearch) "
        "and [awesome-llm-apps](https://github.com/Shubhamsaboo/awesome-llm-apps)*"
    )

# --- Main Content ---
app_header("AutoResearch Hub", "Autonomous AI research loops for job hunting, learning, and SaaS ideas")

# --- Tabs ---
tab1, tab2, tab3, tab4 = st.tabs([
    "Job Market Intel",
    "AI/ML Learning Research",
    "SaaS Idea Validator",
    "Research History",
])

# ============================
# TAB 1: Job Market Intelligence
# ============================
with tab1:
    st.markdown("## Job Market Intelligence")
    st.markdown(
        "Auto-research companies, roles, and interview prep. "
        "Enter a company name, job title, or specific question."
    )

    col1, col2 = st.columns([2, 1])
    with col1:
        job_query = st.text_area(
            "What do you want to research?",
            placeholder="Examples:\n"
            "- 'AI/ML Engineer roles at Anthropic - what do they look for?'\n"
            "- 'Compare ML Engineer roles at Google vs Amazon vs Meta'\n"
            "- 'What are the top AI startups hiring in Houston?'\n"
            "- 'Interview prep for Capital One AI Engineer role'\n"
            "- 'Salary trends for entry-level AI/ML engineers in 2026'",
            height=120,
            key="job_query",
        )
    with col2:
        job_focus = st.selectbox(
            "Research Focus",
            [
                "Company Deep Dive",
                "Role Analysis",
                "Interview Prep",
                "Salary & Market Trends",
                "Skills Gap Analysis",
                "General Research",
            ],
            key="job_focus",
        )
        include_resume_tips = st.checkbox("Include resume optimization tips", value=True)
        include_interview_qs = st.checkbox("Include likely interview questions", value=True)

    if st.button("Start Job Research", type="primary", key="job_btn"):
        if not api_key:
            st.error("Please enter your OpenRouter API key in the sidebar.")
        elif not job_query.strip():
            st.error("Please enter a research query.")
        else:
            engine = AutoResearchEngine(api_key=api_key, model=model)

            system_context = (
                "You are an expert AI/ML job market researcher. The user is Jaswanthi (Jashu), "
                "a recent UH Masters graduate seeking AI/ML Engineer, Data Scientist, and Forward Deployed Engineer roles. "
                "She has experience with Python, PyTorch, TensorFlow, RAG systems, LLM apps, Google ADK, "
                "Streamlit, web development, and is actively upskilling in deep learning and transformers. "
                "She has applied to companies like Anthropic, Google, Amazon, Salesforce, Capital One, Palantir, etc."
            )

            extra_instructions = []
            if include_resume_tips:
                extra_instructions.append(
                    "Include specific resume optimization tips for this role/company."
                )
            if include_interview_qs:
                extra_instructions.append(
                    "Include 5-10 likely technical and behavioral interview questions."
                )

            research_prompt = (
                f"Research Focus: {job_focus}\n\n"
                f"Query: {job_query}\n\n"
                f"{'Additional: ' + ' '.join(extra_instructions) if extra_instructions else ''}\n\n"
                "Provide a comprehensive, actionable research report. Include specific details, "
                "not generic advice. Structure with clear headers and bullet points."
            )

            with st.status(f"Researching... (0/{num_cycles} cycles)", expanded=True) as status:
                result = engine.research_loop(
                    query=research_prompt,
                    system_context=system_context,
                    num_cycles=num_cycles,
                    status_callback=lambda msg: status.update(label=msg),
                    log_callback=lambda msg: st.write(msg),
                )
                status.update(label="Research complete!", state="complete")

            st.markdown("---")
            st.markdown("### Research Report")
            st.markdown(result)

            save_research("Job Market Intel", job_query, result, {"focus": job_focus})

            col_a, col_b = st.columns(2)
            with col_a:
                filepath = export_to_markdown(result, job_query, "job_research")
                st.success(f"Saved to: {filepath.name}")
            with col_b:
                st.download_button(
                    "Download Report",
                    result,
                    file_name=f"job_research_{datetime.now().strftime('%Y%m%d')}.md",
                    mime="text/markdown",
                )


# ============================
# TAB 2: AI/ML Learning Research
# ============================
with tab2:
    st.markdown("## AI/ML Learning Research")
    st.markdown(
        "Deep-dive into any AI/ML topic. Get explanations, code examples, "
        "paper summaries, and practice problems."
    )

    col1, col2 = st.columns([2, 1])
    with col1:
        learn_query = st.text_area(
            "What topic do you want to research?",
            placeholder="Examples:\n"
            "- 'Explain attention mechanisms and transformers from scratch'\n"
            "- 'How does RLHF work? Include math and code'\n"
            "- 'Compare RAG architectures: naive vs agentic vs corrective'\n"
            "- 'Latest advances in efficient fine-tuning (LoRA, QLoRA)'\n"
            "- 'Build a minimal GPT from scratch - step by step'",
            height=120,
            key="learn_query",
        )
    with col2:
        learn_style = st.selectbox(
            "Learning Style",
            [
                "Concept Deep Dive (theory + math)",
                "Code-First (implementation focused)",
                "Paper Summary (research papers)",
                "Interview Prep (explain like interviewer)",
                "Tutorial (step-by-step guide)",
                "Comparison (compare approaches)",
            ],
            key="learn_style",
        )
        include_code = st.checkbox("Include code examples", value=True, key="learn_code")
        include_practice = st.checkbox("Include practice problems", value=True, key="learn_practice")
        include_papers = st.checkbox("Reference key papers", value=True, key="learn_papers")

    if st.button("Start Learning Research", type="primary", key="learn_btn"):
        if not api_key:
            st.error("Please enter your OpenRouter API key in the sidebar.")
        elif not learn_query.strip():
            st.error("Please enter a topic.")
        else:
            engine = AutoResearchEngine(api_key=api_key, model=model)

            system_context = (
                "You are a world-class AI/ML educator and researcher. The user is Jashu, "
                "currently in Week 1-2 of an upskilling plan covering neural network foundations. "
                "She knows Python well, has built RAG systems and LLM apps, and is preparing for "
                "AI/ML Engineer interviews at top companies. She learns best with concrete code "
                "examples alongside theory. She uses PyTorch."
            )

            extras = []
            if include_code:
                extras.append("Include complete, runnable PyTorch code examples.")
            if include_practice:
                extras.append(
                    "Include 3-5 practice problems with solutions (mix of conceptual and coding)."
                )
            if include_papers:
                extras.append(
                    "Reference the key academic papers (title, authors, year, key contribution)."
                )

            research_prompt = (
                f"Learning Style: {learn_style}\n\n"
                f"Topic: {learn_query}\n\n"
                f"{'Additional: ' + ' '.join(extras) if extras else ''}\n\n"
                "Create a comprehensive study guide. Use clear explanations with increasing depth. "
                "Include diagrams described in text, intuitive analogies, and real-world applications. "
                "Structure with clear progressive headers."
            )

            with st.status(f"Researching... (0/{num_cycles} cycles)", expanded=True) as status:
                result = engine.research_loop(
                    query=research_prompt,
                    system_context=system_context,
                    num_cycles=num_cycles,
                    status_callback=lambda msg: status.update(label=msg),
                    log_callback=lambda msg: st.write(msg),
                )
                status.update(label="Research complete!", state="complete")

            st.markdown("---")
            st.markdown("### Study Guide")
            st.markdown(result)

            save_research("Learning Research", learn_query, result, {"style": learn_style})

            col_a, col_b = st.columns(2)
            with col_a:
                filepath = export_to_markdown(result, learn_query, "learning_research")
                st.success(f"Saved to: {filepath.name}")
            with col_b:
                st.download_button(
                    "Download Study Guide",
                    result,
                    file_name=f"study_guide_{datetime.now().strftime('%Y%m%d')}.md",
                    mime="text/markdown",
                )


# ============================
# TAB 3: SaaS Idea Validator
# ============================
with tab3:
    st.markdown("## SaaS Idea Validator")
    st.markdown(
        "Research and validate your SaaS/startup ideas. "
        "Get market analysis, competitor research, and feasibility assessment."
    )

    col1, col2 = st.columns([2, 1])
    with col1:
        saas_query = st.text_area(
            "Describe your SaaS idea",
            placeholder="Examples:\n"
            "- 'AI-powered resume tailor that auto-customizes for each job posting'\n"
            "- 'RAG-as-a-Service platform for small businesses'\n"
            "- 'AI interview coach that simulates technical interviews'\n"
            "- 'Automated code review tool using multiple AI agents'\n"
            "- 'AI-powered job matching platform for ML engineers'",
            height=120,
            key="saas_query",
        )
    with col2:
        saas_focus = st.selectbox(
            "Validation Focus",
            [
                "Full Validation (all aspects)",
                "Market Size & Opportunity",
                "Competitor Analysis",
                "Technical Feasibility",
                "Go-to-Market Strategy",
                "Revenue Model Analysis",
            ],
            key="saas_focus",
        )
        include_mvp = st.checkbox("Include MVP feature spec", value=True, key="saas_mvp")
        include_tech_stack = st.checkbox("Suggest tech stack", value=True, key="saas_tech")
        include_pricing = st.checkbox("Include pricing strategy", value=True, key="saas_pricing")

    if st.button("Validate Idea", type="primary", key="saas_btn"):
        if not api_key:
            st.error("Please enter your OpenRouter API key in the sidebar.")
        elif not saas_query.strip():
            st.error("Please describe your SaaS idea.")
        else:
            engine = AutoResearchEngine(api_key=api_key, model=model)

            system_context = (
                "You are an expert startup advisor and market researcher with deep knowledge of "
                "AI/ML SaaS products. The user is a technical AI/ML engineer who can build the product "
                "herself. She needs honest, data-driven validation - not hype. Focus on realistic "
                "market assessment, specific competitors (with URLs and pricing), and actionable next steps."
            )

            extras = []
            if include_mvp:
                extras.append(
                    "Include a detailed MVP feature specification with priority tiers (P0/P1/P2)."
                )
            if include_tech_stack:
                extras.append(
                    "Suggest a specific tech stack with justifications (consider: Python, "
                    "Streamlit/Next.js, FastAPI, cloud providers)."
                )
            if include_pricing:
                extras.append(
                    "Include a pricing strategy with specific price points and competitor benchmarks."
                )

            research_prompt = (
                f"Validation Focus: {saas_focus}\n\n"
                f"SaaS Idea: {saas_query}\n\n"
                f"{'Additional: ' + ' '.join(extras) if extras else ''}\n\n"
                "Provide a thorough, honest validation report. Include specific competitor names, "
                "market data, and realistic assessments. Structure as a proper business analysis."
            )

            with st.status(f"Validating... (0/{num_cycles} cycles)", expanded=True) as status:
                result = engine.research_loop(
                    query=research_prompt,
                    system_context=system_context,
                    num_cycles=num_cycles,
                    status_callback=lambda msg: status.update(label=msg),
                    log_callback=lambda msg: st.write(msg),
                )
                status.update(label="Validation complete!", state="complete")

            st.markdown("---")
            st.markdown("### Validation Report")
            st.markdown(result)

            save_research("SaaS Validation", saas_query, result, {"focus": saas_focus})

            col_a, col_b = st.columns(2)
            with col_a:
                filepath = export_to_markdown(result, saas_query, "saas_validation")
                st.success(f"Saved to: {filepath.name}")
            with col_b:
                st.download_button(
                    "Download Validation Report",
                    result,
                    file_name=f"saas_validation_{datetime.now().strftime('%Y%m%d')}.md",
                    mime="text/markdown",
                )


# ============================
# TAB 4: Research History
# ============================
with tab4:
    st.markdown("## Research History")

    history = load_research_history()

    if not history:
        st.info("No research sessions yet. Start your first research above!")
    else:
        # Filters
        col1, col2 = st.columns([1, 1])
        with col1:
            mode_filter = st.multiselect(
                "Filter by mode",
                options=list(set(h["mode"] for h in history)),
                default=list(set(h["mode"] for h in history)),
            )
        with col2:
            st.metric("Total Sessions", len(history))

        filtered = [h for h in history if h["mode"] in mode_filter]

        for i, entry in enumerate(filtered):
            ts = datetime.fromisoformat(entry["timestamp"]).strftime("%Y-%m-%d %H:%M")
            with st.expander(f"[{ts}] {entry['mode']} - {entry['query'][:80]}...", expanded=False):
                st.markdown(f"**Mode:** {entry['mode']}")
                st.markdown(f"**Query:** {entry['query']}")
                if entry.get("metadata"):
                    st.json(entry["metadata"])
                st.markdown("---")
                st.markdown(entry["result"])

                st.download_button(
                    "Download",
                    entry["result"],
                    file_name=f"research_{i}_{entry['mode'].lower().replace(' ', '_')}.md",
                    mime="text/markdown",
                    key=f"dl_{i}",
                )
