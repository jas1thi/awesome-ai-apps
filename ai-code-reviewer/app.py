"""
Multi-Agent AI Code Reviewer
Paste code and get reviews from multiple specialized AI agents.
Inspired by awesome-llm-apps.
"""

import streamlit as st
import json
import os
import sys
import datetime
import difflib
from openai import OpenAI

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from shared_theme import inject_theme, app_header

# ---------------------------------------------------------------------------
# Page config
# ---------------------------------------------------------------------------
st.set_page_config(
    page_title="AI Code Reviewer",
    page_icon="🔍",
    layout="wide",
    initial_sidebar_state="expanded",
)

inject_theme()

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------
LANGUAGES = [
    "Python",
    "JavaScript",
    "TypeScript",
    "Java",
    "Go",
    "Rust",
    "C++",
    "SQL",
    "Other",
]

SEVERITY_ORDER = {"Critical": 0, "Warning": 1, "Info": 2, "Suggestion": 3}
SEVERITY_COLORS = {
    "Critical": "badge-critical",
    "Warning": "badge-warning",
    "Info": "badge-info",
    "Suggestion": "badge-suggestion",
}

HISTORY_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "review_history")

AGENT_DEFINITIONS = {
    "Bug Hunter": {
        "emoji": "🐛",
        "css": "agent-bug",
        "system": (
            "You are Bug Hunter, an expert code reviewer focused exclusively on "
            "finding bugs. Look for: logic errors, off-by-one errors, null/undefined "
            "references, race conditions, unhandled exceptions, incorrect type usage, "
            "edge cases, infinite loops, resource leaks, and incorrect API usage.\n\n"
            "Return your findings as a JSON array. Each item must have:\n"
            '  "severity": one of "Critical", "Warning", "Info", "Suggestion"\n'
            '  "title": short title (max 80 chars)\n'
            '  "description": detailed explanation with the problematic code snippet\n'
            '  "line_hint": approximate line number or range, or null\n'
            '  "fix": suggested fix or corrected code\n\n'
            "Return ONLY valid JSON (an array). No markdown fences, no commentary."
        ),
    },
    "Security Auditor": {
        "emoji": "🔒",
        "css": "agent-sec",
        "system": (
            "You are Security Auditor, an expert focused on code security. Check for: "
            "SQL/NoSQL injection, XSS, CSRF, authentication/authorization flaws, "
            "insecure deserialization, sensitive data exposure, broken access control, "
            "security misconfiguration, insecure direct object references, hardcoded "
            "secrets, path traversal, SSRF, and OWASP Top 10 issues.\n\n"
            "Return your findings as a JSON array. Each item must have:\n"
            '  "severity": one of "Critical", "Warning", "Info", "Suggestion"\n'
            '  "title": short title (max 80 chars)\n'
            '  "description": detailed explanation with the problematic code snippet\n'
            '  "line_hint": approximate line number or range, or null\n'
            '  "fix": suggested fix or corrected code\n\n'
            "Return ONLY valid JSON (an array). No markdown fences, no commentary."
        ),
    },
    "Performance Optimizer": {
        "emoji": "⚡",
        "css": "agent-perf",
        "system": (
            "You are Performance Optimizer, an expert focused on code performance. "
            "Identify: poor time/space complexity, unnecessary iterations, missing "
            "caching or memoization opportunities, N+1 query problems, blocking I/O, "
            "excessive memory allocation, suboptimal data structures, redundant "
            "computations, missing pagination, and algorithmic improvements.\n\n"
            "Return your findings as a JSON array. Each item must have:\n"
            '  "severity": one of "Critical", "Warning", "Info", "Suggestion"\n'
            '  "title": short title (max 80 chars)\n'
            '  "description": detailed explanation with the problematic code snippet\n'
            '  "line_hint": approximate line number or range, or null\n'
            '  "fix": suggested fix or corrected code\n\n'
            "Return ONLY valid JSON (an array). No markdown fences, no commentary."
        ),
    },
    "Clean Code Reviewer": {
        "emoji": "✨",
        "css": "agent-clean",
        "system": (
            "You are Clean Code Reviewer, an expert in code quality and best practices. "
            "Evaluate: naming conventions, function/method length, single responsibility, "
            "DRY violations, SOLID principles, magic numbers/strings, dead code, "
            "documentation gaps, error handling patterns, readability, and overall "
            "code organization.\n\n"
            "Return your findings as a JSON array. Each item must have:\n"
            '  "severity": one of "Critical", "Warning", "Info", "Suggestion"\n'
            '  "title": short title (max 80 chars)\n'
            '  "description": detailed explanation with the problematic code snippet\n'
            '  "line_hint": approximate line number or range, or null\n'
            '  "fix": suggested fix or corrected code\n\n'
            "Return ONLY valid JSON (an array). No markdown fences, no commentary."
        ),
    },
}

