"""
Resume-Job Matcher Agent
Analyzes job postings against user profile and generates tailored application materials.
"""

import streamlit as st
import json
import os
import sys
import datetime
from openai import OpenAI

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from shared_theme import inject_theme, app_header, stat_card, badge

# ---------------------------------------------------------------------------
# Page config
# ---------------------------------------------------------------------------
st.set_page_config(
    page_title="Resume-Job Matcher",
    page_icon="🎯",
    layout="wide",
    initial_sidebar_state="expanded",
)

inject_theme()

# ---------------------------------------------------------------------------
# Default user profile
# ---------------------------------------------------------------------------
DEFAULT_PROFILE = {
    "name": "Jaswanthi Boyapati",
    "education": "MS Data Science, University of Houston; BTech Aeronautical Engineering",
    "current_role": "AI Engineer at Libsys",
    "certifications": "AWS Solutions Architect Associate, AWS AI Practitioner (1000/1000)",
    "skills": "Python, SQL, AWS, PyTorch, TensorFlow, RAG, LLM apps, Streamlit, Google ADK, FastAPI, Docker, Git",
    "experience": "AI Research Assistant at UH, Capgemini, Virtusa, Libsys",
    "projects": "AGS Website, ADK Agents, Site Status Agent, AutoResearch Hub",
}

# ---------------------------------------------------------------------------
# Sidebar
# ---------------------------------------------------------------------------
with st.sidebar:
    st.markdown("## Settings")
    api_key = st.text_input("OpenRouter API Key", type="password", help="Your OpenRouter API key (openrouter.ai)")
    st.markdown("---")

    st.markdown("## Your Profile")
    profile = {}
    profile["name"] = st.text_input("Name", value=DEFAULT_PROFILE["name"])
    profile["education"] = st.text_area("Education", value=DEFAULT_PROFILE["education"], height=68)
    profile["current_role"] = st.text_input("Current Role", value=DEFAULT_PROFILE["current_role"])
    profile["certifications"] = st.text_area("Certifications", value=DEFAULT_PROFILE["certifications"], height=68)
    profile["skills"] = st.text_area("Skills", value=DEFAULT_PROFILE["skills"], height=68)
    profile["experience"] = st.text_area("Experience", value=DEFAULT_PROFILE["experience"], height=68)
    profile["projects"] = st.text_area("Projects", value=DEFAULT_PROFILE["projects"], height=68)

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

HISTORY_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "match_history")


def _get_client():
    if not api_key:
        st.error("Please enter your OpenRouter API key in the sidebar.")
        st.stop()
    return OpenAI(api_key=api_key, base_url="https://openrouter.ai/api/v1")


def _profile_text(p: dict) -> str:
    return "\n".join(f"- **{k.replace('_', ' ').title()}**: {v}" for k, v in p.items())


def _chat(system: str, user: str, *, temperature: float = 0.4) -> str:
    client = _get_client()
    resp = client.chat.completions.create(
        model="anthropic/claude-sonnet-4.6",
        temperature=temperature,
        messages=[
            {"role": "system", "content": system},
            {"role": "user", "content": user},
        ],
    )
    return resp.choices[0].message.content


def _score_color(score: int) -> str:
    if score >= 80:
        return "green"
    if score >= 60:
        return "yellow"
    return "red"


def _progress_html(label: str, score: int) -> str:
    color_cls = f"progress-{_score_color(score)}"
    return f"""
    <div style="display:flex;justify-content:space-between;align-items:center;">
        <span style="font-weight:600;color:#334155;">{label}</span>
        <span style="font-weight:700;color:#4f46e5;">{score}%</span>
    </div>
    <div class="progress-container">
        <div class="progress-bar {color_cls}" style="width:{score}%"></div>
    </div>
    """


def _save_history(job_title: str, data: dict):
    os.makedirs(HISTORY_DIR, exist_ok=True)
    ts = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    safe_title = "".join(c if c.isalnum() or c in " _-" else "" for c in job_title)[:50].strip().replace(" ", "_")
    path = os.path.join(HISTORY_DIR, f"{ts}_{safe_title}.json")
    with open(path, "w") as f:
        json.dump(data, f, indent=2)
    return path


def _export_markdown(data: dict) -> str:
    md = f"# Resume-Job Match Report\n\n"
    md += f"**Date:** {datetime.datetime.now().strftime('%Y-%m-%d %H:%M')}\n\n"
    if "scores" in data:
        md += "## Fit Scores\n\n"
        for k, v in data["scores"].items():
            md += f"- **{k}**: {v}/100\n"
        md += "\n"
    for section in ["analysis", "gap_analysis", "resume_tips", "cover_letter", "strategy"]:
        if section in data and data[section]:
            md += f"## {section.replace('_', ' ').title()}\n\n{data[section]}\n\n"
    return md


# ---------------------------------------------------------------------------
# Main UI
# ---------------------------------------------------------------------------
app_header("Resume-Job Matcher", "Instant fit analysis, resume optimization, and cover letter generation", "job")

