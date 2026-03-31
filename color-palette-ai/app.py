"""
AI Color Palette Generator
A Streamlit app that generates beautiful color palettes using AI or color theory.
Built by Jaswanthi Boyapati.
"""

import json
import os
import random
import streamlit as st
from dotenv import load_dotenv

from color_utils import (
    HARMONY_GENERATORS,
    approximate_color_name,
    calculate_contrast_ratio,
    darken_color,
    export_css_variables,
    export_json,
    export_scss_variables,
    export_tailwind_config,
    generate_monochromatic,
    hex_to_rgb,
    lighten_color,
    wcag_rating,
)

load_dotenv()

# ---------------------------------------------------------------------------
# Page config & custom CSS
# ---------------------------------------------------------------------------

st.set_page_config(
    page_title="AI Color Palette Generator",
    page_icon="🎨",
    layout="wide",
)

st.markdown(
    """
<style>
/* ---- Google Fonts ---- */
@import url('https://fonts.googleapis.com/css2?family=Poppins:wght@500;600;700&family=Inter:wght@400;500;600&display=swap');

/* ---- Keyframes ---- */
@keyframes shimmer {
    0%   { background-position: -200% 0; }
    100% { background-position: 200% 0; }
}

/* ---- Overall page ---- */
body, .stApp {
    background-color: #fafafa !important;
    font-family: 'Inter', sans-serif;
}

/* Rainbow strip at very top */
.stApp::before {
    content: '';
    display: block;
    position: fixed;
    top: 0;
    left: 0;
    right: 0;
    height: 5px;
    background: linear-gradient(90deg, #ef4444, #f97316, #eab308, #22c55e, #3b82f6, #8b5cf6, #ec4899);
    z-index: 9999;
}

/* ---- Header area ---- */
.app-header {
    text-align: center;
    padding: 2.5rem 1rem 0.5rem;
}
.app-header h1 {
    font-family: 'Poppins', sans-serif;
    font-weight: 700;
    font-size: 2.4rem;
    color: #1a1a2e;
    margin-bottom: 0;
    letter-spacing: -0.5px;
}
.header-shimmer {
    display: inline-block;
    height: 4px;
    width: 160px;
    border-radius: 2px;
    margin: 0.6rem auto 0;
    background: linear-gradient(90deg, #ef4444, #f97316, #eab308, #22c55e, #3b82f6, #8b5cf6, #ec4899, #ef4444);
    background-size: 200% 100%;
    animation: shimmer 3s linear infinite;
}
.app-subtitle {
    font-family: 'Inter', sans-serif;
    color: #64748b;
    font-size: 1rem;
    font-weight: 400;
    margin-top: 0.5rem;
}

/* ---- Swatch card ---- */
.swatch-card {
    border-radius: 20px;
    overflow: hidden;
    box-shadow: 0 4px 16px rgba(0,0,0,0.08);
    text-align: center;
    margin-bottom: 0.75rem;
    transition: transform 0.3s ease, box-shadow 0.3s ease;
    background: #fff;
}
.swatch-card:hover {
    transform: scale(1.03);
    box-shadow: 0 8px 30px rgba(0,0,0,0.15);
}
.swatch-block {
    height: 150px;
    width: 100%;
    position: relative;
}
.swatch-block .hex-pill {
    position: absolute;
    bottom: 10px;
    left: 50%;
    transform: translateX(-50%);
    background: rgba(255,255,255,0.92);
    color: #1e293b;
    font-family: 'Inter', sans-serif;
    font-weight: 600;
    font-size: 0.8rem;
    padding: 3px 12px;
    border-radius: 20px;
    box-shadow: 0 1px 4px rgba(0,0,0,0.10);
    backdrop-filter: blur(4px);
}
.swatch-info {
    padding: 10px 6px 14px;
    background: #fff;
    font-size: 0.82rem;
}
.swatch-info .hex-label {
    font-family: 'Poppins', sans-serif;
    font-weight: 600;
    font-size: 0.95rem;
    color: #1e293b;
}
.swatch-info .rgb-label {
    font-family: 'Inter', sans-serif;
    color: #64748b;
    font-size: 0.75rem;
}
.swatch-info .name-label {
    font-family: 'Inter', sans-serif;
    color: #475569;
    font-size: 0.78rem;
    margin-top: 2px;
}

/* ---- Variation swatches ---- */
.var-swatch {
    display: inline-block;
    width: 52px;
    height: 52px;
    border-radius: 12px;
    margin: 4px;
    box-shadow: 0 2px 8px rgba(0,0,0,0.08);
    transition: transform 0.3s ease, box-shadow 0.3s ease;
}
.var-swatch:hover {
    transform: scale(1.08);
    box-shadow: 0 4px 14px rgba(0,0,0,0.15);
}

/* ---- Export code block ---- */
.export-block {
    background: #f1f5f9;
    border: 1px solid #e2e8f0;
    border-radius: 12px;
    padding: 16px;
    font-family: 'Fira Code', 'SF Mono', 'Courier New', monospace;
    font-size: 0.82rem;
    white-space: pre-wrap;
    word-break: break-all;
    color: #1e293b;
    max-height: 320px;
    overflow-y: auto;
}

/* Style Streamlit's built-in code blocks too */
.stCodeBlock, [data-testid="stCodeBlock"] {
    border-radius: 12px !important;
    overflow: hidden;
}
.stCodeBlock pre, [data-testid="stCodeBlock"] pre {
    background: #f1f5f9 !important;
    border-radius: 12px !important;
    font-family: 'Fira Code', 'SF Mono', monospace !important;
}

/* ---- Contrast / Accessibility ---- */
.contrast-pass { color: #16a34a; font-weight: 700; }
.contrast-fail { color: #dc2626; font-weight: 700; }

/* Accessibility table styling */
.stTable, [data-testid="stTable"] {
    border-radius: 12px;
    overflow: hidden;
}

/* ---- Section dividers ---- */
.section-divider {
    border: none;
    height: 2px;
    background: linear-gradient(90deg, #e2e8f0, #cbd5e1, #e2e8f0);
    margin: 2.5rem 0 1.5rem;
    border-radius: 1px;
}

/* ---- Section headers with accent dot ---- */
.stApp h3, .stApp [data-testid="stMarkdownContainer"] h3 {
    font-family: 'Poppins', sans-serif !important;
    font-weight: 600 !important;
    color: #1e293b !important;
    font-size: 1.3rem !important;
    position: relative;
    padding-left: 16px !important;
}
.stApp h3::before, .stApp [data-testid="stMarkdownContainer"] h3::before {
    content: '';
    position: absolute;
    left: 0;
    top: 50%;
    transform: translateY(-50%);
    width: 8px;
    height: 8px;
    border-radius: 50%;
    background: linear-gradient(135deg, #4F46E5, #7C3AED);
}

/* ---- Sidebar ---- */
[data-testid="stSidebar"] {
    background-color: #ffffff !important;
    border-right: 2px solid #f1f5f9 !important;
}
[data-testid="stSidebar"] h3, [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] h3 {
    font-family: 'Poppins', sans-serif !important;
    font-weight: 600 !important;
    color: #1e293b !important;
}

/* ---- Buttons ---- */
.stButton > button, [data-testid="stButton"] > button {
    border-radius: 12px !important;
    background: linear-gradient(135deg, #4F46E5, #7C3AED) !important;
    color: #ffffff !important;
    font-family: 'Inter', sans-serif !important;
    font-weight: 600 !important;
    border: none !important;
    padding: 0.55rem 1.5rem !important;
    transition: transform 0.3s ease, box-shadow 0.3s ease !important;
    box-shadow: 0 2px 8px rgba(79,70,229,0.25) !important;
}
.stButton > button:hover, [data-testid="stButton"] > button:hover {
    transform: scale(1.02) !important;
    box-shadow: 0 4px 16px rgba(79,70,229,0.35) !important;
    background: linear-gradient(135deg, #4338CA, #6D28D9) !important;
}

/* ---- Input areas ---- */
.stTextInput input, .stTextArea textarea,
[data-testid="stTextInput"] input, [data-testid="stTextArea"] textarea {
    background: #ffffff !important;
    border: 1.5px solid #d1d5db !important;
    border-radius: 10px !important;
    font-family: 'Inter', sans-serif !important;
    transition: border-color 0.3s ease, box-shadow 0.3s ease !important;
}
.stTextInput input:focus, .stTextArea textarea:focus,
[data-testid="stTextInput"] input:focus, [data-testid="stTextArea"] textarea:focus {
    border-color: #4F46E5 !important;
    box-shadow: 0 0 0 3px rgba(79,70,229,0.12) !important;
}

/* ---- Selectbox / Slider ---- */
.stSelectbox [data-baseweb="select"] > div,
[data-testid="stSelectbox"] [data-baseweb="select"] > div {
    border-radius: 10px !important;
    border: 1.5px solid #d1d5db !important;
    transition: border-color 0.3s ease, box-shadow 0.3s ease !important;
}

/* ---- Tabs ---- */
.stTabs [data-baseweb="tab-list"] button {
    font-family: 'Inter', sans-serif !important;
    font-weight: 500 !important;
    border-radius: 8px 8px 0 0 !important;
    transition: color 0.3s ease !important;
}
.stTabs [data-baseweb="tab-list"] button[aria-selected="true"] {
    color: #4F46E5 !important;
}
.stTabs [data-baseweb="tab-highlight"] {
    background-color: #4F46E5 !important;
}

/* ---- Radio buttons ---- */
.stRadio label, [data-testid="stRadio"] label {
    font-family: 'Inter', sans-serif !important;
    transition: color 0.3s ease !important;
}

/* ---- Footer ---- */
.footer-text {
    text-align: center;
    color: #94a3b8;
    font-family: 'Inter', sans-serif;
    font-size: 0.78rem;
    margin-top: 3rem;
    padding-bottom: 1rem;
}

/* ---- Smooth transitions on everything ---- */
*, *::before, *::after {
    transition-duration: 0.3s;
}
</style>
""",
    unsafe_allow_html=True,
)

