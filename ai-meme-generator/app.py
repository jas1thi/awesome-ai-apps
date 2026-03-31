"""
AI Meme Generator - Describe a situation, AI creates the perfect meme.
Inspired by awesome-llm-apps. Uses GPT-4o for wit and DALL-E 3 for visuals.
"""

import sys
import streamlit as st
import openai
import requests
import json
import os
import time
from pathlib import Path
from datetime import datetime
from PIL import Image
from io import BytesIO

# ---------------------------------------------------------------------------
# Page config
# ---------------------------------------------------------------------------
st.set_page_config(
    page_title="AI Meme Generator",
    page_icon="😂",
    layout="wide",
    initial_sidebar_state="expanded",
)

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from shared_theme import inject_theme, app_header

inject_theme()

# ---------------------------------------------------------------------------
# Gallery directory
# ---------------------------------------------------------------------------
GALLERY_DIR = Path(__file__).parent / "meme_gallery"
GALLERY_DIR.mkdir(exist_ok=True)

# ---------------------------------------------------------------------------
# Session state defaults
# ---------------------------------------------------------------------------
if "meme_history" not in st.session_state:
    st.session_state.meme_history = []
if "current_meme" not in st.session_state:
    st.session_state.current_meme = None
if "generating" not in st.session_state:
    st.session_state.generating = False

# ---------------------------------------------------------------------------
# Meme styles
# ---------------------------------------------------------------------------
MEME_STYLES = {
    "Classic": {
        "emoji": "🎭",
        "description": "Bold Impact font style, classic meme format",
        "prompt_hint": "classic internet meme style with bold white text with black outline at top and bottom",
    },
    "Modern": {
        "emoji": "✨",
        "description": "Clean, minimalist, contemporary humor",
        "prompt_hint": "clean modern minimalist meme style, simple and elegant",
    },
    "Tech / Programming": {
        "emoji": "💻",
        "description": "Developer humor, code jokes, tech culture",
        "prompt_hint": "tech and programming themed meme, developer humor style",
    },
    "AI / ML": {
        "emoji": "🤖",
        "description": "Machine learning, neural nets, data science",
        "prompt_hint": "AI and machine learning themed meme, futuristic tech style",
    },
    "Corporate / Office": {
        "emoji": "🏢",
        "description": "Workplace humor, meetings, emails",
        "prompt_hint": "corporate office humor meme style, workplace setting",
    },
    "Academic": {
        "emoji": "🎓",
        "description": "Research, papers, university life",
        "prompt_hint": "academic and university humor meme style, scholarly setting",
    },
}

# ---------------------------------------------------------------------------
# Quick meme templates
# ---------------------------------------------------------------------------
QUICK_TEMPLATES = [
    "When the model finally converges",
    "Me explaining AI to my parents",
    "Debug mode at 3 AM",
    "When you forget to save your Jupyter notebook",
    "Job interview vs actual job",
]

# ---------------------------------------------------------------------------
# OpenAI helpers
# ---------------------------------------------------------------------------

def get_openrouter_client() -> openai.OpenAI:
    """Return an OpenRouter client using the API key from the sidebar."""
    api_key = st.session_state.get("openrouter_api_key", "")
    if not api_key:
        st.error("Please enter your OpenRouter API key in the sidebar.")
        st.stop()
    return openai.OpenAI(api_key=api_key, base_url="https://openrouter.ai/api/v1")


def get_dalle_client() -> openai.OpenAI:
    """Return a direct OpenAI client for DALL-E image generation."""
    api_key = st.session_state.get("openai_api_key", "")
    if not api_key:
        st.error("Please enter your OpenAI API key for DALL-E in the sidebar.")
        st.stop()
    return openai.OpenAI(api_key=api_key)


