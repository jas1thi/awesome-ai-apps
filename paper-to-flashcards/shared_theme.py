"""
Shared premium pastel theme for all AutoResearch Hub apps.
Import and call inject_theme() at the top of any Streamlit app.
"""

PREMIUM_CSS = """
<style>
/* ==============================================
   PASTEL PROFESSIONAL THEME - AutoResearch Suite
   ============================================== */

/* --- Google Fonts --- */
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@300;400;500;600;700&family=Space+Grotesk:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500&display=swap');

/* --- Global --- */
.stApp {
    background: linear-gradient(160deg, #faf8ff 0%, #f0f4ff 30%, #fdf2f8 60%, #f0fdf4 100%) !important;
    color: #1e293b;
}

/* Hide Streamlit chrome */
#MainMenu {visibility: hidden;}
header {visibility: hidden;}
footer {visibility: hidden;}

/* --- Typography --- */
h1, h2, h3, h4, h5, h6 {
    font-family: 'Space Grotesk', -apple-system, sans-serif !important;
    color: #1e293b !important;
}
p, span, div, label, li {
    font-family: 'DM Sans', -apple-system, sans-serif !important;
    color: #334155;
}
code, pre, .stCode {
    font-family: 'JetBrains Mono', monospace !important;
}

/* --- App Header --- */
.app-header {
    text-align: center;
    padding: 2rem 0 1.5rem 0;
    margin-bottom: 1.5rem;
}
.app-title {
    font-family: 'Space Grotesk', sans-serif !important;
    font-size: 2.6rem;
    font-weight: 700;
    letter-spacing: -0.02em;
    color: #1e293b;
    -webkit-text-fill-color: #1e293b;
    margin: 0;
    line-height: 1.2;
}
.app-subtitle {
    font-size: 1.05rem;
    color: #64748b;
    margin-top: 6px;
    font-weight: 400;
    letter-spacing: 0.01em;
}
.app-divider {
    width: 60px;
    height: 4px;
    border-radius: 4px;
    margin: 14px auto 0 auto;
}

/* Theme color variants for the divider & title accent */
.theme-default .app-divider { background: linear-gradient(90deg, #818cf8, #c084fc); }
.theme-job .app-divider { background: linear-gradient(90deg, #60a5fa, #818cf8); }
.theme-job .app-title { color: #1e40af !important; -webkit-text-fill-color: #1e40af !important; }
.theme-learning .app-divider { background: linear-gradient(90deg, #f59e0b, #f97316); }
.theme-learning .app-title { color: #92400e !important; -webkit-text-fill-color: #92400e !important; }
.theme-finance .app-divider { background: linear-gradient(90deg, #34d399, #2dd4bf); }
.theme-finance .app-title { color: #065f46 !important; -webkit-text-fill-color: #065f46 !important; }
.theme-creative .app-divider { background: linear-gradient(90deg, #f472b6, #c084fc); }
.theme-creative .app-title { color: #86198f !important; -webkit-text-fill-color: #86198f !important; }

/* --- Cards --- */
.glass-card {
    background: rgba(255, 255, 255, 0.75);
    backdrop-filter: blur(12px);
    -webkit-backdrop-filter: blur(12px);
    border: 1px solid rgba(148, 163, 184, 0.2);
    border-radius: 16px;
    padding: 24px;
    margin-bottom: 16px;
    box-shadow: 0 1px 3px rgba(0,0,0,0.04), 0 4px 12px rgba(0,0,0,0.03);
    transition: all 0.25s ease;
}
.glass-card:hover {
    box-shadow: 0 4px 20px rgba(99, 102, 241, 0.08), 0 1px 3px rgba(0,0,0,0.04);
    transform: translateY(-1px);
}
.accent-card {
    background: linear-gradient(135deg, #ede9fe, #e0e7ff, #fce7f3);
    border: 1px solid rgba(196, 181, 253, 0.4);
    border-radius: 16px;
    padding: 24px;
    margin-bottom: 16px;
}

/* --- Stat Cards --- */
.stat-card {
    background: white;
    border: 1px solid #e2e8f0;
    border-radius: 14px;
    padding: 20px;
    text-align: center;
    box-shadow: 0 1px 3px rgba(0,0,0,0.04);
    transition: all 0.25s ease;
}
.stat-card:hover {
    border-color: #c7d2fe;
    box-shadow: 0 4px 16px rgba(99, 102, 241, 0.08);
}
.stat-value {
    font-family: 'Space Grotesk', sans-serif !important;
    font-size: 2rem;
    font-weight: 700;
    color: #4f46e5;
    margin: 4px 0;
}
.stat-label {
    font-size: 0.78rem;
    color: #94a3b8;
    text-transform: uppercase;
    letter-spacing: 0.1em;
    font-weight: 600;
}

/* --- Badges --- */
.badge {
    display: inline-block;
    padding: 4px 14px;
    border-radius: 20px;
    font-size: 0.75rem;
    font-weight: 600;
    letter-spacing: 0.03em;
}
.badge-purple { background: #ede9fe; color: #7c3aed; }
.badge-blue { background: #dbeafe; color: #2563eb; }
.badge-green { background: #dcfce7; color: #16a34a; }
.badge-red { background: #fee2e2; color: #dc2626; }
.badge-amber { background: #fef3c7; color: #d97706; }

/* --- Sidebar --- */
[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #ffffff 0%, #f8fafc 100%) !important;
    border-right: 1px solid #e2e8f0 !important;
}
[data-testid="stSidebar"] [data-testid="stMarkdown"] h3 {
    color: #6366f1 !important;
    font-family: 'Space Grotesk', sans-serif !important;
    font-size: 0.78rem !important;
    text-transform: uppercase;
    letter-spacing: 0.1em;
    font-weight: 700;
}

/* --- Inputs --- */
.stTextInput > div > div > input,
.stTextArea > div > div > textarea {
    background: #ffffff !important;
    border: 1.5px solid #e2e8f0 !important;
    border-radius: 12px !important;
    color: #1e293b !important;
    font-family: 'DM Sans', sans-serif !important;
    padding: 12px 16px !important;
    transition: all 0.2s ease !important;
    box-shadow: 0 1px 2px rgba(0,0,0,0.03) !important;
}
.stTextInput > div > div > input:focus,
.stTextArea > div > div > textarea:focus {
    border-color: #818cf8 !important;
    box-shadow: 0 0 0 3px rgba(129, 140, 248, 0.12) !important;
}
.stTextInput > div > div > input::placeholder,
.stTextArea > div > div > textarea::placeholder {
    color: #94a3b8 !important;
}

/* --- Select boxes --- */
.stSelectbox > div > div {
    background: #ffffff !important;
    border: 1.5px solid #e2e8f0 !important;
    border-radius: 12px !important;
    box-shadow: 0 1px 2px rgba(0,0,0,0.03) !important;
}

/* --- Buttons --- */
.stButton > button {
    background: linear-gradient(135deg, #818cf8, #a78bfa) !important;
    color: white !important;
    border: none !important;
    border-radius: 12px !important;
    font-weight: 600 !important;
    font-family: 'DM Sans', sans-serif !important;
    letter-spacing: 0.01em !important;
    padding: 10px 24px !important;
    box-shadow: 0 2px 8px rgba(129, 140, 248, 0.25) !important;
    transition: all 0.25s ease !important;
}
.stButton > button:hover {
    background: linear-gradient(135deg, #6366f1, #8b5cf6) !important;
    box-shadow: 0 4px 16px rgba(99, 102, 241, 0.35) !important;
    transform: translateY(-1px) !important;
}
.stButton > button[kind="primary"] {
    background: linear-gradient(135deg, #6366f1, #8b5cf6) !important;
    font-size: 0.95rem !important;
    padding: 12px 32px !important;
    box-shadow: 0 4px 14px rgba(99, 102, 241, 0.3) !important;
}

/* --- Download Button --- */
.stDownloadButton > button {
    background: white !important;
    color: #6366f1 !important;
    border: 1.5px solid #c7d2fe !important;
    border-radius: 12px !important;
    font-weight: 600 !important;
    box-shadow: 0 1px 3px rgba(0,0,0,0.04) !important;
    transition: all 0.25s ease !important;
}
.stDownloadButton > button:hover {
    background: #eef2ff !important;
    border-color: #818cf8 !important;
    color: #4f46e5 !important;
}

/* --- Tabs --- */
.stTabs [data-baseweb="tab-list"] {
    background: white;
    border-radius: 14px;
    padding: 5px;
    gap: 4px;
    border: 1px solid #e2e8f0;
    box-shadow: 0 1px 3px rgba(0,0,0,0.03);
}
.stTabs [data-baseweb="tab"] {
    background: transparent;
    border-radius: 10px;
    color: #64748b;
    font-weight: 600;
    font-size: 0.88rem;
    padding: 10px 20px;
    transition: all 0.2s ease;
    font-family: 'DM Sans', sans-serif;
}
.stTabs [aria-selected="true"] {
    background: linear-gradient(135deg, #eef2ff, #ede9fe) !important;
    color: #4f46e5 !important;
}

/* --- Metrics --- */
div[data-testid="stMetric"] {
    background: white;
    border: 1px solid #e2e8f0;
    border-radius: 14px;
    padding: 18px;
    box-shadow: 0 1px 3px rgba(0,0,0,0.04);
}
div[data-testid="stMetric"] label {
    color: #94a3b8 !important;
    font-size: 0.78rem !important;
    text-transform: uppercase;
    letter-spacing: 0.08em;
}
div[data-testid="stMetric"] [data-testid="stMetricValue"] {
    color: #1e293b !important;
    font-weight: 700 !important;
    font-family: 'Space Grotesk', sans-serif !important;
}

/* --- Expanders --- */
.streamlit-expanderHeader {
    background: white !important;
    border: 1px solid #e2e8f0 !important;
    border-radius: 12px !important;
    color: #334155 !important;
    font-weight: 600 !important;
}

/* --- Chat Messages --- */
.stChatMessage {
    background: white !important;
    border: 1px solid #e2e8f0 !important;
    border-radius: 16px !important;
    padding: 16px !important;
    box-shadow: 0 1px 3px rgba(0,0,0,0.03) !important;
}

/* --- Status Widget --- */
div[data-testid="stStatusWidget"] {
    background: white !important;
    border: 1px solid #e2e8f0 !important;
    border-radius: 14px !important;
    box-shadow: 0 1px 3px rgba(0,0,0,0.04) !important;
}

/* --- Alerts --- */
.stAlert { border-radius: 12px !important; }

/* --- Slider --- */
.stSlider > div > div > div > div {
    background: #818cf8 !important;
}

/* --- Checkbox --- */
.stCheckbox label span { color: #475569 !important; }

/* --- DataFrame --- */
.stDataFrame {
    border-radius: 14px !important;
    overflow: hidden;
    box-shadow: 0 1px 3px rgba(0,0,0,0.04);
}

/* --- Progress Bar --- */
.stProgress > div > div > div {
    background: linear-gradient(90deg, #818cf8, #c084fc) !important;
    border-radius: 10px !important;
}

/* --- File Uploader --- */
[data-testid="stFileUploader"] {
    background: white;
    border: 2px dashed #cbd5e1;
    border-radius: 16px;
    padding: 12px;
    transition: border-color 0.2s ease;
}
[data-testid="stFileUploader"]:hover {
    border-color: #818cf8;
}

/* --- Dividers --- */
hr {
    border-color: #e2e8f0 !important;
    margin: 1.5rem 0 !important;
}

/* --- Scrollbar --- */
::-webkit-scrollbar { width: 6px; height: 6px; }
::-webkit-scrollbar-track { background: #f8fafc; }
::-webkit-scrollbar-thumb { background: #cbd5e1; border-radius: 3px; }
::-webkit-scrollbar-thumb:hover { background: #94a3b8; }

/* --- Multi-select --- */
.stMultiSelect > div {
    background: white !important;
    border: 1.5px solid #e2e8f0 !important;
    border-radius: 12px !important;
}

/* --- Utility Classes --- */
.text-gradient {
    background: linear-gradient(135deg, #6366f1, #a855f7);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    font-weight: 700;
}
.text-muted { color: #94a3b8; }
.text-dark { color: #1e293b; }
.text-center { text-align: center; }
.mt-0 { margin-top: 0; }
.mb-0 { margin-bottom: 0; }
.mb-1 { margin-bottom: 8px; }
.mb-2 { margin-bottom: 16px; }
.mb-3 { margin-bottom: 24px; }

/* --- Smooth Animation --- */
@keyframes fadeInUp {
    from { opacity: 0; transform: translateY(16px); }
    to { opacity: 1; transform: translateY(0); }
}
.animate-in {
    animation: fadeInUp 0.4s ease-out;
}

/* --- Section Headers --- */
h2 {
    font-family: 'Space Grotesk', sans-serif !important;
    font-size: 1.5rem !important;
    font-weight: 600 !important;
    color: #1e293b !important;
    margin-top: 1.5rem !important;
    margin-bottom: 0.5rem !important;
}
h3 {
    font-size: 1.15rem !important;
    font-weight: 600 !important;
    color: #334155 !important;
}

/* --- Markdown Text --- */
.stMarkdown {
    color: #334155;
    line-height: 1.7;
}

/* Code blocks */
.stCodeBlock {
    border-radius: 12px !important;
    border: 1px solid #e2e8f0 !important;
}
</style>
"""


