# GitFolio Analyzer

A GitHub profile analyzer built with Streamlit that scores, visualizes, and provides AI-powered suggestions to improve any public GitHub profile.

## Features

- **Profile Overview** -- Avatar, bio, followers, following, public repo count
- **Language Analytics** -- Interactive pie chart of top programming languages across all repos
- **Contribution Activity** -- Repos ranked by stars, forks, and recent activity
- **Profile Score (0-100)** -- Composite score based on repo count, stars, language diversity, README quality, bio completeness, and recent activity
- **README Quality Check** -- Checks if your top repos have READMEs and evaluates their length
- **AI-Powered Suggestions** -- Optional OpenAI integration for personalized profile improvement tips
- **Comparison Mode** -- Compare two GitHub profiles side-by-side
- **Export Report** -- Download a text summary of the profile analysis

## Setup

```bash
cd gitfolio-analyzer
pip install -r requirements.txt
```

Optionally, copy `.env.example` to `.env` and add your tokens:

```bash
cp .env.example .env
```

- `GITHUB_TOKEN` -- Increases GitHub API rate limit from 60 to 5000 requests/hour
- `OPENAI_API_KEY` -- Enables AI-powered profile suggestions

## Run

```bash
streamlit run app.py
```

## Tech Stack

- **Streamlit** -- UI framework
- **Plotly** -- Interactive charts
- **Pandas** -- Data manipulation
- **Requests** -- GitHub REST API
- **OpenAI** -- AI suggestions (optional)

## Screenshots

Run the app and enter any GitHub username to see the analysis dashboard.

---

Built by **Jaswanthi Boyapati** | AI Engineer
