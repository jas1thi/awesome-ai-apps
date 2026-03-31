"""
AI Deep Research Agent
======================
A two-stage research pipeline that produces comprehensive, well-sourced reports
on ANY topic using a Research Agent + Writer Agent architecture.

Inspired by awesome-llm-apps.
"""

import sys
import streamlit as st
import openai
import json
import os
import time
import hashlib
from datetime import datetime
from pathlib import Path

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from shared_theme import inject_theme, app_header

# ---------------------------------------------------------------------------
# Constants & Configuration
# ---------------------------------------------------------------------------

RESEARCH_DEPTHS = {
    "Quick (3 sub-questions)": 3,
    "Standard (5 sub-questions)": 5,
    "Deep (8 sub-questions)": 8,
    "Exhaustive (12 sub-questions)": 12,
}

OUTPUT_FORMATS = {
    "Executive Brief": {
        "description": "Concise 1-2 page summary with key takeaways",
        "instruction": (
            "Write a concise executive brief (1-2 pages). Lead with an executive summary "
            "of 3-5 bullet points, then provide a short analysis section, and close with "
            "clear recommendations. Keep language direct and business-friendly."
        ),
    },
    "Full Report": {
        "description": "Comprehensive 5-10 page report with all details",
        "instruction": (
            "Write a comprehensive research report (5-10 pages). Include: Executive Summary, "
            "Introduction & Background, Detailed Findings (one section per sub-topic), "
            "Cross-cutting Analysis, Key Implications, Conclusions, and Recommendations. "
            "Use headers, bullet points, and tables where appropriate."
        ),
    },
    "Academic Style": {
        "description": "Structured with citations and formal tone",
        "instruction": (
            "Write an academic-style research paper. Include: Abstract, Introduction, "
            "Literature Review / Background, Methodology note, Findings organized by theme, "
            "Discussion, Limitations, Conclusion, and a References section. Use formal "
            "academic tone and cite sources in APA-like format where possible."
        ),
    },
    "Business Analysis": {
        "description": "Market-focused with competitive & strategic lens",
        "instruction": (
            "Write a business analysis report. Include: Executive Summary, Market Overview, "
            "Competitive Landscape, SWOT or similar framework analysis, Key Trends & Drivers, "
            "Opportunities & Risks, Strategic Recommendations, and an Appendix of data points. "
            "Use tables and bullet points liberally."
        ),
    },
}

MODEL_OPTIONS = [
    "anthropic/claude-sonnet-4.6",
    "anthropic/claude-opus-4.6",
    "openai/gpt-5.4",
    "openai/gpt-5.4-mini",
    "google/gemini-3-flash-preview",
]

HISTORY_DIR = Path("research_history")

CONFIDENCE_LABELS = {
    "high": "HIGH",
    "medium": "MEDIUM",
    "low": "LOW",
}

# ---------------------------------------------------------------------------
# Page configuration
# ---------------------------------------------------------------------------

st.set_page_config(
    page_title="AI Deep Research Agent",
    page_icon="🔬",
    layout="wide",
    initial_sidebar_state="expanded",
)

inject_theme()
app_header("AI Deep Research", "Two-agent pipeline for comprehensive research on any topic")

# ---------------------------------------------------------------------------
# Confidence badge CSS (app-specific, not in shared theme)
# ---------------------------------------------------------------------------

