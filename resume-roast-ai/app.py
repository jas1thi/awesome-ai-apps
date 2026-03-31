"""
ResumeRoast AI - Get your resume roasted by AI before recruiters do.
Built by Jaswanthi Boyapati
"""

import os
import json
import re
from pathlib import Path

import streamlit as st
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

# ---------------------------------------------------------------------------
# Page config
# ---------------------------------------------------------------------------
st.set_page_config(
    page_title="ResumeRoast AI",
    page_icon="🔥",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ---------------------------------------------------------------------------
# Custom CSS
# ---------------------------------------------------------------------------
st.markdown(
    """
    <link href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&family=Space+Grotesk:wght@400;500;600;700;800&display=swap" rel="stylesheet">
    <style>
    /* ── Global ── */
    @keyframes gradientShift {
        0%   { background-position: 0% 50%; }
        50%  { background-position: 100% 50%; }
        100% { background-position: 0% 50%; }
    }

    .stApp {
        background: #0a0a14;
        background-image: radial-gradient(ellipse 80% 60% at 50% 0%, rgba(180,60,30,0.12) 0%, rgba(120,30,20,0.06) 40%, transparent 70%);
        color: #e0e0e0;
        font-family: 'Inter', sans-serif;
    }

    h1, h2, h3, h4, h5, h6 {
        font-family: 'Space Grotesk', sans-serif !important;
    }

    /* ── Animated gradient header ── */
    .header-gradient {
        font-family: 'Space Grotesk', sans-serif;
        background: linear-gradient(135deg, #F97316, #EF4444, #EC4899, #F97316);
        background-size: 300% 300%;
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
        animation: gradientShift 4s ease infinite;
        font-size: 2.8rem;
        font-weight: 800;
        text-align: center;
        margin-bottom: 0;
        text-shadow: 0 0 40px rgba(249,115,22,0.3), 0 0 80px rgba(239,68,68,0.15);
        filter: drop-shadow(0 0 20px rgba(249,115,22,0.25));
    }

    .tagline {
        text-align: center;
        font-size: 1.1rem;
        color: #94a3b8;
        margin-top: -0.3rem;
        margin-bottom: 2rem;
        font-family: 'Inter', sans-serif;
        font-weight: 400;
        letter-spacing: 0.02em;
    }

    /* ── Score cards – glassmorphism ── */
    .score-card {
        background: rgba(255,255,255,0.04);
        backdrop-filter: blur(12px);
        -webkit-backdrop-filter: blur(12px);
        border: 1px solid rgba(255,255,255,0.08);
        border-radius: 16px;
        padding: 1.5rem;
        text-align: center;
        margin-bottom: 1rem;
        transition: all 0.3s ease;
    }
    .score-card:hover {
        background: rgba(255,255,255,0.06);
        border-color: rgba(255,255,255,0.14);
        transform: translateY(-2px);
    }
    .score-card h2 {
        margin: 0;
        font-family: 'Space Grotesk', sans-serif;
        font-weight: 700;
    }

    /* ── Section / improvement cards ── */
    .section-card {
        background: rgba(255,255,255,0.03);
        backdrop-filter: blur(8px);
        -webkit-backdrop-filter: blur(8px);
        border-left: 4px solid #F97316;
        border-radius: 12px;
        padding: 1rem 1.25rem;
        margin-bottom: 0.75rem;
        transition: all 0.3s ease;
    }
    .section-card:hover {
        background: rgba(255,255,255,0.055);
        transform: translateX(4px);
    }

    /* ── Sidebar ── */
    section[data-testid="stSidebar"] {
        background: #0d0d1a !important;
        border-right: 1px solid rgba(255,255,255,0.06);
    }
    section[data-testid="stSidebar"] .stRadio > label {
        transition: all 0.3s ease;
    }

    /* ── Mode selector radio – card style ── */
    section[data-testid="stSidebar"] .stRadio [role="radiogroup"] > label {
        background: rgba(255,255,255,0.04);
        backdrop-filter: blur(8px);
        border: 1px solid rgba(255,255,255,0.08);
        border-radius: 12px;
        padding: 0.6rem 1rem;
        margin-bottom: 0.4rem;
        transition: all 0.3s ease;
        cursor: pointer;
    }
    section[data-testid="stSidebar"] .stRadio [role="radiogroup"] > label:nth-child(1):hover {
        border-color: rgba(249,115,22,0.5);
        box-shadow: 0 0 15px rgba(249,115,22,0.15);
    }
    section[data-testid="stSidebar"] .stRadio [role="radiogroup"] > label:nth-child(2):hover {
        border-color: rgba(59,130,246,0.5);
        box-shadow: 0 0 15px rgba(59,130,246,0.15);
    }
    section[data-testid="stSidebar"] .stRadio [role="radiogroup"] > label:nth-child(3):hover {
        border-color: rgba(34,197,94,0.5);
        box-shadow: 0 0 15px rgba(34,197,94,0.15);
    }

    /* ── Metric labels ── */
    [data-testid="stMetricLabel"] p { color: #94a3b8 !important; }
    [data-testid="stMetricValue"] { color: #ffffff !important; }

    /* ── File uploader / upload area ── */
    [data-testid="stFileUploader"] {
        transition: all 0.3s ease;
    }
    [data-testid="stFileUploader"] section {
        border: 2px dashed #374151 !important;
        border-radius: 16px !important;
        transition: all 0.3s ease;
    }
    [data-testid="stFileUploader"] section:hover {
        border-color: transparent !important;
        border-image: linear-gradient(90deg, #F97316, #EC4899) 1 !important;
        border-image-slice: 1 !important;
    }

    /* ── Primary button ── */
    .stButton > button {
        background: linear-gradient(135deg, #F97316, #EF4444);
        color: white;
        border: none;
        border-radius: 12px;
        font-weight: 600;
        font-family: 'Inter', sans-serif;
        padding: 0.55rem 1.5rem;
        transition: all 0.3s ease;
        letter-spacing: 0.02em;
    }
    .stButton > button:hover {
        box-shadow: 0 0 25px rgba(249,115,22,0.35), 0 0 50px rgba(239,68,68,0.15);
        transform: translateY(-1px);
    }

    /* ── Download button ── */
    .stDownloadButton > button {
        background: linear-gradient(135deg, #F97316, #EF4444);
        color: white;
        border: none;
        border-radius: 12px;
        font-weight: 600;
        font-family: 'Inter', sans-serif;
        transition: all 0.3s ease;
    }
    .stDownloadButton > button:hover {
        box-shadow: 0 0 25px rgba(249,115,22,0.35), 0 0 50px rgba(239,68,68,0.15);
        transform: translateY(-1px);
    }

    /* ── Tabs ── */
    .stTabs [data-baseweb="tab-list"] {
        gap: 4px;
        border-bottom: 1px solid rgba(255,255,255,0.06);
    }
    .stTabs [data-baseweb="tab"] {
        background: transparent;
        border-radius: 8px 8px 0 0;
        color: #94a3b8;
        padding: 0.6rem 1.25rem;
        font-family: 'Inter', sans-serif;
        font-weight: 600;
        font-size: 0.8rem;
        text-transform: uppercase;
        letter-spacing: 1px;
        transition: all 0.3s ease;
        border-bottom: 2px solid transparent;
    }
    .stTabs [data-baseweb="tab"]:hover {
        color: #e0e0e0;
        background: rgba(255,255,255,0.04);
    }
    .stTabs [aria-selected="true"] {
        color: #ffffff !important;
        background: rgba(255,255,255,0.04);
        border-bottom: 2px solid transparent;
        border-image: linear-gradient(90deg, #F97316, #EF4444) 1;
    }

    /* ── Keyword chips ── */
    .keyword-chip {
        background: rgba(249,115,22,0.12);
        border: 1px solid rgba(249,115,22,0.2);
        padding: 5px 12px;
        border-radius: 8px;
        margin: 3px;
        display: inline-block;
        font-size: 0.85rem;
        color: #fdba74;
        transition: all 0.3s ease;
    }
    .keyword-chip:hover {
        background: rgba(249,115,22,0.2);
        border-color: rgba(249,115,22,0.4);
    }

    /* ── Expander ── */
    .streamlit-expanderHeader {
        background: rgba(255,255,255,0.03) !important;
        border-radius: 12px;
        transition: all 0.3s ease;
    }

    /* ── Divider ── */
    hr {
        border-color: rgba(255,255,255,0.06) !important;
    }

    /* ── Smooth scrollbar ── */
    ::-webkit-scrollbar { width: 6px; }
    ::-webkit-scrollbar-track { background: #0a0a14; }
    ::-webkit-scrollbar-thumb { background: rgba(255,255,255,0.1); border-radius: 3px; }
    ::-webkit-scrollbar-thumb:hover { background: rgba(255,255,255,0.2); }
    </style>
    """,
    unsafe_allow_html=True,
)

# ---------------------------------------------------------------------------
# Helper: extract text from uploads
# ---------------------------------------------------------------------------

def extract_text_from_pdf(uploaded_file) -> str:
    """Extract text from an uploaded PDF file."""
    from PyPDF2 import PdfReader

    reader = PdfReader(uploaded_file)
    pages = []
    for page in reader.pages:
        text = page.extract_text()
        if text:
            pages.append(text)
    return "\n".join(pages)


def extract_text_from_docx(uploaded_file) -> str:
    """Extract text from an uploaded DOCX file."""
    from docx import Document

    doc = Document(uploaded_file)
    return "\n".join(p.text for p in doc.paragraphs if p.text.strip())


def extract_resume_text(uploaded_file) -> str:
    """Route to the correct extractor based on file type."""
    name = uploaded_file.name.lower()
    if name.endswith(".pdf"):
        return extract_text_from_pdf(uploaded_file)
    elif name.endswith(".docx"):
        return extract_text_from_docx(uploaded_file)
    elif name.endswith(".txt"):
        return uploaded_file.read().decode("utf-8", errors="replace")
    else:
        raise ValueError("Unsupported file type. Please upload a PDF, DOCX, or TXT file.")


# ---------------------------------------------------------------------------
# Helper: build prompts per mode
# ---------------------------------------------------------------------------

MODE_SYSTEM_PROMPTS = {
    "Roast Mode 🔥": (
        "You are ResumeRoast AI in ROAST MODE. You are brutally honest, witty, and "
        "sarcastic -- like a comedy roast for resumes. Point out every weakness, vague "
        "bullet point, buzzword overload, and red flag. Be funny but still useful. "
        "After roasting, give concrete advice so the person actually improves."
    ),
    "Coach Mode 🎯": (
        "You are ResumeRoast AI in COACH MODE. You are an experienced, encouraging "
        "career coach. Give constructive, specific, actionable feedback. Highlight "
        "strengths first, then diplomatically address weaknesses with clear suggestions."
    ),
    "ATS Scanner 🤖": (
        "You are ResumeRoast AI in ATS SCANNER MODE. Analyze the resume like an "
        "Applicant Tracking System would. Focus on keyword optimization, formatting "
        "compatibility, section headings, measurable achievements, and how well the "
        "resume matches the target job role. Identify missing keywords and suggest "
        "additions."
    ),
}


def build_user_prompt(resume_text: str, job_role: str) -> str:
    role_line = f"Target job role: {job_role}\n\n" if job_role else ""
    return (
        f"{role_line}"
        f"Here is the resume text:\n\n---\n{resume_text}\n---\n\n"
        "Respond ONLY with valid JSON (no markdown fences) using this exact schema:\n"
        "{\n"
        '  "overall_score": <int 0-100>,\n'
        '  "summary": "<2-3 sentence overall assessment>",\n'
        '  "sections": [\n'
        '    {"name": "<section name>", "score": <int 0-100>, "feedback": "<feedback>"},\n'
        "    ...\n"
        "  ],\n"
        '  "top_improvements": ["<improvement 1>", ..., "<improvement 5>"],\n'
        '  "ats_keyword_score": <int 0-100>,\n'
        '  "missing_keywords": ["<keyword>", ...]\n'
        "}"
    )


# ---------------------------------------------------------------------------
# Helper: call OpenAI
# ---------------------------------------------------------------------------

def analyze_resume(resume_text: str, mode: str, job_role: str) -> dict:
    """Send the resume to OpenAI and return the parsed JSON analysis."""
    api_key = os.getenv("OPENAI_API_KEY", "").strip()
    if not api_key:
        st.error("OpenAI API key not found. Set the OPENAI_API_KEY environment variable.")
        st.stop()

    client = OpenAI(api_key=api_key)

    response = client.chat.completions.create(
        model="gpt-4o-mini",
        temperature=0.7,
        messages=[
            {"role": "system", "content": MODE_SYSTEM_PROMPTS[mode]},
            {"role": "user", "content": build_user_prompt(resume_text, job_role)},
        ],
    )

    raw = response.choices[0].message.content.strip()
    # Strip markdown code fences if the model wraps them anyway
    raw = re.sub(r"^```(?:json)?\s*", "", raw)
    raw = re.sub(r"\s*```$", "", raw)

    return json.loads(raw)


# ---------------------------------------------------------------------------
# Helper: colour based on score
# ---------------------------------------------------------------------------

def score_color(score: int) -> str:
    if score >= 80:
        return "#22c55e"
    if score >= 50:
        return "#f59e0b"
    return "#ef4444"


def score_emoji(score: int) -> str:
    if score >= 80:
        return "🟢"
    if score >= 60:
        return "🟡"
    if score >= 40:
        return "🟠"
    return "🔴"


# ---------------------------------------------------------------------------
# Helper: build plain-text export
# ---------------------------------------------------------------------------

def build_export_text(result: dict, mode: str) -> str:
    lines = [
        "=" * 60,
        "RESUMERAOST AI - ANALYSIS REPORT",
        f"Mode: {mode}",
        "=" * 60,
        "",
        f"Overall Score: {result['overall_score']} / 100",
        f"ATS Keyword Score: {result.get('ats_keyword_score', 'N/A')} / 100",
        "",
        "SUMMARY",
        "-" * 40,
        result.get("summary", ""),
        "",
        "SECTION BREAKDOWN",
        "-" * 40,
    ]
    for sec in result.get("sections", []):
        lines.append(f"  {sec['name']}: {sec['score']}/100")
        lines.append(f"    {sec['feedback']}")
        lines.append("")

    lines.append("TOP 5 IMPROVEMENTS")
    lines.append("-" * 40)
    for i, imp in enumerate(result.get("top_improvements", []), 1):
        lines.append(f"  {i}. {imp}")

    if result.get("missing_keywords"):
        lines.append("")
        lines.append("MISSING KEYWORDS")
        lines.append("-" * 40)
        lines.append("  " + ", ".join(result["missing_keywords"]))

    lines.append("")
    lines.append("=" * 60)
    lines.append("Generated by ResumeRoast AI | built by Jaswanthi Boyapati")
    lines.append("=" * 60)
    return "\n".join(lines)


# ---------------------------------------------------------------------------
# Sidebar
# ---------------------------------------------------------------------------

with st.sidebar:
    st.markdown("### Settings")

    mode = st.radio(
        "Analysis Mode",
        list(MODE_SYSTEM_PROMPTS.keys()),
        index=0,
        help="Choose how you want your resume reviewed.",
    )

    job_role = st.text_input(
        "Target Job Role",
        placeholder="e.g. Senior Data Engineer",
        help="Providing a target role improves keyword and relevance analysis.",
    )

    st.divider()
    st.markdown(
        "**Built by [Jaswanthi Boyapati](https://linkedin.com/in/jaswanthiboyapati)**"
    )
    st.caption("Powered by OpenAI | Streamlit")


# ---------------------------------------------------------------------------
# Main content
# ---------------------------------------------------------------------------

st.markdown('<h1 class="header-gradient">ResumeRoast AI</h1>', unsafe_allow_html=True)
st.markdown(
    '<p class="tagline">Get your resume roasted by AI before recruiters do.</p>',
    unsafe_allow_html=True,
)

# Upload area
col_upload, col_sample = st.columns([3, 1])

with col_upload:
    uploaded_file = st.file_uploader(
        "Upload your resume",
        type=["pdf", "docx", "txt"],
        help="Supported formats: PDF, DOCX, TXT",
    )

with col_sample:
    st.markdown("<br>", unsafe_allow_html=True)
    use_sample = st.button("Try with sample resume")

# Determine resume text
resume_text: str | None = None

if use_sample:
    sample_path = Path(__file__).parent / "sample_resume.txt"
    if sample_path.exists():
        resume_text = sample_path.read_text()
    else:
        st.warning("Sample resume file not found.")

elif uploaded_file is not None:
    try:
        resume_text = extract_resume_text(uploaded_file)
    except Exception as exc:
        st.error(f"Could not read the file: {exc}")

# Show extracted text in an expander
if resume_text:
    with st.expander("Preview extracted resume text", expanded=False):
        st.text(resume_text[:3000] + ("..." if len(resume_text) > 3000 else ""))

# Analyze button
if resume_text:
    if st.button(f"Analyze with {mode}", use_container_width=True):
        with st.spinner("AI is reviewing your resume..."):
            try:
                result = analyze_resume(resume_text, mode, job_role)
                st.session_state["last_result"] = result
                st.session_state["last_mode"] = mode
            except json.JSONDecodeError:
                st.error(
                    "The AI returned an unexpected format. Please try again."
                )
            except Exception as exc:
                st.error(f"Analysis failed: {exc}")

# ---------------------------------------------------------------------------
# Display results
# ---------------------------------------------------------------------------

if "last_result" in st.session_state:
    result = st.session_state["last_result"]
    active_mode = st.session_state.get("last_mode", mode)

    st.divider()

    # ---- Score cards row ----
    col1, col2, col3 = st.columns(3)

    with col1:
        st.markdown(
            f"""
            <div class="score-card">
                <h2 style="color:{score_color(result['overall_score'])}; font-size:2.5rem;">
                    {result['overall_score']}
                </h2>
                <p style="margin:0; color:#b0b0b0;">Overall Score</p>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with col2:
        ats = result.get("ats_keyword_score", 0)
        st.markdown(
            f"""
            <div class="score-card">
                <h2 style="color:{score_color(ats)}; font-size:2.5rem;">
                    {ats}
                </h2>
                <p style="margin:0; color:#b0b0b0;">ATS Keyword Score</p>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with col3:
        sections = result.get("sections", [])
        avg = (
            round(sum(s["score"] for s in sections) / len(sections))
            if sections
            else 0
        )
        st.markdown(
            f"""
            <div class="score-card">
                <h2 style="color:{score_color(avg)}; font-size:2.5rem;">
                    {avg}
                </h2>
                <p style="margin:0; color:#b0b0b0;">Avg Section Score</p>
            </div>
            """,
            unsafe_allow_html=True,
        )

    # ---- Tabs for details ----
    tab_summary, tab_sections, tab_improvements, tab_keywords = st.tabs(
        ["Summary", "Section Breakdown", "Top Improvements", "Keywords"]
    )

    with tab_summary:
        st.markdown(f"**Mode:** {active_mode}")
        st.markdown(result.get("summary", ""))

    with tab_sections:
        for sec in sections:
            emoji = score_emoji(sec["score"])
            st.markdown(
                f"""
                <div class="section-card">
                    <strong>{emoji} {sec['name']}</strong>
                    &nbsp;&mdash;&nbsp;
                    <span style="color:{score_color(sec['score'])}; font-weight:700;">
                        {sec['score']}/100
                    </span>
                    <br/>
                    <span style="color:#ccc;">{sec['feedback']}</span>
                </div>
                """,
                unsafe_allow_html=True,
            )

    with tab_improvements:
        for i, imp in enumerate(result.get("top_improvements", []), 1):
            st.markdown(f"**{i}.** {imp}")

    with tab_keywords:
        missing = result.get("missing_keywords", [])
        if missing:
            st.markdown("**Missing keywords to consider adding:**")
            cols = st.columns(3)
            for idx, kw in enumerate(missing):
                cols[idx % 3].markdown(
                    f'<span class="keyword-chip">{kw}</span>',
                    unsafe_allow_html=True,
                )
        else:
            st.info("No missing keywords detected -- nice job!")

    # ---- Export ----
    st.divider()
    export_text = build_export_text(result, active_mode)
    st.download_button(
        label="Download Report as TXT",
        data=export_text,
        file_name="resume_roast_report.txt",
        mime="text/plain",
        use_container_width=True,
    )
