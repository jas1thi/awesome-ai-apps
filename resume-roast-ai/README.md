# ResumeRoast AI 🔥

> **Get your resume roasted by AI before recruiters do.**

![Python](https://img.shields.io/badge/Python-3.10+-3776AB?logo=python&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-1.30+-FF4B4B?logo=streamlit&logoColor=white)
![OpenAI](https://img.shields.io/badge/OpenAI-GPT--4o--mini-412991?logo=openai&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-green)

An AI-powered resume analyzer that gives you brutally honest feedback, constructive coaching, or ATS optimization tips -- so you can fix your resume before a recruiter throws it out.

## Screenshots

<!-- Add screenshots here -->
| Upload | Analysis | Export |
|--------|----------|--------|
| *coming soon* | *coming soon* | *coming soon* |

## Features

- **Three Analysis Modes**
  - **Roast Mode** -- Brutally honest, witty, no-holds-barred feedback
  - **Coach Mode** -- Encouraging, constructive career-coach advice
  - **ATS Scanner** -- Keyword optimization and ATS compatibility check
- **Resume Upload** -- Supports PDF, DOCX, and TXT files
- **Overall Score** (0-100) with section-by-section breakdown
- **Top 5 Improvements** -- Actionable items ranked by impact
- **ATS Keyword Score** with missing keyword suggestions
- **Sample Resume** -- One-click demo with a built-in example
- **Export** -- Download your analysis report as a text file
- **Polished UI** -- Dark gradient theme, modern layout with tabs and metrics

## Setup

### 1. Clone the repo

```bash
git clone https://github.com/jaswanthiboyapati/resume-roast-ai.git
cd resume-roast-ai
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Set your OpenAI API key

```bash
cp .env.example .env
# Edit .env and add your key
```

Or export it directly:

```bash
export OPENAI_API_KEY="sk-..."
```

### 4. Run the app

```bash
streamlit run app.py
```

The app will open at `http://localhost:8501`.

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Frontend | Streamlit, Custom CSS |
| AI/LLM | OpenAI GPT-4o-mini |
| PDF Parsing | PyPDF2 |
| DOCX Parsing | python-docx |
| Config | python-dotenv |

## Project Structure

```
resume-roast-ai/
  app.py              # Main Streamlit application
  requirements.txt    # Python dependencies
  sample_resume.txt   # Demo resume for one-click testing
  .env.example        # Environment variable template
  README.md           # This file
```

## Built By

**Jaswanthi Boyapati** -- AI Engineer

- [LinkedIn](https://linkedin.com/in/jaswanthiboyapati)
- [GitHub](https://github.com/jaswanthiboyapati)