COORDINATOR_SYSTEM = (
    "You are the Coordinator agent. You receive the combined findings from four "
    "specialized review agents (Bug Hunter, Security Auditor, Performance Optimizer, "
    "Clean Code Reviewer). Your job is to:\n"
    "1. Remove true duplicates (same issue reported by multiple agents).\n"
    "2. Assign an overall quality grade: A (excellent) through F (severe issues).\n"
    "3. Produce a priority-ranked summary of the most important issues.\n"
    "4. Write a short executive summary (2-4 sentences).\n\n"
    "Return valid JSON with this structure:\n"
    '{\n  "grade": "A" | "B" | "C" | "D" | "F",\n'
    '  "executive_summary": "...",\n'
    '  "priority_issues": [\n'
    '    {"rank": 1, "severity": "Critical", "title": "...", "agent": "...", "description": "..."}\n'
    "  ],\n"
    '  "stats": {"critical": N, "warning": N, "info": N, "suggestion": N, "total": N}\n'
    "}\n\n"
    "Return ONLY valid JSON. No markdown fences, no extra text."
)


# ---------------------------------------------------------------------------
# Helper functions
# ---------------------------------------------------------------------------
def get_client() -> OpenAI | None:
    """Return an OpenAI client using the API key from the sidebar."""
    api_key = st.session_state.get("api_key", "")
    if not api_key:
        return None
    return OpenAI(api_key=api_key, base_url="https://openrouter.ai/api/v1")


def call_agent(client: OpenAI, system_prompt: str, user_message: str, model: str) -> str:
    """Call a single agent and return the raw response text."""
    response = client.chat.completions.create(
        model=model,
        temperature=0.2,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_message},
        ],
    )
    return response.choices[0].message.content.strip()


def parse_json_safe(text: str):
    """Try to parse JSON; handle markdown-fenced responses gracefully."""
    cleaned = text.strip()
    if cleaned.startswith("```"):
        lines = cleaned.split("\n")
        lines = lines[1:]  # remove opening fence
        if lines and lines[-1].strip() == "```":
            lines = lines[:-1]
        cleaned = "\n".join(lines)
    try:
        return json.loads(cleaned)
    except json.JSONDecodeError:
        return None


def severity_badge(severity: str) -> str:
    css = SEVERITY_COLORS.get(severity, "badge-info")
    return f'<span class="badge {css}">{severity}</span>'


def build_user_prompt(code: str, language: str, context: str) -> str:
    prompt = f"Language: {language}\n\n```{language.lower()}\n{code}\n```"
    if context.strip():
        prompt += f"\n\nAdditional context: {context}"
    return prompt


