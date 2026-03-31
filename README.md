# Awesome AI Apps

A curated collection of 19 AI-powered Streamlit applications covering research, productivity, finance, education, and creative tools. Each app is self-contained, cleanly structured, and ready to run.

All apps share a unified pastel UI theme and are built on top of OpenAI's GPT-4o (via OpenRouter or direct API).

---

## Apps

| # | App | Description | Key Tech |
|---|-----|-------------|----------|
| 1 | [autoresearch-hub](./autoresearch-hub) | Autonomous research agent using Karpathy's iterative improve-evaluate loop | GPT-4o, BeautifulSoup, Markdownify |
| 2 | [ai-deep-research](./ai-deep-research) | Two-stage Research Agent + Writer Agent pipeline for comprehensive reports | GPT-4o, BeautifulSoup |
| 3 | [company-research-team](./company-research-team) | Multi-agent team that researches a company from five angles for interview prep | GPT-4o, Multi-Agent |
| 4 | [ai-interview-coach](./ai-interview-coach) | Technical interview simulator with company-specific questions and scorecards | GPT-4o |
| 5 | [resume-job-matcher](./resume-job-matcher) | Analyzes job postings against your profile and generates tailored materials | GPT-4o, BeautifulSoup |
| 6 | [ai-salary-coach](./ai-salary-coach) | Salary research, negotiation scripts, and offer analysis | GPT-4o, Plotly |
| 7 | [ai-portfolio-generator](./ai-portfolio-generator) | Generates a deployable portfolio website from your profile in one click | GPT-4o |
| 8 | [ai-study-buddy](./ai-study-buddy) | Interactive Socratic tutor with quizzes, flashcards, and progress tracking | GPT-4o, Plotly |
| 9 | [paper-to-flashcards](./paper-to-flashcards) | Converts ML/AI papers into spaced-repetition flashcard decks | GPT-4o |
| 10 | [chat-with-pdf](./chat-with-pdf) | Upload PDFs and chat with their contents using in-memory RAG | GPT-4o, PyPDF2, NumPy |
| 11 | [chat-with-youtube](./chat-with-youtube) | Ask questions about any YouTube video using its transcript | GPT-4o, YouTube Transcript API |
| 12 | [rag-chat-docs](./rag-chat-docs) | Upload documents, build a vector store, and chat with your files | GPT-4o, ChromaDB, PyPDF2 |
| 13 | [ai-finance-agent](./ai-finance-agent) | Natural language stock analysis with real-time market data | GPT-4o, YFinance, Plotly |
| 14 | [blog-to-podcast](./blog-to-podcast) | Converts blog posts into podcast-style audio with OpenAI TTS | GPT-4o, OpenAI TTS |
| 15 | [ai-web-scraper](./ai-web-scraper) | AI-powered web scraper that extracts structured data from any URL | GPT-4o, BeautifulSoup |
| 16 | [ai-code-reviewer](./ai-code-reviewer) | Multi-agent code reviewer with specialized review perspectives | GPT-4o, Multi-Agent |
| 17 | [ai-meme-generator](./ai-meme-generator) | Describe a situation and AI creates the perfect meme | GPT-4o, DALL-E 3, Pillow |
| 18 | [ai-travel-planner](./ai-travel-planner) | Three specialized agents collaborate to create detailed travel itineraries | GPT-4o, Multi-Agent |
| 19 | [ai-tic-tac-toe](./ai-tic-tac-toe) | Play tic-tac-toe against an AI that explains its strategic thinking | GPT-4o |

---

## Screenshots

| | | |
|:---:|:---:|:---:|
| ![AutoResearch Hub](autoresearch-hub/screenshot.png) | ![AI Deep Research](ai-deep-research/screenshot.png) | ![Company Research Team](company-research-team/screenshot.png) |
| **AutoResearch Hub** | **AI Deep Research** | **Company Research Team** |
| ![AI Interview Coach](ai-interview-coach/screenshot.png) | ![Resume-Job Matcher](resume-job-matcher/screenshot.png) | ![AI Salary Coach](ai-salary-coach/screenshot.png) |
| **AI Interview Coach** | **Resume-Job Matcher** | **AI Salary Coach** |
| ![AI Study Buddy](ai-study-buddy/screenshot.png) | ![Paper to Flashcards](paper-to-flashcards/screenshot.png) | ![Chat with PDF](chat-with-pdf/screenshot.png) |
| **AI Study Buddy** | **Paper to Flashcards** | **Chat with PDF** |
| ![AI Finance Agent](ai-finance-agent/screenshot.png) | ![Chat with YouTube](chat-with-youtube/screenshot.png) | ![RAG Chat](rag-chat-docs/screenshot.png) |
| **AI Finance Agent** | **Chat with YouTube** | **RAG Chat with Docs** |
| ![Blog to Podcast](blog-to-podcast/screenshot.png) | ![AI Web Scraper](ai-web-scraper/screenshot.png) | ![AI Code Reviewer](ai-code-reviewer/screenshot.png) |
| **Blog to Podcast** | **AI Web Scraper** | **AI Code Reviewer** |
| ![AI Meme Generator](ai-meme-generator/screenshot.png) | ![AI Travel Planner](ai-travel-planner/screenshot.png) | ![AI Tic-Tac-Toe](ai-tic-tac-toe/screenshot.png) |
| **AI Meme Generator** | **AI Travel Planner** | **AI Tic-Tac-Toe** |
| ![AI Portfolio Generator](ai-portfolio-generator/screenshot.png) | | |
| **AI Portfolio Generator** | | |

---

## Quick Start

**Prerequisites:** Python 3.10+, an [OpenAI API key](https://platform.openai.com/api-keys) (or [OpenRouter](https://openrouter.ai/) key depending on the app).

```bash
# Clone the repo
git clone https://github.com/jas1thi/awesome-ai-apps.git
cd awesome-ai-apps

# Pick any app
cd ai-deep-research

# Install dependencies
pip install -r requirements.txt

# Run it
streamlit run app.py
```

Each app will prompt for an API key in the sidebar on first launch.

---

## Project Structure

```
awesome-ai-apps/
├── shared_theme.py          # Shared pastel UI theme used by all apps
├── autoresearch-hub/
│   ├── app.py
│   ├── research_engine.py
│   └── requirements.txt
├── ai-deep-research/
│   ├── app.py
│   └── requirements.txt
├── company-research-team/
│   ├── app.py
│   └── requirements.txt
├── ...                      # 16 more app directories
└── README.md
```

Each app directory contains at minimum:
- `app.py` -- the Streamlit application
- `requirements.txt` -- Python dependencies

---

## Built With

- **[Streamlit](https://streamlit.io/)** -- UI framework for all apps
- **[OpenAI API](https://platform.openai.com/)** -- GPT-4o for reasoning, DALL-E 3 for image generation, TTS for audio
- **[OpenRouter](https://openrouter.ai/)** -- LLM routing (used by some apps)
- **[ChromaDB](https://www.trychroma.com/)** -- Vector store for RAG apps
- **[YFinance](https://github.com/ranaroussi/yfinance)** -- Real-time financial data
- **[Plotly](https://plotly.com/python/)** -- Interactive charts and visualizations
- **[BeautifulSoup](https://www.crummy.com/software/BeautifulSoup/)** -- Web scraping

---

## License

This project is open source and available under the [MIT License](LICENSE).
