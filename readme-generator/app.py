"""
README Generator AI - A Streamlit app to generate professional README.md files.
Built by Jaswanthi Boyapati.
"""

import os
import streamlit as st
from dotenv import load_dotenv
from badges import BADGE_CATEGORIES, format_badges_line

load_dotenv()

# ---------------------------------------------------------------------------
# Page config & custom CSS
# ---------------------------------------------------------------------------

st.set_page_config(
    page_title="README Generator AI",
    page_icon="📝",
    layout="wide",
    initial_sidebar_state="expanded",
)

CUSTOM_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;500;700&family=Inter:wght@400;500;600;700&family=Space+Grotesk:wght@400;500;600;700&display=swap');

:root {
    --bg-primary: #0d1117;
    --bg-secondary: #161b22;
    --bg-tertiary: #21262d;
    --bg-sidebar: #010409;
    --border-color: #30363d;
    --text-primary: #e6edf3;
    --text-secondary: #8b949e;
    --text-heading: #c9d1d9;
    --accent-blue: #58a6ff;
    --accent-green: #3fb950;
    --accent-green-bg: #238636;
    --accent-purple: #bc8cff;
    --accent-orange: #d29922;
    --preview-bg: #f6f8fa;
    --preview-text: #1f2328;
    --preview-border: #d0d7de;
    --radius-sm: 8px;
    --radius-md: 12px;
    --transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
}

/* ---- Global ---- */
.stApp {
    background-color: var(--bg-primary) !important;
    color: var(--text-primary);
    font-family: 'Inter', -apple-system, sans-serif;
}

* { transition: var(--transition); }