def compute_diff_html(original: str, improved: str) -> str:
    """Produce an HTML side-by-side-ish unified diff."""
    orig_lines = original.splitlines(keepends=True)
    impr_lines = improved.splitlines(keepends=True)
    diff = difflib.unified_diff(orig_lines, impr_lines, fromfile="original", tofile="improved", lineterm="")
    html_parts = []
    for line in diff:
        escaped = line.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").rstrip("\n")
        if line.startswith("+") and not line.startswith("+++"):
            html_parts.append(f'<div class="diff-line diff-add">+ {escaped[1:]}</div>')
        elif line.startswith("-") and not line.startswith("---"):
            html_parts.append(f'<div class="diff-line diff-del">- {escaped[1:]}</div>')
        elif line.startswith("@@"):
            html_parts.append(f'<div class="diff-line" style="color:#888;">{escaped}</div>')
        else:
            html_parts.append(f'<div class="diff-line">{escaped}</div>')
    if not html_parts:
        return "<p style='color:#888;'>No differences found.</p>"
    return "".join(html_parts)


def save_review(code: str, language: str, context: str, results: dict):
    """Persist review to review_history/ as JSON."""
    os.makedirs(HISTORY_DIR, exist_ok=True)
    ts = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    filepath = os.path.join(HISTORY_DIR, f"review_{ts}.json")
    payload = {
        "timestamp": ts,
        "language": language,
        "context": context,
        "code": code,
        "results": results,
    }
    with open(filepath, "w") as f:
        json.dump(payload, f, indent=2)
    return filepath


def load_history() -> list:
    """Load all saved reviews."""
    if not os.path.isdir(HISTORY_DIR):
        return []
    files = sorted(
        [f for f in os.listdir(HISTORY_DIR) if f.endswith(".json")],
        reverse=True,
    )
    history = []
    for fname in files[:20]:  # last 20
        with open(os.path.join(HISTORY_DIR, fname)) as f:
            history.append(json.load(f))
    return history


# ---------------------------------------------------------------------------
# Session state defaults
# ---------------------------------------------------------------------------
for key, default in [
    ("api_key", ""),
    ("review_results", None),
    ("improved_code", None),
    ("generated_tests", None),
    ("explanations", None),
]:
    if key not in st.session_state:
        st.session_state[key] = default

# ---------------------------------------------------------------------------
# Sidebar
# ---------------------------------------------------------------------------
with st.sidebar:
    st.markdown("## Settings")
    api_key = st.text_input(
        "OpenRouter API Key",
        type="password",
        value=st.session_state.api_key,
        help="Your OpenRouter API key (openrouter.ai)",
    )
    st.session_state.api_key = api_key

    model = st.selectbox(
        "Model",
        ["anthropic/claude-sonnet-4.6", "anthropic/claude-opus-4.6", "openai/gpt-5.4", "openai/gpt-5.4-mini", "google/gemini-3-flash-preview"],
        index=0,
    )

    st.divider()
    st.markdown("## Review Stats")
    if st.session_state.review_results and "coordinator" in st.session_state.review_results:
        coord = st.session_state.review_results["coordinator"]
        stats = coord.get("stats", {})
        c1, c2 = st.columns(2)
        c1.metric("Critical", stats.get("critical", 0))
        c2.metric("Warnings", stats.get("warning", 0))
        c3, c4 = st.columns(2)
        c3.metric("Info", stats.get("info", 0))
        c4.metric("Suggestions", stats.get("suggestion", 0))
        st.metric("Total Findings", stats.get("total", 0))
    else:
        st.caption("Run a review to see stats.")

    st.divider()
    st.markdown("## Review History")
    history = load_history()
    if history:
        for i, h in enumerate(history[:10]):
            ts = h.get("timestamp", "?")
            lang = h.get("language", "?")
            st.caption(f"{ts} - {lang}")
    else:
        st.caption("No reviews saved yet.")

# ---------------------------------------------------------------------------
# Main area
# ---------------------------------------------------------------------------
app_header("AI Code Reviewer", "Five specialized agents review your code from every angle")

# -- Input section --
col_code, col_opts = st.columns([3, 1])

with col_opts:
    language = st.selectbox("Language", LANGUAGES, index=0)
    context = st.text_area(
        "Context (optional)",
        placeholder='e.g. "This is a FastAPI endpoint for user auth"',
        height=100,
    )