job_desc = st.text_area(
    "Job Description",
    height=220,
    placeholder="Paste the full job posting here...",
)

analyze_btn = st.button("Analyze Match", use_container_width=True)

# Session state
if "results" not in st.session_state:
    st.session_state.results = None

# ---------------------------------------------------------------------------
# Analysis pipeline
# ---------------------------------------------------------------------------
if analyze_btn and job_desc.strip():
    results: dict = {}
    profile_md = _profile_text(profile)

    # Step 1 - Job Analysis + Scores
    with st.spinner("Analyzing job posting and calculating fit scores..."):
        analysis_prompt = f"""You are an expert career coach and technical recruiter.

Given the JOB DESCRIPTION and CANDIDATE PROFILE below, produce a JSON object (no markdown fences) with these keys:
1. "job_title" - inferred job title (string)
2. "required_skills" - list of required skills
3. "nice_to_haves" - list of nice-to-have skills
4. "experience_level" - e.g. "Senior", "Mid", "Junior"
5. "culture_signals" - list of culture/values signals you detect
6. "red_flags" - list of any red flags in the posting
7. "scores" - object with integer 0-100 scores:
   - "Technical Skills Match"
   - "Experience Level Match"
   - "Education Match"
   - "Culture/Values Fit"
   - "Overall Fit Score"
8. "score_explanations" - object mapping each score name to a 1-2 sentence explanation

JOB DESCRIPTION:
{job_desc}

CANDIDATE PROFILE:
{profile_md}
"""
        raw = _chat("Return only valid JSON.", analysis_prompt)
        # Strip potential markdown fences
        raw = raw.strip()
        if raw.startswith("```"):
            raw = raw.split("\n", 1)[1]
        if raw.endswith("```"):
            raw = raw.rsplit("```", 1)[0]
        raw = raw.strip()
        try:
            analysis = json.loads(raw)
        except json.JSONDecodeError:
            st.error("Failed to parse analysis JSON. Raw response shown below.")
            st.code(raw)
            st.stop()

        results["analysis_obj"] = analysis
        results["scores"] = analysis.get("scores", {})

    # Step 2 - Gap Analysis
    with st.spinner("Identifying skill gaps and recommendations..."):
        gap_prompt = f"""Based on this job analysis and candidate profile, provide a detailed gap analysis.

JOB ANALYSIS:
{json.dumps(analysis, indent=2)}

CANDIDATE PROFILE:
{profile_md}

For each gap you identify:
1. Name the gap clearly
2. Rate severity (Critical / Moderate / Minor)
3. Give a specific, actionable recommendation to address it (course, project idea, certification, etc.)
4. Estimate time to close the gap

Format with clear headers and bullet points in markdown."""
        results["gap_analysis"] = _chat("You are a career development advisor.", gap_prompt)

    # Step 3 - Resume Tips
    with st.spinner("Generating resume bullet points..."):
        resume_prompt = f"""You are a professional resume writer. Given the job posting and candidate profile, generate:

1. 8-10 tailored resume bullet points the candidate should use, written in strong action-verb format with quantifiable results where possible.
2. Keywords to include for ATS optimization.
3. Suggested resume summary/objective (2-3 sentences).
4. Sections to emphasize and sections to de-emphasize.

JOB DESCRIPTION:
{job_desc}

CANDIDATE PROFILE:
{profile_md}

Format in clean markdown."""
        results["resume_tips"] = _chat("You are an expert resume writer.", resume_prompt)

    # Step 4 - Cover Letter
    with st.spinner("Drafting cover letter..."):
        cl_prompt = f"""Write a compelling, personalized cover letter for this candidate applying to this job.

Guidelines:
- Professional yet personable tone
- Open with a hook, not "I am writing to apply..."
- Connect specific experience to job requirements
- Show genuine interest in the company/role
- Close with confidence and a call to action
- Keep it under 400 words

JOB DESCRIPTION:
{job_desc}

CANDIDATE PROFILE:
{profile_md}
"""
        results["cover_letter"] = _chat("You are a professional cover letter writer.", cl_prompt, temperature=0.6)

    # Step 5 - Strategy
    with st.spinner("Building application strategy..."):
        strat_prompt = f"""You are a job search strategist. Provide a detailed application strategy for this candidate and job:

1. **Networking Tips** - Who to reach out to (roles, departments), what to say, LinkedIn strategies
2. **How to Stand Out** - Specific actions beyond just applying (portfolio projects, blog posts, contributions)
3. **Interview Prep Focus** - Key topics to study, likely interview questions, system design areas
4. **Timeline** - Suggested week-by-week action plan
5. **Alternative Roles** - Similar roles at other companies to also target

JOB DESCRIPTION:
{job_desc}

CANDIDATE PROFILE:
{profile_md}

Format in clean markdown with headers and bullet points."""
        results["strategy"] = _chat("You are a job search strategist.", strat_prompt)

    # Combine analysis into readable markdown
    a = results["analysis_obj"]
    analysis_md = ""
    analysis_md += f"### Detected Role: {a.get('job_title', 'N/A')}\n"
    analysis_md += f"**Experience Level:** {a.get('experience_level', 'N/A')}\n\n"

    analysis_md += "#### Required Skills\n"
    for s in a.get("required_skills", []):
        analysis_md += f"- {s}\n"

    analysis_md += "\n#### Nice-to-Haves\n"
    for s in a.get("nice_to_haves", []):
        analysis_md += f"- {s}\n"

    analysis_md += "\n#### Culture Signals\n"
    for s in a.get("culture_signals", []):
        analysis_md += f"- {s}\n"

    if a.get("red_flags"):
        analysis_md += "\n#### Red Flags\n"
        for s in a.get("red_flags", []):
            analysis_md += f"- {s}\n"

    results["analysis"] = analysis_md

    # Save
    job_title = a.get("job_title", "unknown")
    saved_path = _save_history(job_title, results)
    results["saved_path"] = saved_path

    st.session_state.results = results