def generate_meme_text(client: openai.OpenAI, prompt: str, style: str) -> dict:
    """Use GPT-4o to generate meme text and an image description."""
    style_info = MEME_STYLES[style]
    system_msg = (
        "You are a hilarious meme creator. Given a situation or topic, generate meme content.\n"
        "Return ONLY valid JSON with these keys:\n"
        '  "top_text": short punchy setup text for the top of the meme,\n'
        '  "bottom_text": the punchline for the bottom of the meme,\n'
        '  "image_prompt": a detailed description of the meme image (DO NOT include any text in the image description, '
        "the text will be overlaid separately),\n"
        '  "format_suggestion": a short label for the meme format (e.g. "Drake meme", "Distracted boyfriend", '
        '"Two buttons", or an original idea)\n\n'
        f"Meme style: {style} - {style_info['description']}\n"
        f"Visual hint: {style_info['prompt_hint']}\n\n"
        "Make it genuinely funny, relatable, and internet-culture savvy. Keep text SHORT."
    )

    response = client.chat.completions.create(
        model="anthropic/claude-sonnet-4.6",
        messages=[
            {"role": "system", "content": system_msg},
            {"role": "user", "content": f"Create a meme about: {prompt}"},
        ],
        temperature=1.0,
        max_tokens=500,
    )

    raw = response.choices[0].message.content.strip()
    # Strip markdown code fences if present
    if raw.startswith("```"):
        raw = raw.split("\n", 1)[1]
        if raw.endswith("```"):
            raw = raw[:-3]
        raw = raw.strip()

    return json.loads(raw)


def generate_meme_image(client: openai.OpenAI, image_prompt: str, style: str) -> str:
    """Use DALL-E 3 to generate a meme image. Returns the image URL."""
    style_hint = MEME_STYLES[style]["prompt_hint"]
    full_prompt = (
        f"{image_prompt}\n\n"
        f"Style: {style_hint}. "
        "The image should be funny, expressive, and meme-worthy. "
        "Do NOT include any text or words in the image."
    )

    response = client.images.generate(
        model="dall-e-3",
        prompt=full_prompt,
        size="1024x1024",
        quality="standard",
        n=1,
    )

    return response.data[0].url