with col_code:
    code_input = st.text_area(
        "Paste your code",
        height=400,
        placeholder="Paste your code here...",
    )

if code_input.strip():
    with st.expander("Preview", expanded=False):
        st.code(code_input, language=language.lower() if language != "Other" else None)

# -- Review button --
run_review = st.button("Run Review", type="primary", use_container_width=True, disabled=not code_input.strip())

if run_review:
    if not st.session_state.api_key:
        st.error("Please enter your OpenRouter API key in the sidebar.")
        st.stop()

    client = get_client()
    if client is None:
        st.error("Could not initialize OpenAI client.")
        st.stop()

    user_prompt = build_user_prompt(code_input, language, context)
    all_findings: dict[str, list] = {}
    raw_texts: dict[str, str] = {}

    # Run the four reviewer agents
    for agent_name, agent_def in AGENT_DEFINITIONS.items():
        with st.status(f"{agent_def['emoji']} {agent_name} is reviewing...", expanded=False) as status:
            try:
                raw = call_agent(client, agent_def["system"], user_prompt, model)
                raw_texts[agent_name] = raw
                parsed = parse_json_safe(raw)
                if isinstance(parsed, list):
                    for item in parsed:
                        item["agent"] = agent_name
                    all_findings[agent_name] = parsed
                else:
                    all_findings[agent_name] = [
                        {
                            "severity": "Info",
                            "title": "Agent returned non-JSON response",
                            "description": raw[:500],
                            "line_hint": None,
                            "fix": "",
                            "agent": agent_name,
                        }
                    ]
                count = len(all_findings[agent_name])
                status.update(
                    label=f"{agent_def['emoji']} {agent_name} - {count} finding(s)",
                    state="complete",
                )
            except Exception as e:
                all_findings[agent_name] = [
                    {
                        "severity": "Info",
                        "title": f"Agent error: {e}",
                        "description": str(e),
                        "line_hint": None,
                        "fix": "",
                        "agent": agent_name,
                    }
                ]
                status.update(label=f"{agent_def['emoji']} {agent_name} - error", state="error")

    # Coordinator
    with st.status("Coordinator is synthesizing the review...", expanded=False) as status:
        try:
            coord_prompt = (
                "Here are the findings from four review agents.\n\n"
                + json.dumps(
                    {name: findings for name, findings in all_findings.items()},
                    indent=2,
                )
            )
            coord_raw = call_agent(client, COORDINATOR_SYSTEM, coord_prompt, model)
            coordinator_result = parse_json_safe(coord_raw)
            if coordinator_result is None:
                coordinator_result = {
                    "grade": "?",
                    "executive_summary": coord_raw[:500],
                    "priority_issues": [],
                    "stats": {"critical": 0, "warning": 0, "info": 0, "suggestion": 0, "total": 0},
                }
            status.update(label="Coordinator - done", state="complete")
        except Exception as e:
            coordinator_result = {
                "grade": "?",
                "executive_summary": f"Coordinator error: {e}",
                "priority_issues": [],
                "stats": {"critical": 0, "warning": 0, "info": 0, "suggestion": 0, "total": 0},
            }
            status.update(label="Coordinator - error", state="error")

    # Save results
    results = {
        "agents": all_findings,
        "coordinator": coordinator_result,
        "raw": raw_texts,
    }
    st.session_state.review_results = results
    st.session_state.improved_code = None
    st.session_state.generated_tests = None
    st.session_state.explanations = None

    save_review(code_input, language, context, results)
    st.rerun()