# ---------------------------------------------------------------------------
# Display results
# ---------------------------------------------------------------------------
if st.session_state.results:
    res = st.session_state.results
    scores = res.get("scores", {})
    explanations = res.get("analysis_obj", {}).get("score_explanations", {})

    st.markdown("---")

    # Score cards row
    overall = scores.get("Overall Fit Score", 0)
    tech = scores.get("Technical Skills Match", 0)
    exp = scores.get("Experience Level Match", 0)
    edu = scores.get("Education Match", 0)
    culture = scores.get("Culture/Values Fit", 0)

    cols = st.columns(5)
    score_items = [
        ("Overall", overall),
        ("Technical", tech),
        ("Experience", exp),
        ("Education", edu),
        ("Culture Fit", culture),
    ]
    for col, (label, val) in zip(cols, score_items):
        color = _score_color(val)
        col.markdown(
            f"""<div class="metric-card" style="text-align:center;">
                <div class="score-badge {color}">{val}</div>
                <div class="score-label">{label}</div>
            </div>""",
            unsafe_allow_html=True,
        )

    # Progress bars
    st.markdown("#### Detailed Breakdown")
    bar_html = ""
    for label, val in [
        ("Technical Skills Match", tech),
        ("Experience Level Match", exp),
        ("Education Match", edu),
        ("Culture/Values Fit", culture),
        ("Overall Fit Score", overall),
    ]:
        bar_html += _progress_html(label, val)
        if label in explanations:
            bar_html += f'<p style="color:#888;font-size:0.85rem;margin-top:-6px;">{explanations[label]}</p>'

    st.markdown(f'<div class="metric-card">{bar_html}</div>', unsafe_allow_html=True)

    # Tabs
    tab_analysis, tab_resume, tab_cover, tab_strategy = st.tabs(
        ["Analysis", "Resume Tips", "Cover Letter", "Strategy"]
    )

    with tab_analysis:
        col_a, col_b = st.columns(2)
        with col_a:
            st.markdown("### Job Posting Breakdown")
            st.markdown(res.get("analysis", ""))
        with col_b:
            st.markdown("### Gap Analysis")
            st.markdown(res.get("gap_analysis", ""))

    with tab_resume:
        st.markdown("### Tailored Resume Suggestions")
        st.markdown(res.get("resume_tips", ""))

    with tab_cover:
        st.markdown("### Personalized Cover Letter")
        st.markdown(res.get("cover_letter", ""))
        st.markdown("---")
        # Copy-friendly text box
        st.text_area("Plain text (for easy copy)", value=res.get("cover_letter", ""), height=300)

    with tab_strategy:
        st.markdown("### Application Strategy")
        st.markdown(res.get("strategy", ""))

    # Export & history
    st.markdown("---")
    col_dl, col_info = st.columns([1, 2])
    with col_dl:
        md_export = _export_markdown(res)
        st.download_button(
            "Download Report (.md)",
            data=md_export,
            file_name=f"match_report_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.md",
            mime="text/markdown",
            use_container_width=True,
        )
    with col_info:
        st.caption(f"Analysis saved to `{res.get('saved_path', 'N/A')}`")

elif analyze_btn:
    st.warning("Please paste a job description above before analyzing.")

# ---------------------------------------------------------------------------
# History viewer in sidebar
# ---------------------------------------------------------------------------
with st.sidebar:
    st.markdown("---")
    st.markdown("## History")
    if os.path.isdir(HISTORY_DIR):
        files = sorted(os.listdir(HISTORY_DIR), reverse=True)
        json_files = [f for f in files if f.endswith(".json")]
        if json_files:
            selected = st.selectbox("Past analyses", json_files)
            if st.button("Load"):
                path = os.path.join(HISTORY_DIR, selected)
                with open(path) as f:
                    st.session_state.results = json.load(f)
                st.rerun()
        else:
            st.caption("No saved analyses yet.")
    else:
        st.caption("No saved analyses yet.")
