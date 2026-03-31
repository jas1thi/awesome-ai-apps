# MeetingMind

**AI-Powered Meeting Notes Analyzer** -- Turn raw meeting transcripts into structured, actionable insights in seconds.

Built by **Jaswanthi Boyapati** | AI Engineer

---

## Features

- **Smart Transcript Analysis** -- Paste a transcript or upload a `.txt` file and let GPT-4o-mini extract structured information.
- **Meeting Summary** -- Concise 3-5 sentence overview of the entire meeting.
- **Key Decisions** -- Numbered list of every decision made during the meeting.
- **Action Items** -- Interactive checklist with owner avatars, deadlines, and priority tags (High / Medium / Low).
- **Discussion Topics** -- Automatically categorized into logical groups (Engineering, Design, Marketing, etc.).
- **Open Questions / Parking Lot** -- Captures unresolved items for follow-up.
- **Follow-up Recommendations** -- Detects whether a follow-up meeting is needed and suggests an agenda.
- **Export Options** -- Download results as Markdown, JSON, or a formatted follow-up email draft.
- **Meeting History** -- Sidebar keeps track of all meetings processed in the current session.
- **Sample Transcript** -- One-click demo with a realistic product launch planning meeting.
- **Clean UI** -- Professional white/blue theme with card layouts, tabs, and custom CSS.

## Tech Stack

| Layer       | Technology      |
|-------------|-----------------|
| Frontend    | Streamlit       |
| AI/LLM     | OpenAI GPT-4o-mini |
| Language    | Python 3.10+    |

## Getting Started

### 1. Clone the repository

```bash
cd meeting-mind
```

### 2. Create a virtual environment (recommended)

```bash
python -m venv venv
source venv/bin/activate   # macOS / Linux
venv\Scripts\activate      # Windows
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Set up your API key

```bash
cp .env.example .env
# Edit .env and add your OpenAI API key
```

Or enter your key directly in the app sidebar.

### 5. Run the app

```bash
streamlit run app.py
```

The app will open at `http://localhost:8501`.

## Quick Demo

1. Launch the app.
2. Check **"Load sample transcript for demo"** to populate a realistic meeting transcript.
3. Click **Analyze Meeting**.
4. Explore the tabs: Summary, Decisions, Action Items, Topics, Follow-ups, and Export.

## Project Structure

```
meeting-mind/
  app.py                 # Main Streamlit application
  sample_transcript.py   # Sample meeting transcript for demo
  requirements.txt       # Python dependencies
  .env.example           # Environment variable template
  README.md              # This file
```

## Author

**Jaswanthi Boyapati** -- AI Engineer | MS in Data Science | AWS Certified

---

*Built with Streamlit and OpenAI.*
