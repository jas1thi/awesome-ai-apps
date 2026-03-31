# PromptDuel

A side-by-side LLM prompt comparison tool built with Streamlit. Pit two prompts against each other, compare model outputs, and find what works best.

## Features

- **Side-by-side prompt dueling** -- run two prompts simultaneously and compare results
- **Multi-model support** -- GPT-4o, GPT-4o-mini, Claude Sonnet, Claude Haiku (via OpenAI-compatible API)
- **Tunable parameters** -- temperature and max tokens sliders for each side
- **Performance metrics** -- response time, token count, and estimated cost comparison
- **18 pre-built prompt templates** across Coding, Writing, Analysis, and Creative categories
- **Favorites system** -- save your best prompts for quick reuse
- **Duel history** -- review past comparisons in the sidebar
- **Vote system** -- pick the winner and track your preferences over time
- **Gaming-inspired UI** -- purple/blue gradient theme with dramatic result reveals

## Quick Start

```bash
# Install dependencies
pip install -r requirements.txt

# Set up your API key
cp .env.example .env
# Edit .env and add your OpenAI API key

# Run the app
streamlit run app.py
```

## Project Structure

```
prompt-duel/
  app.py           # Main Streamlit application
  templates.py     # 18 pre-built prompt templates
  requirements.txt # Python dependencies
  .env.example     # Environment variable template
  README.md        # This file
```

## How It Works

1. Enter prompts on the left and right sides (or load from the template library)
2. Choose a model and tweak temperature/max tokens for each side
3. Hit **DUEL!** to run both prompts
4. Compare outputs, metrics, and vote for the winner

## Tech Stack

- **Streamlit** -- UI framework
- **OpenAI Python SDK** -- LLM API calls
- **Python 3.10+**

## Built By

**Jaswanthi Boyapati** -- AI Engineer | MS Data Science | AWS Certified

[LinkedIn](https://linkedin.com/in/jaswanthiboyapati) | [GitHub](https://github.com/jaswanthiboyapati)