def inject_theme():
    """Call this at the top of your Streamlit app to inject the premium pastel theme."""
    import streamlit as st
    st.markdown(PREMIUM_CSS, unsafe_allow_html=True)


def app_header(title: str, subtitle: str, theme: str = ""):
    """Render a styled app header with pastel accent divider."""
    import streamlit as st
    theme_class = f"theme-{theme}" if theme else "theme-default"
    st.markdown(f'''
    <div class="app-header {theme_class} animate-in">
        <p class="app-title">{title}</p>
        <p class="app-subtitle">{subtitle}</p>
        <div class="app-divider"></div>
    </div>
    ''', unsafe_allow_html=True)


def stat_card(label: str, value: str):
    """Render a stat card."""
    import streamlit as st
    st.markdown(f'''
    <div class="stat-card">
        <div class="stat-label">{label}</div>
        <div class="stat-value">{value}</div>
    </div>
    ''', unsafe_allow_html=True)


def glass_card(content: str):
    """Render content in a glass card."""
    import streamlit as st
    st.markdown(f'<div class="glass-card">{content}</div>', unsafe_allow_html=True)


def badge(text: str, color: str = "purple"):
    """Return HTML for a badge. Color: purple, blue, green, red, amber."""
    return f'<span class="badge badge-{color}">{text}</span>'
