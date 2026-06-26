# Awesome AI Apps

**19 production-ready AI applications** built from scratch — covering autonomous research, multi-agent systems, RAG pipelines, real-time finance, NLP, and generative AI.

Each app is a working product, not a tutorial. Real architecture decisions, real prompt engineering, real AI agent orchestration.

> I built this collection to demonstrate that AI engineering isn't just about calling an API — it's about designing systems where multiple agents collaborate, where research loops self-improve, and where the right architecture turns a language model into a genuinely useful tool.

---

## Why This Matters

We're at an inflection point. The companies that win the next decade will be the ones that know how to **build with AI**, not just talk about it. This repo is my answer to the question: *"What can you actually build?"*

Every app here solves a real problem:
- **Multi-agent orchestration** — not one prompt, but teams of specialized AI agents coordinating to produce better results than any single model call
- **RAG pipelines** — from document ingestion to vector search to grounded generation, implemented two ways (in-memory NumPy and ChromaDB)
- **Autonomous research loops** — inspired by [Karpathy's autoresearch](https://github.com/karpathy/autoresearch), where AI iteratively improves its own output through self-critique
- **Real-time data + AI reasoning** — connecting live market data, YouTube transcripts, and web scraping to LLM analysis
- **Generative AI** — text-to-speech, text-to-image, text-to-website, text-to-podcast

---

## Live Demos

Every app is deployed and running. Click any link to try it out.

**To use the apps:** Enter your [OpenRouter API key](https://openrouter.ai/) in the sidebar. OpenRouter gives you access to Claude, GPT, Gemini, and 200+ models through a single key. Most apps work with any model — pick your favorite.

### Research & Knowledge

| App | Live Demo | What It Does |
|-----|-----------|-------------|
| **AutoResearch Hub** | [Try it](https://6u4s9yhg4xyityt5nwvpmc.streamlit.app/) | Autonomous research loop — generates, self-critiques, improves, keeps/discards, and repeats. Inspired by Karpathy's autoresearch pattern. |
| **AI Deep Research** | [Try it](https://jas1thi-awesome-ai-apps-ai-deep-researchapp-g9jf05.streamlit.app/) | Two-agent pipeline: Research Agent investigates sub-questions, Writer Agent synthesizes a polished report with confidence scoring. |
| **Chat with PDF** | [Try it](https://jas1thi-awesome-ai-apps-chat-with-pdfapp-vbqzgd.streamlit.app/) | Full RAG pipeline — upload PDFs, chunk, embed, retrieve via cosine similarity, chat with source attribution. No external DB needed. |
| **RAG Chat with Docs** | [Try it](https://jas1thi-awesome-ai-apps-rag-chat-docsapp-jisbtm.streamlit.app/) | Production RAG with ChromaDB vector store. Supports PDF, DOCX, TXT, CSV. Three search modes: similarity, hybrid, MMR. Citation mode. |
| **Chat with YouTube** | [Try it](https://jas1thi-awesome-ai-apps-chat-with-youtubeapp-3qasjz.streamlit.app/) | Fetches any YouTube video's transcript and lets you have a conversation with the content. Quick actions: summarize, quiz, study notes. |

### Career & Professional

| App | Live Demo | What It Does |
|-----|-----------|-------------|
| **AI Interview Coach** | [Try it](https://jas1thi-awesome-ai-apps-ai-interview-coachapp-y8jhi3.streamlit.app/) | Multi-agent interview simulator — Interviewer Agent asks company-specific questions across 4 rounds (behavioral, ML, coding, system design). Evaluator Agent scores each answer. |
| **Resume-Job Matcher** | [Try it](https://jas1thi-awesome-ai-apps-resume-job-matcherapp-mkhfdh.streamlit.app/) | Paste a job description, get a fit score across 5 dimensions, gap analysis, tailored resume bullets, personalized cover letter, and application strategy. |
| **Company Research Team** | [Try it](https://jas1thi-awesome-ai-apps-company-research-teamapp-s0bpva.streamlit.app/) | 5 specialized AI agents research a company: Culture Scout, Tech Stack Analyst, Interview Intel, News & Strategy, plus a Coordinator that produces a unified briefing. |
| **AI Salary Coach** | [Try it](https://jas1thi-awesome-ai-apps-ai-salary-coachapp-vu8v4i.streamlit.app/) | Salary research with percentile ranges, offer analyzer, 6 negotiation script templates, and a chat-based negotiation simulator where AI plays the recruiter. |
| **AI Portfolio Generator** | [Try it](https://jas1thi-awesome-ai-apps-ai-portfolio-generatorapp-vbbsqe.streamlit.app/) | Generates a complete, responsive portfolio website as a single HTML file. Three templates, AI-enhanced descriptions, live preview, one-click download. |

### Education & Learning

| App | Live Demo | What It Does |
|-----|-----------|-------------|
| **AI Study Buddy** | [Try it](https://jas1thi-awesome-ai-apps-ai-study-buddyapp-nkdjvi.streamlit.app/) | Interactive AI tutor with 5 modes: Quiz, Socratic Tutor (never gives answers, only guides), Flashcards, PyTorch Code Challenges, and a Progress Dashboard with mastery tracking. |
| **Paper to Flashcards** | [Try it](https://jas1thi-awesome-ai-apps-paper-to-flashcardsapp-dv24s0.streamlit.app/) | Converts ML research papers into spaced-repetition flashcard decks. 15 pre-loaded landmark papers. 6 card types (concept, math, code, interview). Anki-compatible CSV export. |

### Finance & Data

| App | Live Demo | What It Does |
|-----|-----------|-------------|
| **AI Finance Agent** | [Try it](https://jas1thi-awesome-ai-apps-ai-finance-agentapp-sdsy18.streamlit.app/) | Real-time stock analysis — fetches live data via YFinance, renders Plotly candlestick charts, and generates AI-powered bull/bear analysis. Portfolio analyzer with correlation heatmaps. |
| **AI Web Scraper** | [Try it](https://jas1thi-awesome-ai-apps-ai-web-scraperapp-jmzlsu.streamlit.app/) | Describe what data you want in plain English, point it at any URL, and the AI extracts structured data. Batch scraping, CSV/JSON export. |

### Creative & Generative

| App | Live Demo | What It Does |
|-----|-----------|-------------|
| **Blog to Podcast** | [Try it](https://jas1thi-awesome-ai-apps-blog-to-podcastapp-8nrxx3.streamlit.app/) | Converts articles into podcast audio. 4 styles (solo host, two hosts, interview, TL;DR). URL scraping or paste text. OpenAI TTS with 6 voices. |
| [Auferet](https://auferet.com) | AI game master that remembers your world: persistent memory for characters, places, and lore you upload; solo or multiplayer, 5e & Pathfinder 2e | — |
| **AI Meme Generator** | [Try it](https://jas1thi-awesome-ai-apps-ai-meme-generatorapp-9o4huk.streamlit.app/) | Describe a situation — AI generates the meme text and DALL-E 3 creates the image. Pillow overlays text. 6 humor styles. Gallery of past memes. |
| **AI Travel Planner** | [Try it](https://jas1thi-awesome-ai-apps-ai-travel-plannerapp-rzadnc.streamlit.app/) | 3-agent team: Destination Expert, Itinerary Planner, Budget Analyst. Day-by-day itineraries, budget breakdowns, packing lists, local phrases. |

### Developer Tools

| App | Live Demo | What It Does |
|-----|-----------|-------------|
| **AI Code Reviewer** | [Try it](https://jas1thi-awesome-ai-apps-ai-code-reviewerapp-zjflh9.streamlit.app/) | 5 specialized review agents: Bug Hunter, Security Auditor, Performance Optimizer, Clean Code Reviewer, Coordinator. Quality grade A-F. Auto-generates fixes and tests. |
| **AI Tic-Tac-Toe** | [Try it](https://jas1thi-awesome-ai-apps-ai-tic-tac-toeapp-35xmsq.streamlit.app/) | Play against an AI that explains its strategic thinking in real-time. 4 difficulty levels including minimax with alpha-beta pruning. |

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

## How to Use Any App

### Quick Start
```bash
git clone https://github.com/jas1thi/awesome-ai-apps.git
cd awesome-ai-apps/ai-deep-research  # or any app folder
pip install -r requirements.txt
streamlit run app.py
```

### API Key Setup

These apps connect to LLMs through **[OpenRouter](https://openrouter.ai/)** — a unified gateway to 200+ AI models.

1. Go to [openrouter.ai](https://openrouter.ai/) and create a free account
2. Generate an API key from your dashboard
3. Paste the key into the sidebar of any app

That's it. One key gives you access to Claude (Anthropic), GPT (OpenAI), Gemini (Google), and many more. You choose the model inside each app.

> **Why OpenRouter?** Instead of managing separate keys for OpenAI, Anthropic, and Google, OpenRouter gives you a single key that works across all providers. Most apps default to Claude Sonnet, but you can switch to any model with one click.

A few apps have additional features that need specific keys:
- **Blog to Podcast** — audio generation uses OpenAI TTS directly (enter an OpenAI key separately in the sidebar)
- **AI Meme Generator** — image generation uses DALL-E 3 (enter an OpenAI key for image creation)
- **AI Finance Agent** — stock data comes from YFinance (no key needed for market data)

---

## Architecture Highlights

**Multi-Agent Orchestration** — Several apps use teams of specialized agents. For example, the Company Research Team deploys 5 agents (Culture Scout, Tech Stack Analyst, Interview Intel, News & Strategy, Coordinator) that each research independently and then synthesize findings. This isn't a gimmick — it produces genuinely better results than a single prompt because each agent has focused instructions and domain expertise.

**Autonomous Research Loops** — The AutoResearch Hub implements the pattern Andrej Karpathy introduced with [autoresearch](https://github.com/karpathy/autoresearch): generate a result, self-critique it (scoring 1-10), improve it, evaluate whether the improvement is actually better, keep or discard, repeat. This loop consistently produces higher-quality output than a single generation pass.

**RAG (Retrieval-Augmented Generation)** — Two different RAG implementations:
- `chat-with-pdf` uses a lightweight in-memory approach (NumPy cosine similarity) — zero infrastructure needed
- `rag-chat-docs` uses ChromaDB for persistent vector storage with three search strategies (similarity, hybrid keyword+semantic, maximal marginal relevance)

**Shared Design System** — All 19 apps share a unified `shared_theme.py` module that provides consistent typography (DM Sans + Space Grotesk), pastel color palette, glass morphism cards, and polished component overrides. Every app looks like it belongs to the same product family.

---

## Tech Stack

| Layer | Technology |
|-------|-----------|
| **Frontend** | Streamlit, custom CSS design system |
| **LLM Gateway** | OpenRouter (Claude, GPT, Gemini, 200+ models) |
| **Vector Store** | ChromaDB (persistent), NumPy (in-memory) |
| **Data** | YFinance, YouTube Transcript API, BeautifulSoup, PyPDF2 |
| **Visualization** | Plotly (candlestick charts, heatmaps, radar charts) |
| **Audio** | OpenAI TTS (text-to-speech) |
| **Image** | DALL-E 3, Pillow |
| **Document Processing** | PyPDF2, python-docx, markdownify |

---

## Project Structure

```
awesome-ai-apps/
├── shared_theme.py              # Shared pastel UI theme
├── autoresearch-hub/
│   ├── app.py                   # Main application
│   ├── research_engine.py       # Karpathy-loop research engine
│   ├── shared_theme.py          # Local copy for cloud deployment
│   ├── requirements.txt
│   ├── screenshot.png
│   └── README.md
├── ai-deep-research/
│   ├── app.py
│   └── ...
├── ...                          # 17 more app directories
└── README.md
```

Each app is **fully self-contained** — you can deploy any single folder independently.

---

## About Me

I'm Jaswanthi Boyapati — an AI/ML Engineer with a Master's in Data Science. I build things that work.

- [LinkedIn](https://www.linkedin.com/in/jaswanthi-boyapati/)
- [GitHub](https://github.com/jas1thi)

---

## License

MIT License. Use it, learn from it, build on it.
