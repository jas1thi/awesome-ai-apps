"""
Regex Wizard - AI-Powered Regex Generator & Explainer
Built by Jaswanthi Boyapati
"""

import re
import os
import streamlit as st
from dotenv import load_dotenv
from common_patterns import COMMON_PATTERNS, CHEAT_SHEET

load_dotenv()

# ---------- Page Config ----------
st.set_page_config(
    page_title="Regex Wizard",
    page_icon="🧙",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ---------- Custom CSS ----------
st.markdown("""
<link href="https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;600;700&family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap" rel="stylesheet">
<style>
    /* ===== Animated gradient keyframes ===== */
    @keyframes headerGradientShift {
        0%   { background-position: 0% 50%; }
        50%  { background-position: 100% 50%; }
        100% { background-position: 0% 50%; }
    }
    @keyframes dividerSlide {
        0%   { background-position: 0% 50%; }
        100% { background-position: 200% 50%; }
    }
    @keyframes glowPulse {
        0%, 100% { opacity: 0.6; }
        50%      { opacity: 1; }
    }

    /* ===== Base / Root ===== */
    :root {
        --purple-dark: #2D1B69;
        --purple-mid: #6C3FC5;
        --purple-light: #A78BFA;
        --gold: #F5C842;
        --gold-light: #FDE68A;
        --bg-deep: #0c0a1d;
        --bg-card: rgba(139, 92, 246, 0.08);
        --border-glass: rgba(167, 139, 250, 0.15);
        --sidebar-bg: #100d20;
        --code-bg: #1a1033;
    }

    /* Google Fonts on everything */
    html, body, [class*="css"] {
        font-family: 'Plus Jakarta Sans', sans-serif;
    }

    .stApp {
        background: var(--bg-deep);
        background-image: radial-gradient(ellipse at 50% 40%, rgba(108,63,197,0.18) 0%, transparent 65%);
    }

    /* ===== Header ===== */
    .wizard-header {
        text-align: center;
        padding: 2.5rem 1rem 1.5rem 1rem;
        margin-bottom: 2rem;
    }
    .wizard-header h1 {
        font-family: 'Plus Jakarta Sans', sans-serif;
        font-size: 3.4rem;
        font-weight: 800;
        background: linear-gradient(270deg, #F5C842, #A855F7, #F5C842);
        background-size: 200% 200%;
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        animation: headerGradientShift 6s ease infinite;
        text-shadow: 0 0 40px rgba(168,85,247,0.35), 0 0 80px rgba(245,200,66,0.15);
        margin-bottom: 0.3rem;
        letter-spacing: -0.5px;
    }
    .wizard-header p {
        color: var(--purple-light);
        font-size: 1.15rem;
        font-weight: 500;
        margin: 0;
        letter-spacing: 0.5px;
    }

    /* Animated divider line */
    .gradient-divider {
        height: 2px;
        border: none;
        border-radius: 2px;
        background: linear-gradient(90deg, transparent, #F5C842, #A855F7, #F5C842, transparent);
        background-size: 200% 100%;
        animation: dividerSlide 4s linear infinite;
        margin: 1.5rem 0;
    }

    /* ===== Glassmorphism Cards ===== */
    .pattern-card {
        background: var(--bg-card);
        backdrop-filter: blur(12px);
        -webkit-backdrop-filter: blur(12px);
        border: 1px solid var(--border-glass);
        border-radius: 16px;
        padding: 1.5rem;
        margin-bottom: 1rem;
        transition: border-color 0.3s ease, box-shadow 0.3s ease;
    }
    .pattern-card:hover {
        border-color: var(--gold);
        box-shadow: 0 0 20px rgba(245, 200, 66, 0.12);
    }
    .pattern-card h4 {
        color: var(--gold);
        margin-top: 0;
        font-family: 'Plus Jakarta Sans', sans-serif;
        font-weight: 700;
    }
    .pattern-card code {
        background: var(--code-bg);
        color: var(--gold-light);
        padding: 4px 10px;
        border-radius: 8px;
        font-family: 'JetBrains Mono', monospace;
        font-size: 0.9rem;
    }

    /* ===== Match Highlights ===== */
    .match-highlight {
        background: #4ade80;
        border-radius: 4px;
        padding: 2px 6px;
        color: #0c0a1d;
        font-weight: 700;
        font-family: 'JetBrains Mono', monospace;
    }

    /* ===== Results Box ===== */
    .result-box {
        background: var(--bg-card);
        backdrop-filter: blur(12px);
        -webkit-backdrop-filter: blur(12px);
        border: 1px solid var(--border-glass);
        border-radius: 16px;
        padding: 1.5rem;
        margin: 1rem 0;
        transition: border-color 0.3s ease;
    }
    .result-box:hover {
        border-color: rgba(167,139,250,0.35);
    }
    .result-box h3 {
        color: var(--gold);
        margin-top: 0;
        font-family: 'Plus Jakarta Sans', sans-serif;
        font-weight: 700;
    }

    /* ===== Breakdown Table ===== */
    .breakdown-row {
        display: flex;
        gap: 1rem;
        padding: 0.6rem 0;
        border-bottom: 1px solid rgba(167, 139, 250, 0.1);
        transition: background 0.3s ease;
    }
    .breakdown-row:hover {
        background: rgba(139,92,246,0.06);
    }
    .breakdown-pattern {
        font-family: 'JetBrains Mono', monospace;
        color: var(--gold-light);
        background: var(--code-bg);
        padding: 3px 10px;
        border-radius: 6px;
        border-left: 3px solid var(--gold);
        min-width: 180px;
        flex-shrink: 0;
        font-size: 0.9rem;
    }
    .breakdown-desc {
        color: #D1C4E9;
        font-size: 0.95rem;
    }

    /* ===== Sidebar ===== */
    section[data-testid="stSidebar"] {
        background: var(--sidebar-bg) !important;
    }
    section[data-testid="stSidebar"] h2,
    section[data-testid="stSidebar"] h3 {
        color: var(--gold);
        font-family: 'Plus Jakarta Sans', sans-serif;
        font-weight: 700;
    }

    /* ===== Tabs ===== */
    .stTabs [data-baseweb="tab-list"] {
        gap: 6px;
        border-bottom: 2px solid rgba(167,139,250,0.1);
    }
    .stTabs [data-baseweb="tab"] {
        background-color: transparent;
        border-radius: 0;
        color: var(--purple-light);
        border: none;
        border-bottom: 3px solid transparent;
        padding: 10px 22px;
        text-transform: uppercase;
        letter-spacing: 1.2px;
        font-family: 'Plus Jakarta Sans', sans-serif;
        font-weight: 600;
        font-size: 0.85rem;
        transition: color 0.3s ease, border-color 0.3s ease;
    }
    .stTabs [data-baseweb="tab"]:hover {
        color: #d4bfff;
    }
    .stTabs [aria-selected="true"] {
        background-color: transparent !important;
        color: var(--gold) !important;
        border-bottom: 3px solid var(--purple-mid) !important;
    }

    /* ===== Code Blocks ===== */
    .stCodeBlock {
        border: none;
        border-left: 3px solid var(--gold);
        border-radius: 0 8px 8px 0;
        overflow: hidden;
    }
    .stCodeBlock code, .stCodeBlock pre {
        font-family: 'JetBrains Mono', monospace !important;
        background: var(--code-bg) !important;
        color: var(--gold-light) !important;
    }

    /* ===== Buttons ===== */
    .stButton > button[kind="primary"],
    .stButton > button[data-testid="stBaseButton-primary"] {
        background: linear-gradient(135deg, var(--gold) 0%, var(--purple-mid) 100%) !important;
        color: #fff !important;
        border: none !important;
        border-radius: 12px !important;
        font-family: 'Plus Jakarta Sans', sans-serif !important;
        font-weight: 700 !important;
        letter-spacing: 0.5px;
        padding: 0.55rem 1.8rem !important;
        transition: box-shadow 0.3s ease, transform 0.2s ease !important;
    }
    .stButton > button[kind="primary"]:hover,
    .stButton > button[data-testid="stBaseButton-primary"]:hover {
        box-shadow: 0 0 24px rgba(245,200,66,0.3), 0 0 48px rgba(168,85,247,0.15) !important;
        transform: translateY(-1px) !important;
    }

    /* ===== Input Areas ===== */
    .stTextInput > div > div > input,
    .stTextArea > div > div > textarea {
        background: var(--code-bg) !important;
        border: 1px solid rgba(167,139,250,0.2) !important;
        border-radius: 10px !important;
        color: #e2d9f3 !important;
        font-family: 'Plus Jakarta Sans', sans-serif !important;
        transition: border-color 0.3s ease, box-shadow 0.3s ease !important;
    }
    .stTextInput > div > div > input:focus,
    .stTextArea > div > div > textarea:focus {
        border-color: var(--purple-mid) !important;
        box-shadow: 0 0 12px rgba(108,63,197,0.25) !important;
    }

    /* ===== Mode selector label ===== */
    .mode-label {
        color: var(--purple-light);
        font-size: 0.9rem;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 1px;
        font-family: 'Plus Jakarta Sans', sans-serif;
    }

    /* ===== Cheat Sheet Items ===== */
    .cheat-item {
        display: flex;
        justify-content: space-between;
        padding: 6px 8px;
        margin-bottom: 4px;
        border: 1px solid rgba(167,139,250,0.15);
        border-radius: 8px;
        background: rgba(139,92,246,0.06);
        font-size: 0.85rem;
        transition: border-color 0.3s ease, background 0.3s ease;
    }
    .cheat-item:hover {
        border-color: rgba(167,139,250,0.35);
        background: rgba(139,92,246,0.12);
    }
    .cheat-key {
        font-family: 'JetBrains Mono', monospace;
        color: var(--gold-light);
        font-weight: 600;
    }
    .cheat-val {
        color: #D1C4E9;
        text-align: right;
    }

    /* ===== Footer ===== */
    .footer {
        text-align: center;
        color: rgba(167, 139, 250, 0.4);
        padding: 2rem 0 1rem 0;
        font-size: 0.85rem;
        font-family: 'Plus Jakarta Sans', sans-serif;
    }
    .footer a { color: var(--purple-light); }

    /* ===== Metrics ===== */
    [data-testid="stMetric"] {
        background: var(--bg-card);
        backdrop-filter: blur(12px);
        border: 1px solid var(--border-glass);
        border-radius: 14px;
        padding: 1rem;
        transition: border-color 0.3s ease;
    }
    [data-testid="stMetric"]:hover {
        border-color: var(--gold);
    }
    [data-testid="stMetricValue"] {
        color: var(--gold) !important;
        font-family: 'JetBrains Mono', monospace !important;
    }

    /* ===== Expander ===== */
    .streamlit-expanderHeader {
        background: var(--bg-card) !important;
        border-radius: 12px !important;
        font-family: 'Plus Jakarta Sans', sans-serif !important;
        transition: background 0.3s ease !important;
    }
    .streamlit-expanderHeader:hover {
        background: rgba(139,92,246,0.14) !important;
    }

    /* ===== Scrollbar ===== */
    ::-webkit-scrollbar { width: 8px; }
    ::-webkit-scrollbar-track { background: var(--bg-deep); }
    ::-webkit-scrollbar-thumb {
        background: rgba(167,139,250,0.3);
        border-radius: 4px;
    }
    ::-webkit-scrollbar-thumb:hover {
        background: rgba(167,139,250,0.5);
    }
</style>
""", unsafe_allow_html=True)


# ---------- Helper Functions ----------

def get_openai_client():
    """Initialize OpenAI client if API key is available."""
    api_key = os.getenv("OPENAI_API_KEY", "").strip()
    if not api_key or api_key == "sk-your-api-key-here":
        return None
    try:
        from openai import OpenAI
        return OpenAI(api_key=api_key)
    except Exception:
        return None


def english_to_regex(client, description: str) -> dict:
    """Use OpenAI to convert English description to regex."""
    prompt = f"""You are a regex expert. Convert this English description into a regular expression.

Description: {description}

Respond in EXACTLY this format (no markdown, no extra text):
PATTERN: <the regex pattern>
BREAKDOWN:
- <component1> : <explanation1>
- <component2> : <explanation2>
VARIATIONS:
- <variation1> : <when to use>
- <variation2> : <when to use>
PYTHON: <one-line Python example using re module>
JAVASCRIPT: <one-line JavaScript example>
JAVA: <one-line Java example>"""

    response = client.chat.completions.create(
        model="gpt-3.5-turbo",
        messages=[{"role": "user", "content": prompt}],
        temperature=0.3,
        max_tokens=800,
    )
    return parse_ai_response(response.choices[0].message.content)


def regex_to_english(client, pattern: str) -> str:
    """Use OpenAI to explain a regex in plain English."""
    prompt = f"""You are a regex expert. Explain this regex pattern in plain English.

Pattern: {pattern}

Respond in EXACTLY this format (no markdown, no extra text):
SUMMARY: <one-sentence plain English summary>
BREAKDOWN:
- <component1> : <explanation1>
- <component2> : <explanation2>
MATCHES: <example1>, <example2>, <example3>
NON-MATCHES: <example1>, <example2>, <example3>"""

    response = client.chat.completions.create(
        model="gpt-3.5-turbo",
        messages=[{"role": "user", "content": prompt}],
        temperature=0.3,
        max_tokens=600,
    )
    return response.choices[0].message.content


def parse_ai_response(text: str) -> dict:
    """Parse structured AI response into a dictionary."""
    result = {"pattern": "", "breakdown": [], "variations": [], "python": "", "javascript": "", "java": ""}
    current_section = None
    for line in text.strip().split("\n"):
        line = line.strip()
        if line.startswith("PATTERN:"):
            result["pattern"] = line.replace("PATTERN:", "").strip().strip("`")
            current_section = None
        elif line.startswith("BREAKDOWN:"):
            current_section = "breakdown"
        elif line.startswith("VARIATIONS:"):
            current_section = "variations"
        elif line.startswith("PYTHON:"):
            result["python"] = line.replace("PYTHON:", "").strip().strip("`")
            current_section = None
        elif line.startswith("JAVASCRIPT:"):
            result["javascript"] = line.replace("JAVASCRIPT:", "").strip().strip("`")
            current_section = None
        elif line.startswith("JAVA:"):
            result["java"] = line.replace("JAVA:", "").strip().strip("`")
            current_section = None
        elif line.startswith("- ") and current_section:
            parts = line[2:].split(" : ", 1)
            if len(parts) == 2:
                result[current_section].append((parts[0].strip(), parts[1].strip()))
            elif len(parts) == 1:
                result[current_section].append((parts[0].strip(), ""))
    return result


def highlight_matches(text: str, pattern: str, flags=0) -> str:
    """Highlight regex matches in text using HTML spans."""
    try:
        compiled = re.compile(pattern, flags)
        matches = list(compiled.finditer(text))
        if not matches:
            return text, []

        result = []
        last_end = 0
        match_list = []
        for m in matches:
            # Escape HTML in non-match portions
            before = text[last_end:m.start()].replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
            matched = text[m.start():m.end()].replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
            result.append(before)
            result.append(f'<span class="match-highlight">{matched}</span>')
            match_list.append(m.group())
            last_end = m.end()
        after = text[last_end:].replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
        result.append(after)
        return "".join(result), match_list
    except re.error:
        return text, []


def generate_code_snippets(pattern: str) -> dict:
    """Generate code snippets for using the regex in different languages."""
    escaped = pattern.replace("\\", "\\\\").replace('"', '\\"')
    return {
        "Python": f'''import re

pattern = r"{pattern}"
text = "your text here"

# Find all matches
matches = re.findall(pattern, text)
print(matches)

# Search for first match
match = re.search(pattern, text)
if match:
    print(f"Found: {{match.group()}}")''',
        "JavaScript": f'''const pattern = /{pattern}/g;
const text = "your text here";

// Find all matches
const matches = text.match(pattern);
console.log(matches);

// Test if pattern matches
if (pattern.test(text)) {{
    console.log("Match found!");
}}''',
        "Java": f'''import java.util.regex.*;

String pattern = "{escaped}";
String text = "your text here";

Pattern p = Pattern.compile(pattern);
Matcher m = p.matcher(text);

while (m.find()) {{
    System.out.println("Found: " + m.group());
}}''',
    }


# ---------- Sidebar: Cheat Sheet ----------
with st.sidebar:
    st.markdown("## Regex Cheat Sheet")
    st.markdown("---")

    for category, items in CHEAT_SHEET.items():
        with st.expander(f"**{category}**", expanded=False):
            for key, val in items.items():
                st.markdown(
                    f'<div class="cheat-item"><span class="cheat-key">{key}</span>'
                    f'<span class="cheat-val">{val}</span></div>',
                    unsafe_allow_html=True,
                )

    st.markdown("---")
    st.markdown(
        '<p style="color: #A78BFA; font-size: 0.8rem; text-align: center;">'
        'Built by Jaswanthi Boyapati</p>',
        unsafe_allow_html=True,
    )


# ---------- Header ----------
st.markdown("""
<div class="wizard-header">
    <h1>&#x2728; Regex Wizard &#x2728;</h1>
    <p>AI-Powered Regular Expression Generator &amp; Explainer</p>
</div>
<div class="gradient-divider"></div>
""", unsafe_allow_html=True)


# ---------- Main Tabs ----------
tab_generate, tab_patterns, tab_test = st.tabs([
    "English <-> Regex",
    "Common Patterns Library",
    "Live Test Area",
])


# ==================== TAB 1: English <-> Regex ====================
with tab_generate:
    mode = st.radio(
        "Choose mode:",
        ["English -> Regex", "Regex -> English"],
        horizontal=True,
        label_visibility="collapsed",
    )

    client = get_openai_client()

    if not client:
        st.info(
            "**OpenAI API key not configured.** Add your key to a `.env` file to enable "
            "AI-powered translation. The Live Test Area and Common Patterns Library "
            "work without any API key!",
            icon="🔑",
        )

    st.markdown("---")

    if mode == "English -> Regex":
        st.markdown("### Describe your pattern in plain English")
        description = st.text_area(
            "What do you want to match?",
            placeholder='e.g., "Match email addresses" or "Extract phone numbers with area codes"',
            height=100,
            label_visibility="collapsed",
        )

        col1, col2 = st.columns([1, 5])
        with col1:
            generate_btn = st.button("Generate", type="primary", use_container_width=True)

        if generate_btn and description:
            if not client:
                st.error("Please configure your OpenAI API key in the `.env` file to use this feature.")
            else:
                with st.spinner("Conjuring your regex..."):
                    try:
                        result = english_to_regex(client, description)

                        if result["pattern"]:
                            st.markdown(f"""
<div class="result-box">
    <h3>Generated Pattern</h3>
    <code style="font-size: 1.2rem; padding: 8px 16px;">{result['pattern']}</code>
</div>
""", unsafe_allow_html=True)

                            # Breakdown
                            if result["breakdown"]:
                                st.markdown("#### Component Breakdown")
                                for comp, desc in result["breakdown"]:
                                    st.markdown(
                                        f'<div class="breakdown-row">'
                                        f'<span class="breakdown-pattern">{comp}</span>'
                                        f'<span class="breakdown-desc">{desc}</span></div>',
                                        unsafe_allow_html=True,
                                    )

                            # Variations
                            if result["variations"]:
                                st.markdown("#### Common Variations")
                                for var, when in result["variations"]:
                                    st.markdown(f"- `{var}` -- {when}")

                            # Code snippets
                            st.markdown("#### Code Snippets")
                            snippets = generate_code_snippets(result["pattern"])
                            snippet_tabs = st.tabs(list(snippets.keys()))
                            for tab, (lang, code) in zip(snippet_tabs, snippets.items()):
                                with tab:
                                    st.code(code, language=lang.lower())

                            # Quick test
                            st.markdown("#### Quick Test")
                            test_text = st.text_area(
                                "Paste sample text to test:",
                                key="quick_test_english",
                                height=80,
                            )
                            if test_text:
                                highlighted, matches = highlight_matches(test_text, result["pattern"])
                                st.markdown(f"**Matches found: {len(matches)}**")
                                st.markdown(
                                    f'<pre style="background: rgba(45,27,105,0.6); padding: 1rem; '
                                    f'border-radius: 8px; white-space: pre-wrap; color: #D1C4E9;">'
                                    f'{highlighted}</pre>',
                                    unsafe_allow_html=True,
                                )
                        else:
                            st.warning("Could not generate a pattern. Try rephrasing your description.")
                    except Exception as e:
                        st.error(f"Error: {str(e)}")

    else:  # Regex -> English
        st.markdown("### Paste a regex pattern to explain")
        pattern_input = st.text_input(
            "Enter regex pattern:",
            placeholder=r'e.g., ^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$',
            label_visibility="collapsed",
        )

        col1, col2 = st.columns([1, 5])
        with col1:
            explain_btn = st.button("Explain", type="primary", use_container_width=True)

        if explain_btn and pattern_input:
            if not client:
                st.error("Please configure your OpenAI API key in the `.env` file to use this feature.")
            else:
                with st.spinner("Deciphering your regex..."):
                    try:
                        explanation = regex_to_english(client, pattern_input)
                        st.markdown(f"""
<div class="result-box">
    <h3>Pattern Explanation</h3>
    <code style="font-size: 1.1rem; padding: 6px 14px;">{pattern_input}</code>
</div>
""", unsafe_allow_html=True)

                        # Display parsed explanation
                        for line in explanation.strip().split("\n"):
                            line = line.strip()
                            if line.startswith("SUMMARY:"):
                                st.markdown(f"**{line.replace('SUMMARY:', '').strip()}**")
                            elif line.startswith("BREAKDOWN:"):
                                st.markdown("#### Component Breakdown")
                            elif line.startswith("MATCHES:"):
                                st.markdown(f"**Example Matches:** {line.replace('MATCHES:', '').strip()}")
                            elif line.startswith("NON-MATCHES:"):
                                st.markdown(f"**Example Non-Matches:** {line.replace('NON-MATCHES:', '').strip()}")
                            elif line.startswith("- "):
                                parts = line[2:].split(" : ", 1)
                                if len(parts) == 2:
                                    st.markdown(
                                        f'<div class="breakdown-row">'
                                        f'<span class="breakdown-pattern">{parts[0].strip()}</span>'
                                        f'<span class="breakdown-desc">{parts[1].strip()}</span></div>',
                                        unsafe_allow_html=True,
                                    )

                        # Code snippets
                        st.markdown("#### Code Snippets")
                        snippets = generate_code_snippets(pattern_input)
                        snippet_tabs = st.tabs(list(snippets.keys()))
                        for tab, (lang, code) in zip(snippet_tabs, snippets.items()):
                            with tab:
                                st.code(code, language=lang.lower())

                        # Quick test
                        st.markdown("#### Quick Test")
                        test_text = st.text_area(
                            "Paste sample text to test:",
                            key="quick_test_regex",
                            height=80,
                        )
                        if test_text:
                            highlighted, matches = highlight_matches(test_text, pattern_input)
                            st.markdown(f"**Matches found: {len(matches)}**")
                            st.markdown(
                                f'<pre style="background: rgba(45,27,105,0.6); padding: 1rem; '
                                f'border-radius: 8px; white-space: pre-wrap; color: #D1C4E9;">'
                                f'{highlighted}</pre>',
                                unsafe_allow_html=True,
                            )
                    except Exception as e:
                        st.error(f"Error: {str(e)}")


# ==================== TAB 2: Common Patterns Library ====================
with tab_patterns:
    st.markdown("### Common Regex Patterns Library")
    st.markdown(
        '<p style="color: #A78BFA;">Browse pre-built patterns -- no API key needed!</p>',
        unsafe_allow_html=True,
    )

    # Search / filter
    search = st.text_input(
        "Search patterns:",
        placeholder="e.g., email, phone, date...",
        label_visibility="collapsed",
    )

    filtered = COMMON_PATTERNS
    if search:
        search_lower = search.lower()
        filtered = [
            p for p in COMMON_PATTERNS
            if search_lower in p["name"].lower() or search_lower in p["description"].lower()
        ]

    if not filtered:
        st.info("No patterns match your search. Try a different keyword.")
    else:
        for p in filtered:
            with st.expander(f"**{p['name']}**"):
                st.markdown(f"**Description:** {p['description']}")
                st.code(p["pattern"], language="regex")

                # Breakdown
                if p.get("breakdown"):
                    st.markdown("**Component Breakdown:**")
                    for comp, desc in p["breakdown"]:
                        st.markdown(
                            f'<div class="breakdown-row">'
                            f'<span class="breakdown-pattern">{comp}</span>'
                            f'<span class="breakdown-desc">{desc}</span></div>',
                            unsafe_allow_html=True,
                        )

                # Examples
                col_m, col_nm = st.columns(2)
                with col_m:
                    st.markdown("**Example Matches:**")
                    for ex in p["examples_match"]:
                        st.markdown(f"- `{ex}`")
                with col_nm:
                    st.markdown("**Example Non-Matches:**")
                    for ex in p["examples_no_match"]:
                        st.markdown(f"- `{ex}`")

                # Code snippets
                st.markdown("**Code Snippets:**")
                snippets = generate_code_snippets(p["pattern"])
                snippet_tabs = st.tabs(list(snippets.keys()))
                for tab, (lang, code) in zip(snippet_tabs, snippets.items()):
                    with tab:
                        st.code(code, language=lang.lower())

                # Test it
                st.markdown("**Try it:**")
                test_text = st.text_area(
                    "Paste text to test:",
                    key=f"test_{p['name']}",
                    height=60,
                    value=", ".join(p["examples_match"]),
                )
                if test_text:
                    highlighted, matches = highlight_matches(test_text, p["pattern"])
                    st.markdown(f"Matches found: **{len(matches)}**")
                    st.markdown(
                        f'<pre style="background: rgba(45,27,105,0.6); padding: 1rem; '
                        f'border-radius: 8px; white-space: pre-wrap; color: #D1C4E9;">'
                        f'{highlighted}</pre>',
                        unsafe_allow_html=True,
                    )


# ==================== TAB 3: Live Test Area ====================
with tab_test:
    st.markdown("### Live Regex Test Area")
    st.markdown(
        '<p style="color: #A78BFA;">Test any regex pattern in real-time -- no API key needed!</p>',
        unsafe_allow_html=True,
    )

    col_pattern, col_flags = st.columns([3, 1])
    with col_pattern:
        test_pattern = st.text_input(
            "Regex Pattern:",
            placeholder=r"Enter your regex pattern here...",
            key="live_pattern",
        )
    with col_flags:
        flags_selected = st.multiselect(
            "Flags:",
            ["IGNORECASE", "MULTILINE", "DOTALL"],
            key="live_flags",
        )

    test_sample = st.text_area(
        "Sample Text:",
        placeholder="Paste your sample text here to see matches highlighted in real-time...",
        height=150,
        key="live_sample",
    )

    # Build flags
    flag_map = {
        "IGNORECASE": re.IGNORECASE,
        "MULTILINE": re.MULTILINE,
        "DOTALL": re.DOTALL,
    }
    combined_flags = 0
    for f in flags_selected:
        combined_flags |= flag_map[f]

    if test_pattern and test_sample:
        # Validate regex
        try:
            re.compile(test_pattern)
            valid = True
        except re.error as e:
            valid = False
            st.error(f"Invalid regex: {e}")

        if valid:
            highlighted, matches = highlight_matches(test_sample, test_pattern, combined_flags)

            # Stats
            col_s1, col_s2, col_s3 = st.columns(3)
            with col_s1:
                st.metric("Total Matches", len(matches))
            with col_s2:
                unique = len(set(matches))
                st.metric("Unique Matches", unique)
            with col_s3:
                groups = 0
                try:
                    m = re.search(test_pattern, test_sample, combined_flags)
                    if m:
                        groups = len(m.groups())
                except Exception:
                    pass
                st.metric("Capture Groups", groups)

            # Highlighted output
            st.markdown("#### Highlighted Matches")
            st.markdown(
                f'<pre style="background: rgba(45,27,105,0.6); padding: 1rem; '
                f'border-radius: 8px; white-space: pre-wrap; color: #D1C4E9; '
                f'line-height: 1.8; font-size: 0.95rem;">{highlighted}</pre>',
                unsafe_allow_html=True,
            )

            # Match list
            if matches:
                st.markdown("#### Match List")
                match_data = []
                for i, m_obj in enumerate(re.finditer(test_pattern, test_sample, combined_flags)):
                    row = {
                        "#": i + 1,
                        "Match": m_obj.group(),
                        "Start": m_obj.start(),
                        "End": m_obj.end(),
                    }
                    # Add groups if any
                    for gi, g in enumerate(m_obj.groups(), 1):
                        row[f"Group {gi}"] = g if g is not None else ""
                    match_data.append(row)

                st.dataframe(match_data, use_container_width=True)

            # Code snippets
            st.markdown("#### Code Snippets")
            snippets = generate_code_snippets(test_pattern)
            snippet_tabs = st.tabs(list(snippets.keys()))
            for tab, (lang, code) in zip(snippet_tabs, snippets.items()):
                with tab:
                    st.code(code, language=lang.lower())

    elif test_pattern and not test_sample:
        st.info("Paste some sample text above to see matches.")
    elif not test_pattern:
        st.info("Enter a regex pattern above to get started.")


# ---------- Footer ----------
st.markdown("""
<div class="footer">
    <p>Built by <strong>Jaswanthi Boyapati</strong> | AI Engineer</p>
</div>
""", unsafe_allow_html=True)