def overlay_text_on_image(image: Image.Image, top_text: str, bottom_text: str) -> Image.Image:
    """
    Overlay meme text on the image using Pillow.
    Uses a large bold font with black outline for classic meme look.
    """
    from PIL import ImageDraw, ImageFont

    img = image.copy()
    draw = ImageDraw.Draw(img)
    width, height = img.size

    # Try to load a bold font; fall back to default
    font_size = int(width / 14)
    try:
        font = ImageFont.truetype("/System/Library/Fonts/Supplemental/Impact.ttf", font_size)
    except (OSError, IOError):
        try:
            font = ImageFont.truetype("/usr/share/fonts/truetype/msttcorefonts/Impact.ttf", font_size)
        except (OSError, IOError):
            try:
                font = ImageFont.truetype("Impact.ttf", font_size)
            except (OSError, IOError):
                font = ImageFont.load_default()

    def draw_outlined_text(text: str, y_center: int):
        """Draw white text with black outline, centered horizontally."""
        text = text.upper()
        bbox = draw.textbbox((0, 0), text, font=font)
        tw = bbox[2] - bbox[0]
        th = bbox[3] - bbox[1]
        x = (width - tw) / 2
        y = y_center - th / 2

        # Black outline
        outline_width = max(2, font_size // 18)
        for dx in range(-outline_width, outline_width + 1):
            for dy in range(-outline_width, outline_width + 1):
                if dx != 0 or dy != 0:
                    draw.text((x + dx, y + dy), text, font=font, fill="black")
        # White fill
        draw.text((x, y), text, font=font, fill="white")

    # Draw top text near top, bottom text near bottom
    if top_text:
        draw_outlined_text(top_text, int(height * 0.08))
    if bottom_text:
        draw_outlined_text(bottom_text, int(height * 0.90))

    return img


def save_meme(image: Image.Image, meme_data: dict) -> str:
    """Save meme to the gallery directory. Returns the file path."""
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"meme_{timestamp}.png"
    filepath = GALLERY_DIR / filename
    image.save(str(filepath))

    # Save metadata
    meta_path = GALLERY_DIR / f"meme_{timestamp}.json"
    meta_path.write_text(json.dumps(meme_data, indent=2))

    return str(filepath)


def load_gallery() -> list[dict]:
    """Load all memes from the gallery directory."""
    memes = []
    for img_path in sorted(GALLERY_DIR.glob("meme_*.png"), reverse=True):
        meta_path = img_path.with_suffix(".json")
        meta = {}
        if meta_path.exists():
            try:
                meta = json.loads(meta_path.read_text())
            except json.JSONDecodeError:
                pass
        memes.append({"image_path": str(img_path), "metadata": meta})
    return memes


# ---------------------------------------------------------------------------
# Sidebar
# ---------------------------------------------------------------------------
with st.sidebar:
    st.markdown("## Settings")
    openrouter_key = st.text_input(
        "OpenRouter API Key",
        type="password",
        placeholder="sk-or-...",
        help="Your OpenRouter API key (openrouter.ai)",
    )
    if openrouter_key:
        st.session_state["openrouter_api_key"] = openrouter_key

    openai_key = st.text_input(
        "OpenAI API Key (for DALL-E)",
        type="password",
        placeholder="sk-...",
        help="Direct OpenAI key required for DALL-E image generation",
    )
    if openai_key:
        st.session_state["openai_api_key"] = openai_key
    st.warning("Note: Image generation requires a direct OpenAI API key for DALL-E.")

    st.markdown("---")
    st.markdown("## Meme Style")
    selected_style = st.radio(
        "Pick a vibe",
        options=list(MEME_STYLES.keys()),
        format_func=lambda s: f"{MEME_STYLES[s]['emoji']}  {s}",
        index=0,
    )
    st.caption(MEME_STYLES[selected_style]["description"])

    st.markdown("---")
    st.markdown(
        "Built with Streamlit + OpenRouter + DALL-E 3  \n"
        "Inspired by [awesome-llm-apps](https://github.com/Shubhamsaboo/awesome-llm-apps)"
    )

# ---------------------------------------------------------------------------
# Header
# ---------------------------------------------------------------------------
app_header("AI Meme Generator", "Describe a situation and let AI create the perfect meme", "creative")

# ---------------------------------------------------------------------------
# Quick templates
# ---------------------------------------------------------------------------
st.markdown("#### Quick Templates")
template_cols = st.columns(len(QUICK_TEMPLATES) + 1)

chosen_template = None
for i, tmpl in enumerate(QUICK_TEMPLATES):
    if template_cols[i].button(f"🎯 {tmpl}", use_container_width=True):
        chosen_template = tmpl

if template_cols[-1].button("🎲 Surprise Me!", use_container_width=True):
    chosen_template = "Something completely random and hilarious"

# ---------------------------------------------------------------------------
# Main input
# ---------------------------------------------------------------------------
st.markdown("---")

col_input, col_btn = st.columns([4, 1])
with col_input:
    user_prompt = st.text_input(
        "Describe your meme idea",
        value=chosen_template or "",
        placeholder="e.g. When the intern pushes to production on Friday...",
        label_visibility="collapsed",
    )
with col_btn:
    generate_clicked = st.button("Generate Meme", type="primary", use_container_width=True)

# ---------------------------------------------------------------------------
# Generation logic
# ---------------------------------------------------------------------------
if generate_clicked and user_prompt:
    router_client = get_openrouter_client()
    dalle_client = get_dalle_client()

    with st.status("Cooking up your meme...", expanded=True) as status:
        # Step 1 - generate text
        st.write("Brainstorming the perfect joke...")
        try:
            meme_data = generate_meme_text(router_client, user_prompt, selected_style)
        except Exception as e:
            st.error(f"Text generation failed: {e}")
            st.stop()

        top_text = meme_data.get("top_text", "")
        bottom_text = meme_data.get("bottom_text", "")
        image_prompt = meme_data.get("image_prompt", user_prompt)
        format_suggestion = meme_data.get("format_suggestion", "Original")

        st.write(f"Format: **{format_suggestion}**")
        st.write(f'Top: *"{top_text}"*')
        st.write(f'Bottom: *"{bottom_text}"*')

        # Step 2 - generate image
        st.write("Generating the image with DALL-E 3...")
        try:
            image_url = generate_meme_image(dalle_client, image_prompt, selected_style)
        except Exception as e:
            st.error(f"Image generation failed: {e}")
            st.stop()

        # Step 3 - download and overlay text
        st.write("Adding the finishing touches...")
        try:
            img_response = requests.get(image_url, timeout=30)
            img_response.raise_for_status()
            base_image = Image.open(BytesIO(img_response.content)).convert("RGBA")
        except Exception as e:
            st.error(f"Failed to download image: {e}")
            st.stop()

        final_image = overlay_text_on_image(base_image, top_text, bottom_text)

        # Step 4 - save
        meme_data["prompt"] = user_prompt
        meme_data["style"] = selected_style
        meme_data["timestamp"] = datetime.now().isoformat()
        saved_path = save_meme(final_image, meme_data)
        meme_data["saved_path"] = saved_path

        st.session_state.current_meme = {
            "image": final_image,
            "data": meme_data,
            "path": saved_path,
        }
        st.session_state.meme_history.insert(0, meme_data)

        status.update(label="Meme ready!", state="complete", expanded=False)

elif generate_clicked and not user_prompt:
    st.warning("Type something first! What should the meme be about?")

# ---------------------------------------------------------------------------
# Display current meme
# ---------------------------------------------------------------------------
if st.session_state.current_meme:
    meme = st.session_state.current_meme

    st.markdown("---")
    st.markdown("### Your Meme")

    display_col, info_col = st.columns([3, 1])

    with display_col:
        st.markdown('<div class="meme-card">', unsafe_allow_html=True)
        st.image(meme["image"], use_container_width=True)
        st.markdown("</div>", unsafe_allow_html=True)

    with info_col:
        data = meme["data"]
        st.markdown(f"**Format:** {data.get('format_suggestion', 'N/A')}")
        st.markdown(f"**Style:** {MEME_STYLES.get(data.get('style', ''), {}).get('emoji', '')} {data.get('style', '')}")
        st.markdown(f"**Top text:** {data.get('top_text', '')}")
        st.markdown(f"**Bottom text:** {data.get('bottom_text', '')}")

        st.markdown("---")

        # Download button
        buf = BytesIO()
        meme["image"].save(buf, format="PNG")
        st.download_button(
            label="Download PNG",
            data=buf.getvalue(),
            file_name=f"meme_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png",
            mime="image/png",
            use_container_width=True,
        )

        # Regenerate button
        if st.button("Regenerate", use_container_width=True):
            st.session_state.current_meme = None
            st.rerun()

# ---------------------------------------------------------------------------
# Gallery
# ---------------------------------------------------------------------------
st.markdown("---")
st.markdown("### Meme Gallery")

gallery_memes = load_gallery()

if not gallery_memes:
    st.info("No memes yet! Generate your first one above.")
else:
    # Show memes in a responsive grid
    cols_per_row = 4
    for row_start in range(0, len(gallery_memes), cols_per_row):
        row_memes = gallery_memes[row_start : row_start + cols_per_row]
        cols = st.columns(cols_per_row)
        for col, meme_item in zip(cols, row_memes):
            with col:
                try:
                    img = Image.open(meme_item["image_path"])
                    st.image(img, use_container_width=True)
                    meta = meme_item.get("metadata", {})
                    caption = meta.get("prompt", "")[:50]
                    if caption:
                        st.caption(caption)
                except Exception:
                    st.caption("Could not load image")

    st.caption(f"Total memes: {len(gallery_memes)}")

# ---------------------------------------------------------------------------
# Footer
# ---------------------------------------------------------------------------
st.markdown("---")
st.markdown(
    "<div style='text-align:center; color:#666; padding:1rem;'>"
    "Made with laughs, Streamlit, OpenRouter, and DALL-E 3 | "
    "Inspired by <a href='https://github.com/Shubhamsaboo/awesome-llm-apps' style='color:#48dbfb;'>awesome-llm-apps</a>"
    "</div>",
    unsafe_allow_html=True,
)
