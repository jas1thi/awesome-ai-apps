# AI Color Palette Generator

A Streamlit web app that generates beautiful, export-ready color palettes using OpenAI or built-in color theory algorithms.

**Built by Jaswanthi Boyapati** -- AI Engineer, MS in Data Science, AWS Certified.

---

## Features

- **AI-powered palette generation** -- Describe a mood, brand, or vibe (e.g., "tropical sunset beach party") and get a curated palette via OpenAI.
- **Random palette generator** -- Works without any API key using color harmony algorithms: Complementary, Analogous, Triadic, Split-Complementary, and Tetradic.
- **Quick presets** -- Corporate, Playful, Dark Mode, Nature, Retro, Neon, Minimal, Luxury.
- **Adjustable palette size** -- 3 to 8 colors per palette.
- **Rich color cards** -- Each color displays a large swatch, hex code, RGB values, and an approximate color name.
- **Palette variations** -- Instantly view lighter, darker, and monochromatic versions of your palette.
- **WCAG accessibility checker** -- Contrast ratios for every text/background pair with AA and AAA pass/fail ratings.
- **Export formats** -- Copy-ready CSS custom properties, Tailwind config, SCSS variables, and JSON.
- **Modern UI** -- Clean white background with colorful gradient accents and responsive layout.

## Quick Start

```bash
# 1. Clone or download this project
cd color-palette-ai

# 2. Create a virtual environment (recommended)
python -m venv venv
source venv/bin/activate  # macOS/Linux
# venv\Scripts\activate   # Windows

# 3. Install dependencies
pip install -r requirements.txt

# 4. (Optional) Add your OpenAI key for AI mode
cp .env.example .env
# Edit .env and add your key

# 5. Run the app
streamlit run app.py
```

The app opens at `http://localhost:8501`.

> **Tip:** You can use the Random mode with zero configuration -- no API key needed.

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Frontend | Streamlit, custom HTML/CSS |
| AI | OpenAI GPT-4o-mini |
| Color Science | Pure Python (colorsys, custom utilities) |
| Config | python-dotenv |

## Project Structure

```
color-palette-ai/
  app.py             # Main Streamlit application
  color_utils.py     # Color conversion, contrast, harmony utilities
  requirements.txt   # Python dependencies
  .env.example       # Environment variable template
  README.md          # This file
```

## License

MIT

---

*Built with Streamlit and OpenAI by Jaswanthi Boyapati.*
