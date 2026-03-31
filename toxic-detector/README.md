# Toxic Comment Detector

A Streamlit-powered NLP dashboard that analyzes text for toxicity across six categories using rule-based heuristics or AI-powered deep analysis.

**Built by Jaswanthi Boyapati** | AI Engineer | [Portfolio Project]

---

## Features

- **Dual Analysis Modes**
  - **Rule-Based** (no API needed): Keyword matching, regex patterns, sentiment heuristics
  - **AI-Powered** (OpenAI GPT): Context-aware, nuanced toxicity detection
- **6 Toxicity Categories**: Toxic, Severe Toxic, Obscene, Threat, Insult, Identity Hate
- **Visual Dashboard**: Color-coded progress bars (green/yellow/red) and Plotly bar charts
- **Batch Analysis**: Paste multiple comments and get a summary table with per-comment scores
- **Overall Verdict**: Safe, Mild, Toxic, or Severely Toxic with visual indicators
- **Session Stats Sidebar**: Total analyzed, % toxic, most common category
- **Preloaded Examples**: Demo-ready with safe and toxic example comments
- **Educational Section**: Learn how toxicity detection works, its applications, and limitations

## Tech Stack

- Python, Streamlit, Plotly, OpenAI API
- Rule-based NLP: regex pattern matching, keyword scoring, heuristic dampening

## Quick Start

```bash
# Clone or navigate to the project directory
cd toxic-detector

# Create a virtual environment (recommended)
python -m venv venv
source venv/bin/activate  # macOS/Linux
# venv\Scripts\activate   # Windows

# Install dependencies
pip install -r requirements.txt

# (Optional) Set up OpenAI API key for AI-powered mode
cp .env.example .env
# Edit .env and add your key

# Run the app
streamlit run app.py
```

The app will open in your browser at `http://localhost:8501`.

## Project Structure

```
toxic-detector/
├── app.py              # Main Streamlit application
├── analyzer.py         # Rule-based toxicity analyzer class
├── requirements.txt    # Python dependencies
├── .env.example        # Environment variable template
└── README.md           # This file
```

## How It Works

### Rule-Based Analysis
The rule-based analyzer scores comments by:
1. **Keyword matching** against curated word lists for each toxicity category
2. **Regex pattern detection** for threats and identity-hate indicators
3. **Aggression heuristics** based on excessive capitalization and exclamation marks
4. **Positive dampening** that reduces scores when friendly/constructive language is present

### AI-Powered Analysis
When an OpenAI API key is provided, the app sends comments to GPT for nuanced analysis that better handles sarcasm, implicit toxicity, and context-dependent language.

## Disclaimer

This project is built for **educational and portfolio demonstration purposes**. It is not intended for production content moderation. Key considerations:

- The keyword lists use mild, non-offensive terms for demonstration
- No toxicity model is perfect; false positives and negatives will occur
- Automated detection should always be supplemented with human review
- Cultural context matters; toxicity norms vary across communities
- This tool should not be used as the sole basis for censorship or punitive action

**Responsible AI use** means understanding the limitations of automated systems and designing human-in-the-loop workflows for high-stakes decisions.

## License

MIT License. Free to use, modify, and distribute.