# ---------------------------------------------------------------------------
# Display results
# ---------------------------------------------------------------------------
if st.session_state.review_results:
    results = st.session_state.review_results
    coord = results["coordinator"]
    all_findings = results["agents"]

    st.divider()
    st.markdown("## Review Results")

    # -- Summary card --
    grade = coord.get("grade", "?")
    stats = coord.get("stats", {})
    summary_text = coord.get("executive_summary", "")

    s1, s2, s3, s4 = st.columns([1, 1, 1, 2])
    with s1:
        grade_css = f"score-{grade}" if grade in "ABCDF" else ""
        st.markdown(
            f'<div class="score-card">'
            f'<div class="score-letter {grade_css}">{grade}</div>'
            f'<div style="color:#aaa;margin-top:4px;">Quality Grade</div>'
            f"</div>",
            unsafe_allow_html=True,
        )
    with s2:
        st.metric("Critical Issues", stats.get("critical", 0))
        st.metric("Warnings", stats.get("warning", 0))
    with s3:
        st.metric("Info", stats.get("info", 0))
        st.metric("Suggestions", stats.get("suggestion", 0))
    with s4:
        st.markdown("#### Executive Summary")
        st.write(summary_text)

    # -- Priority issues --
    priority = coord.get("priority_issues", [])
    if priority:
        st.markdown("### Priority-Ranked Issues")
        for issue in priority:
            sev = issue.get("severity", "Info")
            badge = severity_badge(sev)
            title = issue.get("title", "")
            agent = issue.get("agent", "")
            desc = issue.get("description", "")
            rank = issue.get("rank", "")
            st.markdown(
                f"**#{rank}** {badge} **{title}** <span style='color:#888;'>({agent})</span>",
                unsafe_allow_html=True,
            )
            st.caption(desc)

    # -- Findings table --
    st.markdown("### All Findings")
    flat_findings = []
    for agent_name, findings in all_findings.items():
        for f in findings:
            flat_findings.append(f)

    if flat_findings:
        # Filter controls
        fc1, fc2 = st.columns(2)
        with fc1:
            filter_agent = st.multiselect(
                "Filter by agent",
                list(all_findings.keys()),
                default=list(all_findings.keys()),
            )
        with fc2:
            filter_severity = st.multiselect(
                "Filter by severity",
                ["Critical", "Warning", "Info", "Suggestion"],
                default=["Critical", "Warning", "Info", "Suggestion"],
            )

        filtered = [
            f
            for f in flat_findings
            if f.get("agent") in filter_agent and f.get("severity") in filter_severity
        ]
        filtered.sort(key=lambda x: SEVERITY_ORDER.get(x.get("severity", "Info"), 9))

        for finding in filtered:
            sev = finding.get("severity", "Info")
            badge = severity_badge(sev)
            title = finding.get("title", "Untitled")
            agent = finding.get("agent", "")
            desc = finding.get("description", "")
            fix = finding.get("fix", "")
            line = finding.get("line_hint")

            line_str = f" (line {line})" if line else ""
            with st.expander(f"{sev} | {title} [{agent}]{line_str}"):
                st.markdown(f"{badge} **{title}**", unsafe_allow_html=True)
                st.markdown(f"**Agent:** {agent}")
                if line:
                    st.markdown(f"**Line:** {line}")
                st.markdown(desc)
                if fix:
                    st.markdown("**Suggested fix:**")
                    st.code(fix, language=language.lower() if language != "Other" else None)

    # -- Per-agent reports --
    st.markdown("### Per-Agent Detailed Reports")
    for agent_name, agent_def in AGENT_DEFINITIONS.items():
        findings = all_findings.get(agent_name, [])
        with st.expander(
            f"{agent_def['emoji']} {agent_name} ({len(findings)} finding{'s' if len(findings) != 1 else ''})"
        ):
            st.markdown(
                f'<div class="agent-header {agent_def["css"]}">'
                f"{agent_def['emoji']} {agent_name}</div>",
                unsafe_allow_html=True,
            )
            if not findings:
                st.success("No issues found by this agent.")
            for f in findings:
                sev = f.get("severity", "Info")
                st.markdown(
                    f"{severity_badge(sev)} **{f.get('title', '')}**",
                    unsafe_allow_html=True,
                )
                st.markdown(f.get("description", ""))
                if f.get("fix"):
                    st.code(f["fix"], language=language.lower() if language != "Other" else None)
                st.divider()

    # -- Quick actions --
    st.markdown("### Quick Actions")
    qa1, qa2, qa3 = st.columns(3)

    with qa1:
        if st.button("Fix All Issues", use_container_width=True):
            client = get_client()
            if client:
                with st.spinner("Generating corrected code..."):
                    fix_prompt = (
                        "Here is the original code and the review findings. "
                        "Produce a corrected version of the code that fixes ALL "
                        "issues found. Return ONLY the corrected code, no explanations.\n\n"
                        f"Language: {language}\n\n"
                        f"Original code:\n```\n{code_input}\n```\n\n"
                        f"Findings:\n{json.dumps(flat_findings, indent=2)}"
                    )
                    improved = call_agent(
                        client,
                        "You are a senior developer. Return only the corrected code, no markdown fences or commentary.",
                        fix_prompt,
                        model,
                    )
                    # Strip markdown fences if present
                    if improved.startswith("```"):
                        lines = improved.split("\n")
                        lines = lines[1:]
                        if lines and lines[-1].strip() == "```":
                            lines = lines[:-1]
                        improved = "\n".join(lines)
                    st.session_state.improved_code = improved
                    st.rerun()

    with qa2:
        if st.button("Explain Issues", use_container_width=True):
            client = get_client()
            if client:
                with st.spinner("Generating explanations..."):
                    explain_prompt = (
                        "Below are code review findings. For each finding, explain:\n"
                        "1. WHY it is a problem\n"
                        "2. What HARM it could cause in production\n"
                        "3. How to fix it, step by step\n\n"
                        f"Findings:\n{json.dumps(flat_findings, indent=2)}"
                    )
                    explanation = call_agent(
                        client,
                        "You are a patient senior developer explaining code issues to a junior developer.",
                        explain_prompt,
                        model,
                    )
                    st.session_state.explanations = explanation
                    st.rerun()

    with qa3:
        if st.button("Generate Tests", use_container_width=True):
            client = get_client()
            if client:
                with st.spinner("Generating unit tests..."):
                    test_prompt = (
                        f"Language: {language}\n\n"
                        f"Code:\n```\n{code_input}\n```\n\n"
                        "Write comprehensive unit tests for this code. "
                        "Cover edge cases, error paths, and the issues found in the review:\n"
                        f"{json.dumps(flat_findings, indent=2)}\n\n"
                        "Return only the test code."
                    )
                    tests = call_agent(
                        client,
                        "You are a test engineering expert. Return only test code, no commentary.",
                        test_prompt,
                        model,
                    )
                    if tests.startswith("```"):
                        lines = tests.split("\n")
                        lines = lines[1:]
                        if lines and lines[-1].strip() == "```":
                            lines = lines[:-1]
                        tests = "\n".join(lines)
                    st.session_state.generated_tests = tests
                    st.rerun()

    # -- Show improved code & diff --
    if st.session_state.improved_code:
        st.markdown("### Improved Code")
        tab_code, tab_diff = st.tabs(["Corrected Code", "Diff View"])
        with tab_code:
            st.code(
                st.session_state.improved_code,
                language=language.lower() if language != "Other" else None,
            )
        with tab_diff:
            diff_html = compute_diff_html(code_input, st.session_state.improved_code)
            st.markdown(
                f'<div style="background:#111;padding:16px;border-radius:8px;'
                f'overflow-x:auto;border:1px solid #333;">{diff_html}</div>',
                unsafe_allow_html=True,
            )

    # -- Explanations --
    if st.session_state.explanations:
        st.markdown("### Issue Explanations")
        st.markdown(st.session_state.explanations)

    # -- Generated tests --
    if st.session_state.generated_tests:
        st.markdown("### Generated Unit Tests")
        st.code(
            st.session_state.generated_tests,
            language=language.lower() if language != "Other" else None,
        )