/* ---- Scrollbar ---- */
::-webkit-scrollbar { width: 8px; height: 8px; }
::-webkit-scrollbar-track { background: var(--bg-primary); }
::-webkit-scrollbar-thumb { background: var(--bg-tertiary); border-radius: 4px; }
::-webkit-scrollbar-thumb:hover { background: #484f58; }

/* ---- Header / Banner ---- */
.main-header {
    text-align: center;
    padding: 2.5rem 1rem 1.5rem 1rem;
    margin-bottom: 2rem;
    position: relative;
    overflow: hidden;
}

.main-header::before {
    content: '';
    position: absolute;
    top: 0; left: 0; right: 0; bottom: 0;
    background: radial-gradient(ellipse at 50% 0%, rgba(63,185,80,0.08) 0%, transparent 70%),
                radial-gradient(ellipse at 50% 100%, rgba(88,166,255,0.06) 0%, transparent 70%);
    pointer-events: none;
}

.main-header .header-icon {
    font-size: 2.8rem;
    margin-bottom: 0.5rem;
    display: block;
    filter: drop-shadow(0 0 12px rgba(63,185,80,0.4));
}

.main-header h1 {
    font-family: 'Space Grotesk', sans-serif;
    font-weight: 700;
    font-size: 2.8rem;
    letter-spacing: -0.02em;
    margin: 0;
    background: linear-gradient(135deg, #3fb950 0%, #58a6ff 50%, #3fb950 100%);
    background-size: 200% 200%;
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
    animation: gradientShift 4s ease-in-out infinite;
}

@keyframes gradientShift {
    0%, 100% { background-position: 0% 50%; }
    50% { background-position: 100% 50%; }
}

.main-header p {
    color: var(--text-secondary);
    font-family: 'Inter', sans-serif;
    font-size: 1rem;
    font-weight: 400;
    margin-top: 0.4rem;
    letter-spacing: 0.01em;
}

.main-header .header-line {
    display: block;
    width: 60px;
    height: 3px;
    margin: 1rem auto 0 auto;
    border-radius: 2px;
    background: linear-gradient(90deg, #3fb950, #58a6ff);
}

/* ---- Sidebar ---- */
div[data-testid="stSidebar"] {
    background-color: var(--bg-sidebar) !important;
    border-right: 1px solid var(--border-color);
}

div[data-testid="stSidebar"] .stMarkdown h3 {
    font-family: 'Space Grotesk', sans-serif;
    color: var(--text-heading);
    font-size: 0.95rem;
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: 0.06em;
}

div[data-testid="stSidebar"] .stCheckbox label {
    font-family: 'Inter', sans-serif;
    font-size: 0.88rem;
    color: var(--text-secondary);
    transition: var(--transition);
}

div[data-testid="stSidebar"] .stCheckbox label:hover {
    color: var(--text-primary);
}

div[data-testid="stSidebar"] .stCheckbox [data-testid="stCheckbox"] {
    border-radius: 4px;
}

/* ---- Form inputs ---- */
.stTextInput > div > div > input,
.stTextArea > div > div > textarea,
.stSelectbox > div > div {
    background-color: var(--bg-secondary) !important;
    color: var(--text-primary) !important;
    border: 1px solid var(--border-color) !important;
    border-radius: var(--radius-sm) !important;
    font-family: 'Inter', sans-serif;
    font-size: 0.92rem;
    transition: var(--transition);
}

.stTextInput > div > div > input:focus,
.stTextArea > div > div > textarea:focus {
    border-color: var(--accent-blue) !important;
    box-shadow: 0 0 0 3px rgba(88,166,255,0.15) !important;
    outline: none !important;
}

.stSelectbox > div > div:focus-within {
    border-color: var(--accent-blue) !important;
    box-shadow: 0 0 0 3px rgba(88,166,255,0.15) !important;
}

/* ---- Section headers ---- */
.section-header {
    font-family: 'Space Grotesk', sans-serif;
    color: var(--text-heading);
    font-weight: 600;
    font-size: 1.05rem;
    border-bottom: 1px solid var(--border-color);
    padding-bottom: 0.5rem;
    margin-top: 1.4rem;
    position: relative;
    padding-left: 14px;
}

.section-header::before {
    content: '';
    position: absolute;
    left: 0;
    top: 50%;
    transform: translateY(-70%);
    width: 6px;
    height: 6px;
    border-radius: 50%;
    background: var(--accent-blue);
}

/* ---- Badge chips ---- */
.badge-chip {
    display: inline-flex;
    align-items: center;
    background: linear-gradient(135deg, var(--bg-tertiary), var(--bg-secondary));
    border: 1px solid var(--border-color);
    border-radius: 20px;
    padding: 5px 14px;
    margin: 3px;
    font-size: 0.8rem;
    font-family: 'Inter', sans-serif;
    font-weight: 500;
    color: var(--accent-green);
    cursor: pointer;
    transition: var(--transition);
}

.badge-chip:hover {
    border-color: var(--accent-green);
    background: rgba(63,185,80,0.08);
    transform: translateY(-1px);
    box-shadow: 0 2px 8px rgba(63,185,80,0.12);
}

/* ---- Preview area (GitHub-style) ---- */
.preview-container {
    border: 1px solid var(--border-color);
    border-radius: var(--radius-md);
    overflow: hidden;
    margin-top: 1rem;
}

.preview-tab-bar {
    display: flex;
    align-items: center;
    background: var(--bg-secondary);
    border-bottom: 1px solid var(--border-color);
    padding: 0 16px;
    height: 42px;
    gap: 0;
}

.preview-tab-bar .tab-item {
    font-family: 'Inter', sans-serif;
    font-size: 0.82rem;
    font-weight: 500;
    color: var(--text-secondary);
    padding: 10px 16px;
    border-bottom: 2px solid transparent;
    cursor: default;
}

.preview-tab-bar .tab-item.active {
    color: var(--text-primary);
    border-bottom-color: #f78166;
}

.preview-box {
    background-color: var(--preview-bg);
    color: var(--preview-text);
    padding: 2rem 2.5rem;
    font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', 'Noto Sans', Helvetica, Arial, sans-serif;
    font-size: 0.95rem;
    line-height: 1.6;
    min-height: 200px;
}

.preview-box h1, .preview-box h2, .preview-box h3, .preview-box h4 {
    font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', 'Noto Sans', Helvetica, Arial, sans-serif;
    font-weight: 600;
    color: var(--preview-text);
    border-bottom: 1px solid var(--preview-border);
    padding-bottom: 0.3em;
    margin-top: 1.5em;
    margin-bottom: 0.8em;
}

.preview-box code {
    background: #eff1f3;
    border-radius: 4px;
    padding: 2px 6px;
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.85em;
}

.preview-box pre {
    background: #161b22;
    color: #e6edf3;
    border-radius: 8px;
    padding: 16px;
    overflow-x: auto;
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.85rem;
    line-height: 1.5;
}

/* ---- Raw markdown / code area ---- */
.stCode, div[data-testid="stCode"] {
    background-color: var(--bg-secondary) !important;
    border: 1px solid var(--border-color) !important;
    border-radius: var(--radius-md) !important;
}

.stCode pre, div[data-testid="stCode"] pre {
    font-family: 'JetBrains Mono', monospace !important;
    font-size: 0.85rem !important;
    color: #3fb950 !important;
    line-height: 1.6 !important;
}

code, .stCode code {
    font-family: 'JetBrains Mono', monospace !important;
}

/* ---- Tabs (GitHub-style) ---- */
.stTabs [data-baseweb="tab-list"] {
    gap: 0;
    border-bottom: 1px solid var(--border-color);
    background: transparent;
}

.stTabs [data-baseweb="tab"] {
    font-family: 'Inter', sans-serif;
    font-size: 0.88rem;
    font-weight: 500;
    color: var(--text-secondary) !important;
    background: transparent !important;
    border: none !important;
    border-bottom: 2px solid transparent !important;
    padding: 10px 20px !important;
    border-radius: 0 !important;
    transition: var(--transition);
}

.stTabs [data-baseweb="tab"]:hover {
    color: var(--text-primary) !important;
    background: rgba(88,166,255,0.04) !important;
}

.stTabs [aria-selected="true"] {
    color: var(--text-primary) !important;
    border-bottom: 2px solid var(--accent-blue) !important;
}

.stTabs [data-baseweb="tab-highlight"] {
    background-color: var(--accent-blue) !important;
    height: 2px !important;
}

.stTabs [data-baseweb="tab-border"] {
    display: none;
}

/* ---- Buttons - primary (GitHub green) ---- */
.stButton > button {
    background-color: var(--accent-green-bg) !important;
    color: #ffffff !important;
    border: 1px solid rgba(240,246,252,0.1) !important;
    font-family: 'Inter', sans-serif;
    font-weight: 600;
    font-size: 0.88rem;
    border-radius: var(--radius-sm) !important;
    padding: 0.55rem 1.6rem;
    transition: var(--transition);
    box-shadow: 0 1px 3px rgba(0,0,0,0.12);
}

.stButton > button:hover {
    background-color: #2ea043 !important;
    filter: brightness(1.1);
    box-shadow: 0 2px 8px rgba(35,134,54,0.3);
    transform: translateY(-1px);
}

.stButton > button:active {
    transform: translateY(0);
    box-shadow: 0 1px 2px rgba(0,0,0,0.15);
}

/* ---- Download / export buttons (outlined) ---- */
.stDownloadButton > button {
    background: transparent !important;
    color: var(--text-heading) !important;
    border: 1px solid var(--border-color) !important;
    font-family: 'Inter', sans-serif;
    font-weight: 500;
    font-size: 0.85rem;
    border-radius: var(--radius-sm) !important;
    padding: 0.5rem 1.4rem;
    transition: var(--transition);
}

.stDownloadButton > button:hover {
    border-color: var(--accent-blue) !important;
    color: var(--accent-blue) !important;
    background: rgba(88,166,255,0.06) !important;
    transform: translateY(-1px);
    box-shadow: 0 2px 8px rgba(88,166,255,0.12);
}

/* ---- Stat boxes ---- */
.stat-box {
    background: var(--bg-secondary);
    border: 1px solid var(--border-color);
    border-radius: var(--radius-md);
    padding: 1rem;
    text-align: center;
    transition: var(--transition);
}

.stat-box:hover {
    border-color: var(--accent-blue);
    box-shadow: 0 0 0 1px rgba(88,166,255,0.15);
    transform: translateY(-2px);
}

.stat-box h3 {
    color: var(--accent-green);
    margin: 0;
    font-family: 'Space Grotesk', sans-serif;
    font-size: 1.5rem;
    font-weight: 700;
}

.stat-box p {
    color: var(--text-secondary);
    margin: 0.2rem 0 0 0;
    font-family: 'Inter', sans-serif;
    font-size: 0.78rem;
    text-transform: uppercase;
    letter-spacing: 0.06em;
}

/* ---- Template style cards ---- */
.template-card {
    background: linear-gradient(135deg, rgba(22,27,34,0.8), rgba(13,17,23,0.9));
    backdrop-filter: blur(12px);
    border: 1px solid var(--border-color);
    border-radius: var(--radius-md);
    padding: 1.2rem;
    cursor: pointer;
    transition: var(--transition);
    position: relative;
    overflow: hidden;
}

.template-card::before {
    content: '';
    position: absolute;
    inset: 0;
    background: linear-gradient(135deg, rgba(88,166,255,0.03) 0%, transparent 60%);
    pointer-events: none;
}

.template-card:hover {
    border-color: var(--accent-blue);
    transform: translateY(-2px);
    box-shadow: 0 8px 24px rgba(0,0,0,0.3);
}

.template-card.selected {
    border-color: var(--accent-green);
    box-shadow: 0 0 0 1px var(--accent-green), 0 4px 16px rgba(63,185,80,0.15);
}

.template-card .card-icon {
    font-size: 1.6rem;
    margin-bottom: 0.4rem;
}

.template-card .card-title {
    font-family: 'Space Grotesk', sans-serif;
    font-weight: 600;
    font-size: 1rem;
    color: var(--text-primary);
    margin-bottom: 0.3rem;
}

.template-card .card-desc {
    font-family: 'Inter', sans-serif;
    font-size: 0.8rem;
    color: var(--text-secondary);
    line-height: 1.4;
}

/* ---- Expanders ---- */
.streamlit-expanderHeader {
    font-family: 'Inter', sans-serif;
    font-size: 0.9rem;
    font-weight: 500;
    color: var(--text-heading) !important;
    background: var(--bg-secondary) !important;
    border: 1px solid var(--border-color) !important;
    border-radius: var(--radius-sm) !important;
    transition: var(--transition);
}

.streamlit-expanderHeader:hover {
    border-color: var(--accent-blue) !important;
    color: var(--accent-blue) !important;
}

/* ---- Dividers ---- */
hr {
    border-color: var(--border-color) !important;
    opacity: 0.5;
}

/* ---- Spinner ---- */
.stSpinner > div > div {
    border-top-color: var(--accent-green) !important;
}

/* ---- Labels ---- */
.stTextInput label, .stTextArea label, .stSelectbox label, .stCheckbox label {
    font-family: 'Inter', sans-serif !important;
    color: var(--text-heading) !important;
    font-size: 0.88rem !important;
    font-weight: 500 !important;
}

/* ---- Captions ---- */
.stCaption, .stMarkdown small {
    color: var(--text-secondary) !important;
    font-family: 'Inter', sans-serif;
}

/* ---- Info / Warning / Error boxes ---- */
.stAlert {
    border-radius: var(--radius-sm) !important;
    font-family: 'Inter', sans-serif;
}
</style>
"""

st.markdown(CUSTOM_CSS, unsafe_allow_html=True)

# ---------------------------------------------------------------------------
# Template definitions
# ---------------------------------------------------------------------------

TEMPLATE_STYLES = {
    "Minimal": {
        "description": "Clean and concise - just the essentials.",
        "sections": [
            "title_badges", "description", "installation", "usage", "license",
        ],
    },
    "Standard": {
        "description": "Balanced README for most open-source projects.",
        "sections": [
            "title_badges", "description", "table_of_contents", "features",
            "tech_stack", "installation", "usage", "contributing", "license", "author",
        ],
    },
    "Detailed": {
        "description": "Comprehensive README with all common sections.",
        "sections": [
            "title_badges", "description", "table_of_contents", "features",
            "tech_stack", "prerequisites", "installation", "usage",
            "api_reference", "configuration", "contributing", "license", "author",
        ],
    },
    "Enterprise": {
        "description": "Full documentation-grade README for production projects.",
        "sections": [
            "title_badges", "description", "table_of_contents", "features",
            "tech_stack", "prerequisites", "installation", "usage",
            "api_reference", "configuration", "contributing", "license", "author",
        ],
    },
}

ALL_SECTIONS = {
    "title_badges": "Title & Badges",
    "description": "Description",
    "table_of_contents": "Table of Contents",
    "features": "Features",
    "tech_stack": "Tech Stack",
    "prerequisites": "Prerequisites",
    "installation": "Installation",
    "usage": "Usage / Examples",
    "api_reference": "API Reference",
    "configuration": "Configuration",
    "contributing": "Contributing",
    "license": "License",
    "author": "Author",
}

LICENSE_OPTIONS = [
    "MIT", "Apache 2.0", "GPL v3", "BSD 3-Clause", "ISC", "Unlicense", "None",
]

TECH_STACK_OPTIONS = {
    "Languages": ["Python", "JavaScript", "TypeScript", "Go", "Rust", "Java", "C++"],
    "Frontend": ["React", "Vue.js", "Angular", "Svelte", "Next.js", "HTML/CSS"],
    "Backend": ["FastAPI", "Flask", "Django", "Express.js", "Spring Boot", "Node.js"],
    "Database": ["PostgreSQL", "MySQL", "MongoDB", "Redis", "SQLite", "DynamoDB"],
    "Cloud & DevOps": ["AWS", "GCP", "Azure", "Docker", "Kubernetes", "Terraform", "GitHub Actions"],
    "AI / ML": ["OpenAI", "LangChain", "PyTorch", "TensorFlow", "Hugging Face", "scikit-learn"],
}

# ---------------------------------------------------------------------------
# Session state defaults
# ---------------------------------------------------------------------------

defaults = {
    "project_name": "",
    "project_description": "",
    "selected_tech": [],
    "features_text": "",
    "installation_text": "",
    "usage_text": "",
    "api_endpoints_text": "",
    "config_text": "",
    "prerequisites_text": "",
    "license_choice": "MIT",
    "author_name": "",
    "author_github": "",
    "author_email": "",
    "selected_badges": [],
    "generated_readme": "",
    "template_style": "Standard",
    "ai_input": "",
}

for key, val in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = val

# ---------------------------------------------------------------------------
# Sidebar - section toggles & template selector
# ---------------------------------------------------------------------------

with st.sidebar:
    st.markdown("### Template Style")
    template = st.selectbox(
        "Choose a template",
        list(TEMPLATE_STYLES.keys()),
        index=list(TEMPLATE_STYLES.keys()).index(st.session_state.template_style),
        key="template_select",
    )
    st.session_state.template_style = template
    st.caption(TEMPLATE_STYLES[template]["description"])

    st.markdown("---")
    st.markdown("### Section Toggles")
    st.caption("Enable or disable individual sections.")

    enabled_sections = {}
    template_sections = TEMPLATE_STYLES[template]["sections"]
    for key, label in ALL_SECTIONS.items():
        default_on = key in template_sections
        enabled_sections[key] = st.checkbox(label, value=default_on, key=f"toggle_{key}")

    st.markdown("---")
    st.markdown("### OpenAI API Key")
    api_key_input = st.text_input(
        "Paste your key (for AI mode)",
        type="password",
        value=os.getenv("OPENAI_API_KEY", ""),
        key="api_key_sidebar",
    )

    st.markdown("---")
    st.markdown(
        "<div style='text-align:center;color:#8b949e;font-size:0.78rem;'>"
        "Built by <b>Jaswanthi Boyapati</b></div>",
        unsafe_allow_html=True,
    )

# ---------------------------------------------------------------------------
# Header
# ---------------------------------------------------------------------------

st.markdown(
    """
    <div class='main-header'>
        <span class='header-icon'>📄</span>
        <h1>README Generator AI</h1>
        <p>Generate professional, badge-rich README files in seconds.</p>
        <span class='header-line'></span>
    </div>
    """,
    unsafe_allow_html=True,
)

# ---------------------------------------------------------------------------
# Input mode tabs
# ---------------------------------------------------------------------------

manual_tab, ai_tab = st.tabs(["Manual Mode", "AI-Powered Mode"])

# ========================= MANUAL TAB =====================================

with manual_tab:
    col_form, col_preview = st.columns([1, 1], gap="large")

    with col_form:
        # -- Project basics --------------------------------------------------
        st.markdown("<h4 class='section-header'>Project Info</h4>", unsafe_allow_html=True)
        st.session_state.project_name = st.text_input("Project Name", st.session_state.project_name)
        st.session_state.project_description = st.text_area(
            "Short Description", st.session_state.project_description, height=80,
        )

        # -- Tech stack -------------------------------------------------------
        st.markdown("<h4 class='section-header'>Tech Stack</h4>", unsafe_allow_html=True)
        selected_tech = []
        for cat, items in TECH_STACK_OPTIONS.items():
            with st.expander(cat):
                for item in items:
                    if st.checkbox(item, key=f"tech_{item}"):
                        selected_tech.append(item)
        st.session_state.selected_tech = selected_tech

        # -- Features ---------------------------------------------------------
        st.markdown("<h4 class='section-header'>Features</h4>", unsafe_allow_html=True)
        st.session_state.features_text = st.text_area(
            "One feature per line",
            st.session_state.features_text,
            height=120,
            placeholder="Real-time preview\nAI-powered generation\nBadge selector",
        )

        # -- Prerequisites ----------------------------------------------------
        st.markdown("<h4 class='section-header'>Prerequisites</h4>", unsafe_allow_html=True)
        st.session_state.prerequisites_text = st.text_area(
            "One prerequisite per line",
            st.session_state.prerequisites_text,
            height=80,
            placeholder="Python 3.9+\nNode.js 18+",
        )

        # -- Installation -----------------------------------------------------
        st.markdown("<h4 class='section-header'>Installation</h4>", unsafe_allow_html=True)
        st.session_state.installation_text = st.text_area(
            "Installation steps (shell commands or instructions)",
            st.session_state.installation_text,
            height=120,
            placeholder="git clone https://github.com/user/repo.git\ncd repo\npip install -r requirements.txt",
        )

        # -- Usage / Examples -------------------------------------------------
        st.markdown("<h4 class='section-header'>Usage / Examples</h4>", unsafe_allow_html=True)
        st.session_state.usage_text = st.text_area(
            "Usage examples or code snippets",
            st.session_state.usage_text,
            height=120,
            placeholder="streamlit run app.py",
        )

        # -- API Reference ----------------------------------------------------
        st.markdown("<h4 class='section-header'>API Reference</h4>", unsafe_allow_html=True)
        st.session_state.api_endpoints_text = st.text_area(
            "API endpoints (method path - description), one per line",
            st.session_state.api_endpoints_text,
            height=100,
            placeholder="GET /api/health - Health check\nPOST /api/generate - Generate README",
        )

        # -- Configuration ----------------------------------------------------
        st.markdown("<h4 class='section-header'>Configuration</h4>", unsafe_allow_html=True)
        st.session_state.config_text = st.text_area(
            "Environment variables or config details",
            st.session_state.config_text,
            height=80,
            placeholder="OPENAI_API_KEY=your-key-here\nPORT=8501",
        )

        # -- License & Author -------------------------------------------------
        st.markdown("<h4 class='section-header'>License & Author</h4>", unsafe_allow_html=True)
        st.session_state.license_choice = st.selectbox("License", LICENSE_OPTIONS, index=LICENSE_OPTIONS.index(st.session_state.license_choice))
        st.session_state.author_name = st.text_input("Author Name", st.session_state.author_name)
        st.session_state.author_github = st.text_input("GitHub Username", st.session_state.author_github, placeholder="username")
        st.session_state.author_email = st.text_input("Email (optional)", st.session_state.author_email)

        # -- Badge selector ---------------------------------------------------
        st.markdown("<h4 class='section-header'>Badges</h4>", unsafe_allow_html=True)
        selected_badges = []
        for cat, badges in BADGE_CATEGORIES.items():
            with st.expander(cat):
                for badge in badges:
                    if st.checkbox(badge["label"], key=f"badge_{cat}_{badge['label']}"):
                        selected_badges.append(badge)
        st.session_state.selected_badges = selected_badges

    # -- Build README from manual input --------------------------------------

    def build_readme_manual():
        s = st.session_state
        sections = []
        style = s.template_style

        # Title & badges
        if enabled_sections.get("title_badges"):
            title_line = f"# {s.project_name or 'Project Name'}"
            if s.selected_badges:
                badge_line = format_badges_line(s.selected_badges)
                sections.append(f"{title_line}\n\n{badge_line}")
            else:
                sections.append(title_line)

        # Description
        if enabled_sections.get("description") and s.project_description:
            sections.append(f"\n## Description\n\n{s.project_description}")

        # Table of contents
        if enabled_sections.get("table_of_contents"):
            toc_items = []
            mapping = [
                ("features", "Features"), ("tech_stack", "Tech Stack"),
                ("prerequisites", "Prerequisites"), ("installation", "Installation"),
                ("usage", "Usage"), ("api_reference", "API Reference"),
                ("configuration", "Configuration"), ("contributing", "Contributing"),
                ("license", "License"), ("author", "Author"),
            ]
            for key, label in mapping:
                if enabled_sections.get(key):
                    anchor = label.lower().replace(" ", "-").replace("/", "")
                    toc_items.append(f"- [{label}](#{anchor})")
            if toc_items:
                sections.append("\n## Table of Contents\n\n" + "\n".join(toc_items))

        # Features
        if enabled_sections.get("features") and s.features_text.strip():
            features = [f.strip() for f in s.features_text.strip().splitlines() if f.strip()]
            bullet_list = "\n".join(f"- {f}" for f in features)
            sections.append(f"\n## Features\n\n{bullet_list}")

        # Tech stack
        if enabled_sections.get("tech_stack") and s.selected_tech:
            tech_list = "\n".join(f"- {t}" for t in s.selected_tech)
            if style == "Enterprise":
                tech_table = "| Technology | Purpose |\n|---|---|\n"
                tech_table += "\n".join(f"| {t} | - |" for t in s.selected_tech)
                sections.append(f"\n## Tech Stack\n\n{tech_table}")
            else:
                sections.append(f"\n## Tech Stack\n\n{tech_list}")

        # Prerequisites
        if enabled_sections.get("prerequisites") and s.prerequisites_text.strip():
            prereqs = [p.strip() for p in s.prerequisites_text.strip().splitlines() if p.strip()]
            prereq_list = "\n".join(f"- {p}" for p in prereqs)
            sections.append(f"\n## Prerequisites\n\n{prereq_list}")

        # Installation
        if enabled_sections.get("installation") and s.installation_text.strip():
            install_block = f"```bash\n{s.installation_text.strip()}\n```"
            sections.append(f"\n## Installation\n\n{install_block}")

        # Usage
        if enabled_sections.get("usage") and s.usage_text.strip():
            usage_block = f"```bash\n{s.usage_text.strip()}\n```"
            sections.append(f"\n## Usage\n\n{usage_block}")

        # API Reference
        if enabled_sections.get("api_reference") and s.api_endpoints_text.strip():
            lines = [l.strip() for l in s.api_endpoints_text.strip().splitlines() if l.strip()]
            api_table = "| Method | Endpoint | Description |\n|---|---|---|\n"
            for line in lines:
                parts = line.split(" ", 2)
                if len(parts) >= 2:
                    method = parts[0]
                    rest = parts[1] if len(parts) == 2 else parts[1]
                    desc = parts[2].lstrip("- ").strip() if len(parts) == 3 else ""
                    api_table += f"| `{method}` | `{rest}` | {desc} |\n"
                else:
                    api_table += f"| | `{line}` | |\n"
            sections.append(f"\n## API Reference\n\n{api_table}")

        # Configuration
        if enabled_sections.get("configuration") and s.config_text.strip():
            config_block = f"```env\n{s.config_text.strip()}\n```"
            sections.append(f"\n## Configuration\n\n{config_block}")

        # Contributing
        if enabled_sections.get("contributing"):
            contributing = (
                "\n## Contributing\n\n"
                "Contributions are welcome! Please follow these steps:\n\n"
                "1. Fork the repository\n"
                "2. Create a feature branch (`git checkout -b feature/amazing-feature`)\n"
                "3. Commit your changes (`git commit -m 'Add amazing feature'`)\n"
                "4. Push to the branch (`git push origin feature/amazing-feature`)\n"
                "5. Open a Pull Request"
            )
            sections.append(contributing)

        # License
        if enabled_sections.get("license") and s.license_choice != "None":
            sections.append(f"\n## License\n\nThis project is licensed under the {s.license_choice} License.")

        # Author
        if enabled_sections.get("author") and s.author_name:
            author_section = f"\n## Author\n\n**{s.author_name}**"
            if s.author_github:
                author_section += f"\n- GitHub: [@{s.author_github}](https://github.com/{s.author_github})"
            if s.author_email:
                author_section += f"\n- Email: {s.author_email}"
            sections.append(author_section)

        return "\n".join(sections)

    # -- Preview column -------------------------------------------------------
    with col_preview:
        st.markdown("<h4 class='section-header'>Live Preview</h4>", unsafe_allow_html=True)

        readme_content = build_readme_manual()
        st.session_state.generated_readme = readme_content

        preview_tab, raw_tab = st.tabs(["Rendered", "Raw Markdown"])

        with preview_tab:
            st.markdown(f"<div class='preview-box'>{''}</div>", unsafe_allow_html=True)
            st.markdown(readme_content)

        with raw_tab:
            st.code(readme_content, language="markdown")

        # Stats
        word_count = len(readme_content.split())
        line_count = readme_content.count("\n") + 1
        section_count = readme_content.count("\n## ")

        c1, c2, c3 = st.columns(3)
        with c1:
            st.markdown(f"<div class='stat-box'><h3>{word_count}</h3><p>words</p></div>", unsafe_allow_html=True)
        with c2:
            st.markdown(f"<div class='stat-box'><h3>{line_count}</h3><p>lines</p></div>", unsafe_allow_html=True)
        with c3:
            st.markdown(f"<div class='stat-box'><h3>{section_count}</h3><p>sections</p></div>", unsafe_allow_html=True)

        # Export buttons
        st.markdown("---")
        exp1, exp2 = st.columns(2)
        with exp1:
            st.download_button(
                label="Download .md",
                data=readme_content,
                file_name="README.md",
                mime="text/markdown",
            )
        with exp2:
            if st.button("Copy to Clipboard", key="copy_manual"):
                st.code(readme_content, language="markdown")
                st.info("Select all text above and copy (Ctrl/Cmd+C).")


# ========================= AI TAB =========================================

with ai_tab:
    st.markdown("<h4 class='section-header'>AI-Powered README Generation</h4>", unsafe_allow_html=True)
    st.caption("Paste a project description, repository summary, or code snippet and let AI generate a full README.")

    ai_col_input, ai_col_output = st.columns([1, 1], gap="large")

    with ai_col_input:
        ai_input = st.text_area(
            "Project description or code snippet",
            height=300,
            placeholder=(
                "Describe your project here...\n\n"
                "Example: A FastAPI microservice that uses OpenAI to summarize "
                "Slack messages and store results in PostgreSQL. Deployed on AWS ECS "
                "with Docker. Features include real-time summarization, webhook "
                "integration, and a React dashboard."
            ),
            key="ai_input_area",
        )

        ai_template = st.selectbox(
            "Output template style",
            ["Standard", "Minimal", "Detailed", "Enterprise"],
            key="ai_template",
        )

        generate_btn = st.button("Generate README with AI", key="ai_generate", type="primary")

    with ai_col_output:
        st.markdown("<h4 class='section-header'>AI Output</h4>", unsafe_allow_html=True)

        if generate_btn:
            api_key = api_key_input or os.getenv("OPENAI_API_KEY", "")
            if not api_key:
                st.error("Please provide an OpenAI API key in the sidebar to use AI mode.")
            elif not ai_input.strip():
                st.warning("Please enter a project description or code snippet.")
            else:
                try:
                    from openai import OpenAI

                    client = OpenAI(api_key=api_key)

                    system_prompt = (
                        "You are an expert technical writer. Generate a professional README.md "
                        "in Markdown format based on the user's project description. "
                        f"Use a '{ai_template}' style. "
                        "Include these sections as appropriate: "
                        "Title with shields.io badges, Description, Table of Contents, Features, "
                        "Tech Stack, Prerequisites, Installation, Usage/Examples, API Reference "
                        "(if applicable), Configuration, Contributing guidelines, License (default MIT), "
                        "and Author section. Use proper Markdown formatting with code blocks, "
                        "tables, and bullet points. Make the README look polished and professional. "
                        "Output ONLY the Markdown content, nothing else."
                    )

                    with st.spinner("Generating README..."):
                        response = client.chat.completions.create(
                            model="gpt-4o-mini",
                            messages=[
                                {"role": "system", "content": system_prompt},
                                {"role": "user", "content": ai_input.strip()},
                            ],
                            temperature=0.7,
                            max_tokens=4000,
                        )
                        ai_readme = response.choices[0].message.content
                        st.session_state.generated_readme = ai_readme

                except ImportError:
                    st.error("OpenAI package not installed. Run: `pip install openai`")
                except Exception as e:
                    st.error(f"Error: {e}")

        # Display AI output
        if st.session_state.generated_readme and generate_btn:
            ai_preview_tab, ai_raw_tab = st.tabs(["Rendered", "Raw Markdown"])
            with ai_preview_tab:
                st.markdown(st.session_state.generated_readme)
            with ai_raw_tab:
                st.code(st.session_state.generated_readme, language="markdown")

            st.markdown("---")
            ae1, ae2 = st.columns(2)
            with ae1:
                st.download_button(
                    label="Download .md",
                    data=st.session_state.generated_readme,
                    file_name="README.md",
                    mime="text/markdown",
                    key="ai_download",
                )
            with ae2:
                if st.button("Copy to Clipboard", key="copy_ai"):
                    st.code(st.session_state.generated_readme, language="markdown")
                    st.info("Select all text above and copy (Ctrl/Cmd+C).")
        elif not generate_btn:
            st.markdown(
                "<div style='color:#8b949e; text-align:center; padding:4rem 1rem;'>"
                "Your AI-generated README will appear here.<br>"
                "Fill in the description on the left and click <b>Generate</b>."
                "</div>",
                unsafe_allow_html=True,
            )