st.markdown(
    """
    <style>
    .confidence-high {
        background-color: #1B5E20;
        color: #A5D6A7;
        padding: 2px 8px;
        border-radius: 4px;
        font-size: 0.75em;
        font-weight: 600;
    }
    .confidence-medium {
        background-color: #E65100;
        color: #FFCC80;
        padding: 2px 8px;
        border-radius: 4px;
        font-size: 0.75em;
        font-weight: 600;
    }
    .confidence-low {
        background-color: #B71C1C;
        color: #EF9A9A;
        padding: 2px 8px;
        border-radius: 4px;
        font-size: 0.75em;
        font-weight: 600;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


# ---------------------------------------------------------------------------
# Helper utilities
# ---------------------------------------------------------------------------


def get_openai_client(api_key: str) -> openai.OpenAI:
    """Return an OpenAI client configured with the given API key."""
    return openai.OpenAI(api_key=api_key, base_url="https://openrouter.ai/api/v1")


def ensure_history_dir() -> Path:
    """Create the research_history directory if it does not exist."""
    HISTORY_DIR.mkdir(parents=True, exist_ok=True)
    return HISTORY_DIR


def save_research(topic: str, report: str, metadata: dict) -> str:
    """Persist a completed research report to disk as JSON."""
    ensure_history_dir()
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    slug = hashlib.md5(topic.encode()).hexdigest()[:8]
    filename = f"{timestamp}_{slug}.json"
    filepath = HISTORY_DIR / filename
    payload = {
        "topic": topic,
        "timestamp": datetime.now().isoformat(),
        "report": report,
        **metadata,
    }
    filepath.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    return str(filepath)


def load_research_history() -> list[dict]:
    """Load all saved research files, newest first."""
    ensure_history_dir()
    files = sorted(HISTORY_DIR.glob("*.json"), reverse=True)
    history = []
    for f in files:
        try:
            data = json.loads(f.read_text(encoding="utf-8"))
            data["_filename"] = f.name
            history.append(data)
        except Exception:
            continue
    return history


def confidence_badge(level: str) -> str:
    """Return an HTML badge for a confidence level."""
    css_class = f"confidence-{level}"
    label = CONFIDENCE_LABELS.get(level, level.upper())
    return f'<span class="{css_class}">{label}</span>'


def call_llm(client: openai.OpenAI, model: str, system: str, user: str, temperature: float = 0.7) -> str:
    """Make a chat completion call and return the assistant message text."""
    response = client.chat.completions.create(
        model=model,
        messages=[
            {"role": "system", "content": system},
            {"role": "user", "content": user},
        ],
        temperature=temperature,
    )
    return response.choices[0].message.content


# ---------------------------------------------------------------------------
# Agent 1: Research Agent
# ---------------------------------------------------------------------------


def generate_research_plan(client: openai.OpenAI, model: str, topic: str, depth: int, focus_areas: str) -> list[str]:
    """
    Generate a list of sub-questions to investigate for the given topic.
    Returns a Python list of strings.
    """
    system_prompt = (
        "You are a senior research strategist. Your job is to break a research topic "
        "into focused sub-questions that, when answered together, will provide a "
        "comprehensive understanding of the topic. Each sub-question should target a "
        "distinct angle or dimension."
    )
    user_prompt = (
        f"Research Topic: {topic}\n\n"
        f"{'Focus Areas: ' + focus_areas + chr(10) + chr(10) if focus_areas else ''}"
        f"Generate exactly {depth} sub-questions to investigate. "
        "Return ONLY a valid JSON array of strings, nothing else. Example:\n"
        '["What is the current market size for X?", "Who are the key players?"]'
    )
    raw = call_llm(client, model, system_prompt, user_prompt, temperature=0.5)

    # Robustly parse the JSON array
    raw = raw.strip()
    if raw.startswith("```"):
        raw = raw.split("\n", 1)[-1]
        if raw.endswith("```"):
            raw = raw[: -len("```")]
        raw = raw.strip()
    try:
        questions = json.loads(raw)
        if isinstance(questions, list):
            return [str(q) for q in questions]
    except json.JSONDecodeError:
        pass

    # Fallback: split by newlines
    lines = [ln.strip().lstrip("0123456789.-) ") for ln in raw.splitlines() if ln.strip()]
    return lines[:depth]


def research_sub_question(
    client: openai.OpenAI,
    model: str,
    topic: str,
    sub_question: str,
    index: int,
) -> dict:
    """
    Investigate a single sub-question and return structured findings.
    Returns a dict with keys: question, findings, key_points, confidence, sources_note.
    """
    system_prompt = (
        "You are an expert research analyst. Provide thorough, detailed findings for "
        "the given sub-question in the context of the broader research topic. "
        "Be specific, cite data points and statistics where relevant, and note any "
        "limitations or areas of uncertainty.\n\n"
        "Return your response as a JSON object with these keys:\n"
        '  "findings": "Detailed paragraph(s) of findings",\n'
        '  "key_points": ["point 1", "point 2", ...],\n'
        '  "confidence": "high" | "medium" | "low",\n'
        '  "sources_note": "Brief note on the types of sources this information typically comes from"\n'
        "Return ONLY valid JSON."
    )
    user_prompt = (
        f"Broader Research Topic: {topic}\n\n"
        f"Sub-Question #{index + 1}: {sub_question}\n\n"
        "Provide comprehensive findings."
    )
    raw = call_llm(client, model, system_prompt, user_prompt, temperature=0.4)

    # Parse JSON robustly
    raw = raw.strip()
    if raw.startswith("```"):
        raw = raw.split("\n", 1)[-1]
        if raw.endswith("```"):
            raw = raw[: -len("```")]
        raw = raw.strip()
    try:
        result = json.loads(raw)
    except json.JSONDecodeError:
        result = {
            "findings": raw,
            "key_points": [],
            "confidence": "medium",
            "sources_note": "Unable to parse structured response.",
        }

    result["question"] = sub_question
    return result


def run_research_agent(
    client: openai.OpenAI,
    model: str,
    topic: str,
    depth: int,
    focus_areas: str,
    status_container,
) -> tuple[list[str], list[dict]]:
    """
    Execute the full Research Agent pipeline:
      1. Generate research plan
      2. Investigate each sub-question
    Returns (sub_questions, findings_list).
    """
    # Step 1: Generate plan
    with status_container.status("Generating research plan...", expanded=True) as status:
        st.write("Analyzing topic and identifying key angles to investigate...")
        sub_questions = generate_research_plan(client, model, topic, depth, focus_areas)
        st.write(f"Created {len(sub_questions)} sub-questions.")
        for i, q in enumerate(sub_questions, 1):
            st.write(f"  {i}. {q}")
        status.update(label="Research plan ready", state="complete", expanded=False)

    # Step 2: Investigate each sub-question
    findings_list: list[dict] = []
    progress_bar = status_container.progress(0, text="Researching sub-questions...")

    for idx, question in enumerate(sub_questions):
        progress_fraction = (idx + 1) / len(sub_questions)
        progress_bar.progress(progress_fraction, text=f"Researching ({idx + 1}/{len(sub_questions)}): {question[:80]}...")

        with status_container.status(f"Sub-question {idx + 1}: {question[:90]}...", expanded=True) as sq_status:
            st.write(f"Investigating: *{question}*")
            finding = research_sub_question(client, model, topic, question, idx)
            findings_list.append(finding)

            # Display interim results
            conf = finding.get("confidence", "medium")
            st.markdown(f"**Confidence:** {confidence_badge(conf)}", unsafe_allow_html=True)
            key_pts = finding.get("key_points", [])
            if key_pts:
                st.write("**Key points discovered:**")
                for pt in key_pts[:5]:
                    st.write(f"- {pt}")
            sq_status.update(
                label=f"Completed: {question[:70]}...",
                state="complete",
                expanded=False,
            )

    progress_bar.progress(1.0, text="All sub-questions researched.")
    return sub_questions, findings_list


# ---------------------------------------------------------------------------
# Agent 2: Writer Agent
# ---------------------------------------------------------------------------


def compile_raw_notes(sub_questions: list[str], findings_list: list[dict]) -> str:
    """Compile the findings into a single raw-notes string for the Writer Agent."""
    sections = []
    for i, (q, f) in enumerate(zip(sub_questions, findings_list), 1):
        conf = f.get("confidence", "medium").upper()
        key_points_str = "\n".join(f"  - {pt}" for pt in f.get("key_points", []))
        section = (
            f"### Sub-Question {i}: {q}\n"
            f"**Confidence:** {conf}\n"
            f"**Sources Note:** {f.get('sources_note', 'N/A')}\n\n"
            f"**Findings:**\n{f.get('findings', 'No findings.')}\n\n"
            f"**Key Points:**\n{key_points_str}\n"
        )
        sections.append(section)
    return "\n---\n\n".join(sections)


def run_writer_agent(
    client: openai.OpenAI,
    model: str,
    topic: str,
    raw_notes: str,
    output_format: str,
    status_container,
) -> str:
    """
    Execute the Writer Agent: take raw research notes and produce a polished report.
    """
    format_instruction = OUTPUT_FORMATS[output_format]["instruction"]

    system_prompt = (
        "You are an expert research writer and editor. You will receive raw research "
        "notes compiled by a research analyst. Your job is to synthesize these notes "
        "into a polished, well-structured report.\n\n"
        "Guidelines:\n"
        "- Use proper markdown formatting (headers, bullets, bold, tables).\n"
        "- Ensure logical flow between sections.\n"
        "- Highlight areas of consensus and disagreement across findings.\n"
        "- Note confidence levels where relevant.\n"
        "- Include an executive summary at the top.\n"
        "- End with clear, actionable conclusions.\n"
        "- Do NOT fabricate data that was not in the research notes.\n\n"
        f"Output Format Instructions:\n{format_instruction}"
    )

    user_prompt = (
        f"# Research Topic: {topic}\n\n"
        f"## Raw Research Notes\n\n{raw_notes}\n\n"
        "Please synthesize the above research notes into a polished report following "
        "the output format instructions."
    )

    with status_container.status("Writing final report...", expanded=True) as status:
        st.write("Synthesizing research findings into a structured report...")
        st.write(f"Format: **{output_format}**")

        report = call_llm(client, model, system_prompt, user_prompt, temperature=0.5)

        st.write("Report generation complete.")
        status.update(label="Report ready", state="complete", expanded=False)

    return report


# ---------------------------------------------------------------------------
# Sidebar
# ---------------------------------------------------------------------------


def render_sidebar() -> dict:
    """Render the sidebar and return configuration dict."""
    with st.sidebar:
        st.title("AI Deep Research")
        st.caption("Two-agent research pipeline")

        st.divider()

        # API Key
        api_key = st.text_input(
            "OpenRouter API Key",
            type="password",
            placeholder="sk-...",
            help="Your OpenRouter API key (openrouter.ai)",
        )

        # Model selection
        model = st.selectbox("Model", MODEL_OPTIONS, index=0)

        st.divider()

        # Research settings
        st.subheader("Research Settings")

        depth_label = st.selectbox("Research Depth", list(RESEARCH_DEPTHS.keys()), index=1)
        depth = RESEARCH_DEPTHS[depth_label]

        output_format = st.selectbox(
            "Output Format",
            list(OUTPUT_FORMATS.keys()),
            index=1,
            help=OUTPUT_FORMATS[list(OUTPUT_FORMATS.keys())[1]]["description"],
        )

        # Show format description
        st.caption(OUTPUT_FORMATS[output_format]["description"])

        st.divider()

        # Research stats
        st.subheader("Research Stats")
        history = load_research_history()
        col1, col2 = st.columns(2)
        col1.metric("Total Reports", len(history))
        if history:
            latest = history[0].get("timestamp", "N/A")
            if latest != "N/A":
                try:
                    dt = datetime.fromisoformat(latest)
                    latest = dt.strftime("%b %d, %H:%M")
                except Exception:
                    pass
            col2.metric("Latest", latest)
        else:
            col2.metric("Latest", "None")

        st.divider()

        # History browser
        if history:
            st.subheader("Research History")
            for entry in history[:10]:
                entry_topic = entry.get("topic", "Untitled")[:50]
                entry_time = entry.get("timestamp", "")
                if entry_time:
                    try:
                        dt = datetime.fromisoformat(entry_time)
                        entry_time = dt.strftime("%Y-%m-%d %H:%M")
                    except Exception:
                        pass
                with st.expander(f"{entry_topic} ({entry_time})"):
                    st.markdown(entry.get("report", "*No report content.*")[:500] + "...")
                    if st.button("Load full report", key=f"load_{entry.get('_filename', '')}"):
                        st.session_state["loaded_report"] = entry.get("report", "")
                        st.session_state["loaded_topic"] = entry.get("topic", "")
                        st.rerun()

    return {
        "api_key": api_key,
        "model": model,
        "depth": depth,
        "depth_label": depth_label,
        "output_format": output_format,
    }


# ---------------------------------------------------------------------------
# Main UI
# ---------------------------------------------------------------------------


def render_main(config: dict):
    """Render the main content area."""

    st.markdown(
        "Enter any topic and get a comprehensive, multi-angle research report "
        "powered by a two-agent pipeline (Research Agent + Writer Agent)."
    )

    # --- Loaded report display ---
    if st.session_state.get("loaded_report"):
        st.info(f"Viewing saved report: **{st.session_state.get('loaded_topic', '')}**")
        st.markdown(st.session_state["loaded_report"])
        col_a, col_b = st.columns(2)
        with col_a:
            st.download_button(
                "Download as Markdown",
                data=st.session_state["loaded_report"],
                file_name="research_report.md",
                mime="text/markdown",
            )
        with col_b:
            if st.button("Close saved report"):
                st.session_state["loaded_report"] = None
                st.session_state["loaded_topic"] = None
                st.rerun()
        return

    # --- Input form ---
    with st.form("research_form"):
        topic = st.text_area(
            "Research Topic",
            placeholder="e.g., The impact of AI agents on software development productivity in 2025-2026",
            height=80,
        )
        focus_areas = st.text_input(
            "Focus Areas (optional)",
            placeholder="e.g., developer tools, code quality, team workflows, cost impact",
            help="Comma-separated areas to emphasize in the research.",
        )

        col1, col2, col3 = st.columns([2, 2, 1])
        with col1:
            st.caption(f"Depth: **{config['depth_label']}** ({config['depth']} sub-questions)")
        with col2:
            st.caption(f"Format: **{config['output_format']}**")
        with col3:
            submitted = st.form_submit_button("Start Research", type="primary", use_container_width=True)

    if not submitted:
        # Show a helpful guide when idle
        st.divider()
        st.markdown("### How It Works")
        cols = st.columns(3)
        with cols[0]:
            st.markdown("**1. Research Agent**")
            st.markdown(
                "Breaks your topic into focused sub-questions, then investigates "
                "each one individually to gather detailed findings."
            )
        with cols[1]:
            st.markdown("**2. Writer Agent**")
            st.markdown(
                "Takes all raw research notes and synthesizes them into a polished, "
                "well-structured report in your chosen format."
            )
        with cols[2]:
            st.markdown("**3. Export & Save**")
            st.markdown(
                "Download your report as Markdown, copy it to clipboard, or browse "
                "past research from the sidebar history."
            )

        st.divider()
        st.markdown("### Example Topics")
        example_cols = st.columns(2)
        examples = [
            "The current state and future of quantum computing for enterprise applications",
            "Comparative analysis of leading LLM providers: OpenAI, Anthropic, Google, Meta",
            "Impact of remote work on urban commercial real estate markets 2020-2026",
            "Emerging trends in sustainable aviation fuel technology and adoption",
        ]
        for i, ex in enumerate(examples):
            with example_cols[i % 2]:
                st.code(ex, language=None)
        return

    # --- Validation ---
    if not config["api_key"]:
        st.error("Please enter your OpenRouter API key in the sidebar.")
        return
    if not topic.strip():
        st.error("Please enter a research topic.")
        return

    # --- Run pipeline ---
    client = get_openai_client(config["api_key"])
    model = config["model"]
    depth = config["depth"]
    output_format = config["output_format"]
    start_time = time.time()

    st.divider()

    # Phase 1: Research Agent
    st.subheader("Phase 1: Research Agent")
    research_container = st.container()

    try:
        sub_questions, findings_list = run_research_agent(
            client, model, topic, depth, focus_areas, research_container
        )
    except openai.AuthenticationError:
        st.error("Invalid API key. Please check your OpenRouter API key in the sidebar.")
        return
    except openai.RateLimitError:
        st.error("Rate limit reached. Please wait a moment and try again, or use a different model.")
        return
    except Exception as e:
        st.error(f"Research Agent error: {e}")
        return

    # Compile raw notes
    raw_notes = compile_raw_notes(sub_questions, findings_list)

    # Show raw notes in an expander
    with st.expander("View Raw Research Notes", expanded=False):
        st.markdown(raw_notes)

    st.divider()

    # Phase 2: Writer Agent
    st.subheader("Phase 2: Writer Agent")
    writer_container = st.container()

    try:
        report = run_writer_agent(client, model, topic, raw_notes, output_format, writer_container)
    except Exception as e:
        st.error(f"Writer Agent error: {e}")
        return

    elapsed = time.time() - start_time

    st.divider()

    # --- Display final report ---
    st.subheader("Final Report")

    # Metrics row
    metric_cols = st.columns(4)
    metric_cols[0].metric("Sub-Questions", len(sub_questions))
    high_conf = sum(1 for f in findings_list if f.get("confidence") == "high")
    metric_cols[1].metric("High Confidence", f"{high_conf}/{len(findings_list)}")
    word_count = len(report.split())
    metric_cols[2].metric("Word Count", f"{word_count:,}")
    metric_cols[3].metric("Time Taken", f"{elapsed:.1f}s")

    st.markdown("---")

    # Render the report
    st.markdown(report)

    st.markdown("---")

    # --- Export options ---
    st.subheader("Export Options")
    export_cols = st.columns(3)

    with export_cols[0]:
        st.download_button(
            "Download as Markdown",
            data=report,
            file_name=f"research_{topic[:30].replace(' ', '_')}.md",
            mime="text/markdown",
            use_container_width=True,
        )

    with export_cols[1]:
        # Full export with raw notes
        full_export = (
            f"# Research Report: {topic}\n\n"
            f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M')}\n"
            f"Model: {model} | Depth: {depth} sub-questions | Format: {output_format}\n\n"
            f"---\n\n{report}\n\n"
            f"---\n\n# Appendix: Raw Research Notes\n\n{raw_notes}"
        )
        st.download_button(
            "Download Full (with notes)",
            data=full_export,
            file_name=f"research_full_{topic[:30].replace(' ', '_')}.md",
            mime="text/markdown",
            use_container_width=True,
        )

    with export_cols[2]:
        # JSON export
        json_export = json.dumps(
            {
                "topic": topic,
                "focus_areas": focus_areas,
                "model": model,
                "depth": depth,
                "output_format": output_format,
                "sub_questions": sub_questions,
                "findings": findings_list,
                "report": report,
                "metadata": {
                    "generated_at": datetime.now().isoformat(),
                    "elapsed_seconds": round(elapsed, 2),
                    "word_count": word_count,
                },
            },
            indent=2,
        )
        st.download_button(
            "Download as JSON",
            data=json_export,
            file_name=f"research_{topic[:30].replace(' ', '_')}.json",
            mime="application/json",
            use_container_width=True,
        )

    # --- Save to history ---
    try:
        filepath = save_research(
            topic,
            report,
            {
                "focus_areas": focus_areas,
                "model": model,
                "depth": depth,
                "output_format": output_format,
                "sub_questions": sub_questions,
                "findings_count": len(findings_list),
                "word_count": word_count,
                "elapsed_seconds": round(elapsed, 2),
            },
        )
        st.success(f"Report saved to history: `{filepath}`")
    except Exception as e:
        st.warning(f"Could not save to history: {e}")

    # --- Individual findings explorer ---
    st.divider()
    st.subheader("Findings Explorer")
    st.caption("Expand each sub-question to review individual findings and confidence levels.")

    for i, finding in enumerate(findings_list):
        question = finding.get("question", f"Sub-question {i + 1}")
        conf = finding.get("confidence", "medium")
        conf_emoji = {"high": "++", "medium": "+", "low": "-"}.get(conf, "")

        with st.expander(f"[{conf.upper()}] {question}"):
            st.markdown(f"**Confidence:** {confidence_badge(conf)}", unsafe_allow_html=True)
            st.markdown(f"**Sources:** {finding.get('sources_note', 'N/A')}")
            st.markdown("---")
            st.markdown(finding.get("findings", "No detailed findings."))

            key_pts = finding.get("key_points", [])
            if key_pts:
                st.markdown("**Key Points:**")
                for pt in key_pts:
                    st.markdown(f"- {pt}")


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------


def main():
    """Application entry point."""
    # Initialize session state
    if "loaded_report" not in st.session_state:
        st.session_state["loaded_report"] = None
    if "loaded_topic" not in st.session_state:
        st.session_state["loaded_topic"] = None

    config = render_sidebar()
    render_main(config)


if __name__ == "__main__":
    main()