# ---------------------------------------------------------------------------
# Header
# ---------------------------------------------------------------------------

st.markdown(
    """
    <div class="app-header">
        <h1>AI Color Palette Generator</h1>
        <div class="header-shimmer"></div>
        <p class="app-subtitle">Describe a mood, brand, or vibe and get a beautiful palette instantly. Built by <strong>Jaswanthi Boyapati</strong>.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

# ---------------------------------------------------------------------------
# Presets
# ---------------------------------------------------------------------------

PRESETS = {
    "Corporate": "Professional corporate blue and gray palette for a trustworthy business brand",
    "Playful": "Bright, playful, and fun palette with pinks, yellows, and teals for a kids' brand",
    "Dark Mode": "Elegant dark mode UI palette with deep grays, subtle blues, and accent colors",
    "Nature": "Earthy natural greens, warm browns, and sky blues inspired by forests and mountains",
    "Retro": "Retro 70s warm palette with burnt orange, mustard yellow, olive green, and brown",
    "Neon": "Electric neon palette with hot pink, cyber purple, lime green, and electric blue",
    "Minimal": "Clean minimal palette with off-white, light gray, charcoal, and a single accent color",
    "Luxury": "Luxurious palette with deep navy, gold, burgundy, and cream for a premium brand",
}

# ---------------------------------------------------------------------------
# Sidebar controls
# ---------------------------------------------------------------------------

with st.sidebar:
    st.markdown("### Controls")

    mode = st.radio("Generation mode", ["AI (OpenAI)", "Random (No API key needed)"], index=1)

    if mode == "AI (OpenAI)":
        api_key = st.text_input("OpenAI API Key", type="password", value=os.getenv("OPENAI_API_KEY", ""))
        preset = st.selectbox("Quick preset", ["(none)"] + list(PRESETS.keys()))
        if preset != "(none)":
            description = st.text_area("Describe your palette", value=PRESETS[preset], height=80)
        else:
            description = st.text_area(
                "Describe your palette",
                placeholder="e.g. tropical sunset beach party",
                height=80,
            )
    else:
        harmony = st.selectbox(
            "Color harmony",
            list(HARMONY_GENERATORS.keys()),
        )

    num_colors = st.slider("Number of colors", 3, 8, 5)

    generate_btn = st.button("Generate Palette", type="primary", use_container_width=True)

    if mode != "AI (OpenAI)":
        st.markdown("---")
        st.info("Random mode uses color theory algorithms -- no API key required.")


# ---------------------------------------------------------------------------
# Generation logic
# ---------------------------------------------------------------------------

def call_openai(api_key: str, description: str, num_colors: int) -> list[dict]:
    """Call OpenAI to generate a color palette."""
    from openai import OpenAI

    client = OpenAI(api_key=api_key)

    system_prompt = (
        "You are a world-class color designer. Given a description, return a JSON array of color objects. "
        "Each object must have: hex (string, e.g. '#a855f7'), name (string, a creative color name). "
        "Return ONLY valid JSON, no markdown fences, no extra text."
    )
    user_prompt = f"Generate a palette of {num_colors} colors for: {description}"

    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
        temperature=0.9,
        max_tokens=600,
    )

    raw = response.choices[0].message.content.strip()
    # Strip markdown code fences if present
    if raw.startswith("```"):
        raw = raw.split("\n", 1)[-1]
        if raw.endswith("```"):
            raw = raw[:-3]
    return json.loads(raw)


def build_palette_dicts(hex_list: list[str]) -> list[dict]:
    """Convert a list of hex strings to palette dicts with metadata."""
    palette = []
    for h in hex_list:
        h = h if h.startswith("#") else f"#{h}"
        r, g, b = hex_to_rgb(h)
        palette.append({"hex": h, "name": approximate_color_name(h), "rgb": (r, g, b)})
    return palette


# ---------------------------------------------------------------------------
# State
# ---------------------------------------------------------------------------

if "palette" not in st.session_state:
    st.session_state.palette = None

if generate_btn:
    if mode == "AI (OpenAI)":
        if not api_key:
            st.error("Please enter your OpenAI API key in the sidebar.")
        elif not description.strip():
            st.warning("Please enter a palette description.")
        else:
            with st.spinner("Generating palette with AI..."):
                try:
                    raw_palette = call_openai(api_key, description.strip(), num_colors)
                    palette = []
                    for c in raw_palette:
                        h = c.get("hex", "#888888")
                        h = h if h.startswith("#") else f"#{h}"
                        r, g, b = hex_to_rgb(h)
                        palette.append({"hex": h, "name": c.get("name", approximate_color_name(h)), "rgb": (r, g, b)})
                    st.session_state.palette = palette
                except Exception as e:
                    st.error(f"OpenAI error: {e}")
    else:
        gen_func = HARMONY_GENERATORS[harmony]
        hex_list = gen_func(num_colors)
        st.session_state.palette = build_palette_dicts(hex_list)

# ---------------------------------------------------------------------------
# Display palette
# ---------------------------------------------------------------------------

palette = st.session_state.palette

if palette:
    st.markdown('<hr class="section-divider">', unsafe_allow_html=True)
    st.markdown("### Your Palette")

    cols = st.columns(len(palette))
    for idx, (col, color) in enumerate(zip(cols, palette)):
        r, g, b = color["rgb"]
        with col:
            st.markdown(
                f"""
                <div class="swatch-card">
                    <div class="swatch-block" style="background-color:{color['hex']};">
                        <span class="hex-pill">{color['hex'].upper()}</span>
                    </div>
                    <div class="swatch-info">
                        <div class="hex-label">{color['hex'].upper()}</div>
                        <div class="rgb-label">rgb({r}, {g}, {b})</div>
                        <div class="name-label">{color['name']}</div>
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )

    # -------------------------------------------------------------------
    # Palette Variations
    # -------------------------------------------------------------------
    st.markdown('<hr class="section-divider">', unsafe_allow_html=True)
    st.markdown("### Palette Variations")

    var_tab1, var_tab2, var_tab3 = st.tabs(["Lighter", "Darker", "Monochromatic"])

    with var_tab1:
        lighter = [lighten_color(c["hex"], 0.18) for c in palette]
        swatches_html = "".join(
            f'<div class="var-swatch" style="background:{h};" title="{h.upper()}"></div>' for h in lighter
        )
        st.markdown(swatches_html, unsafe_allow_html=True)
        st.caption(" ".join(h.upper() for h in lighter))

    with var_tab2:
        darker = [darken_color(c["hex"], 0.18) for c in palette]
        swatches_html = "".join(
            f'<div class="var-swatch" style="background:{h};" title="{h.upper()}"></div>' for h in darker
        )
        st.markdown(swatches_html, unsafe_allow_html=True)
        st.caption(" ".join(h.upper() for h in darker))

    with var_tab3:
        base = palette[0]["hex"]
        mono = generate_monochromatic(base, len(palette))
        swatches_html = "".join(
            f'<div class="var-swatch" style="background:{h};" title="{h.upper()}"></div>' for h in mono
        )
        st.markdown(swatches_html, unsafe_allow_html=True)
        st.caption(" ".join(h.upper() for h in mono))

    # -------------------------------------------------------------------
    # Accessibility Checker
    # -------------------------------------------------------------------
    st.markdown('<hr class="section-divider">', unsafe_allow_html=True)
    st.markdown("### Accessibility -- WCAG Contrast Checker")
    st.caption("Contrast ratios for every pair (text on background). 4.5:1 = AA, 7:1 = AAA for normal text.")

    # Build table rows
    header = "| Text \\ BG |" + "|".join(c["hex"].upper() for c in palette) + "|"
    sep = "|---|" + "|".join("---" for _ in palette) + "|"
    rows = [header, sep]
    for fg in palette:
        cells = [f"**{fg['hex'].upper()}**"]
        for bg in palette:
            if fg["hex"] == bg["hex"]:
                cells.append("--")
            else:
                ratio = calculate_contrast_ratio(fg["hex"], bg["hex"])
                rating = wcag_rating(ratio)
                aa = "Pass" if rating["aa_normal"] else "Fail"
                aaa = "Pass" if rating["aaa_normal"] else "Fail"
                cells.append(f"{ratio:.1f} AA:{aa} AAA:{aaa}")
        rows.append("| " + " | ".join(cells) + " |")

    st.markdown("\n".join(rows))

    # -------------------------------------------------------------------
    # Export Formats
    # -------------------------------------------------------------------
    st.markdown('<hr class="section-divider">', unsafe_allow_html=True)
    st.markdown("### Export Formats")
    st.caption("Click inside any code block and press Ctrl/Cmd+A then Ctrl/Cmd+C to copy.")

    exp_tab1, exp_tab2, exp_tab3, exp_tab4 = st.tabs(["CSS Variables", "Tailwind Config", "SCSS Variables", "JSON"])

    with exp_tab1:
        css_out = export_css_variables(palette)
        st.code(css_out, language="css")

    with exp_tab2:
        tw_out = export_tailwind_config(palette)
        st.code(tw_out, language="javascript")

    with exp_tab3:
        scss_out = export_scss_variables(palette)
        st.code(scss_out, language="scss")

    with exp_tab4:
        json_out = export_json(palette)
        st.code(json_out, language="json")

else:
    # Empty state
    st.markdown('<hr class="section-divider">', unsafe_allow_html=True)
    st.markdown(
        """
        <div style="text-align:center; padding: 3rem 1rem;">
            <div style="font-size:3rem; margin-bottom:0.5rem;">&#127912;</div>
            <h3 style="color:#475569;">Generate your first palette</h3>
            <p style="color:#94a3b8;">Choose a mode in the sidebar and click <strong>Generate Palette</strong> to get started.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

# ---------------------------------------------------------------------------
# Footer
# ---------------------------------------------------------------------------

st.markdown(
    '<p class="footer-text">AI Color Palette Generator &middot; Built by Jaswanthi Boyapati &middot; Powered by Streamlit &amp; OpenAI</p>',
    unsafe_allow_html=True,
)
