# ArXiv TL;DR

AI-powered research paper summarizer. Paste any arXiv URL or paper ID and get a structured, readable summary in seconds.

## Features

- **3-Sentence TL;DR** -- get the gist of any paper instantly
- **Key Contributions** -- bullet-point breakdown of what the paper adds to the field
- **Explain Like I'm 5** -- jargon-free explanation anyone can understand
- **Limitations & Future Work** -- critical analysis of gaps and next steps
- **Related Papers & Topics** -- discover connected research
- **Paper Metadata** -- title, authors, date, arXiv categories displayed cleanly
- **History Sidebar** -- recently summarized papers tracked in-session
- **Copy-to-Clipboard** -- one-click copy for every section
- Clean, academic-styled typography with custom CSS

## Tech Stack

- **Frontend:** Streamlit
- **LLM:** OpenAI GPT-4o-mini
- **Data Source:** arXiv API (via `arxiv` Python library)
- **Language:** Python 3.10+

## Setup

```bash
# Clone the repo
git clone https://github.com/jaswanthiboyapati/arxiv-tldr.git
cd arxiv-tldr

# Create a virtual environment (recommended)
python -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Set your OpenAI API key
cp .env.example .env
# Edit .env and add your key, then:
export OPENAI_API_KEY=your_key_here

# Run the app
streamlit run app.py
```

The app will open at `http://localhost:8501`. You can also enter your API key directly in the UI.

## Usage

1. Paste an arXiv URL (e.g., `https://arxiv.org/abs/2301.07041`) or a bare paper ID (e.g., `2301.07041`).
2. Click **Summarize**.
3. Read the structured summary, expand sections as needed, and copy any section to your clipboard.

## Built By

**Jaswanthi Boyapati** -- AI Engineer | MS Data Science | AWS Certified

## License

MIT
