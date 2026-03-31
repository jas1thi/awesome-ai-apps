# Startup Validator AI

AI-powered startup idea validation tool that delivers instant, structured analysis -- viability scoring, market sizing, competition mapping, go-to-market strategy, and a VC funding verdict.

Built by **Jaswanthi Boyapati** | AI Engineer

---

## Features

- **Viability Score (0-100)** displayed as a bold top-level metric
- **Market Sizing** with TAM / SAM / SOM estimates
- **Competition Analysis** identifying real competitors and your differentiation
- **Strengths & Risks** broken down as actionable bullet points
- **Go-to-Market Strategy** suggestions tailored to your idea
- **Monetization Recommendations** based on your revenue model
- **VC Verdict** -- "Would a VC fund this?" with reasoning
- **Radar Chart** (Plotly) scoring Innovation, Market Size, Feasibility, Revenue Potential, and Defensibility
- **Pivot Suggestions** with 3 alternative angles to explore
- **Pre-loaded example ideas** for quick testing
- **Export** your full validation report as a downloadable text file
- Modern, startup-themed UI with gradient backgrounds, glassmorphism cards, and custom CSS

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Frontend | Streamlit |
| AI | OpenAI GPT-4o |
| Charts | Plotly |
| Config | python-dotenv |

## Quick Start

```bash
# 1. Clone or navigate to the project
cd startup-validator

# 2. Create a virtual environment (recommended)
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Set your OpenAI API key
cp .env.example .env
# Edit .env and paste your real key

# 5. Run the app
streamlit run app.py
```

You can also paste your API key directly in the sidebar at runtime.

## Example Ideas Included

- **AI tutor for coding** -- Personalized AI coding mentor in VS Code
- **Vertical SaaS for dentists** -- All-in-one dental practice management
- **Marketplace for freelance AI engineers** -- Curated talent marketplace for AI/ML projects

## Project Structure

```
startup-validator/
  app.py              # Main Streamlit application
  requirements.txt    # Python dependencies
  .env.example        # Environment variable template
  README.md           # This file
```

## License

MIT

---

*Built by Jaswanthi Boyapati*
