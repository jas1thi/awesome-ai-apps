# LLM Price Arena

A sleek, interactive dashboard for comparing pricing across all major LLM providers. No API keys needed -- this is a pure data and visualization tool built with Streamlit and Plotly.

## Features

- **Comprehensive Pricing Data** -- Side-by-side comparison of 20+ models from OpenAI, Anthropic, Google, Meta, Mistral, and DeepSeek
- **Interactive Cost Calculator** -- Enter your expected monthly token usage and instantly see costs ranked cheapest-first
- **Smart Filtering** -- Filter by use case (chat, coding, reasoning), budget range, and context window requirements
- **Best Value Engine** -- Automated recommendations based on your specific needs
- **Professional Charts** -- Plotly bar charts for cost comparison and scatter plots for price-vs-performance analysis

## Quick Start

```bash
pip install -r requirements.txt
streamlit run app.py
```

Then open http://localhost:8501 in your browser.

## Tech Stack

- Python 3.10+
- Streamlit
- Plotly
- Pandas

## Data Sources

Pricing data is sourced from official provider documentation and is hardcoded for offline use. Last updated March 2026.

---

Built by **Jaswanthi Boyapati** | AI Engineer
