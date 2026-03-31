# AI Flashcard Generator

An AI-powered study tool that generates interactive flashcards from any text or topic using OpenAI. Paste an article, textbook chapter, or notes -- or simply enter a topic -- and get a tailored set of flashcards ready for studying.

**Built by Jaswanthi Boyapati** | AI Engineer

---

## Features

- **Multiple input modes** -- paste text (articles, chapters, notes), type a topic, or pick from pre-loaded example topics (Python Data Structures, AWS Services Overview, Machine Learning Basics).
- **Customizable generation** -- choose number of cards (5-30), difficulty level (Beginner / Intermediate / Advanced), and card style (Q&A, Fill-in-the-blank, True/False, Mixed).
- **Interactive flashcard viewer** -- click to reveal answers with a card-flip aesthetic. Navigate with Previous / Next buttons and a progress indicator.
- **Study mode** -- shuffles the deck and lets you mark each card as correct or wrong. Tracks your score with a live progress bar.
- **Export options** -- download your deck as CSV (Anki-compatible tab-separated), JSON, or formatted plain text.
- **Sidebar stats** -- total cards generated, cards reviewed, cards correct, and a running topic history.
- **Clean UI** -- warm study-themed palette, custom CSS, friendly fonts.

## Tech Stack

- Python 3.10+
- Streamlit
- OpenAI API (gpt-4o-mini)
- python-dotenv

## Setup

1. **Clone the repository**

   ```bash
   git clone <repo-url>
   cd ai-flashcards
   ```

2. **Create a virtual environment and install dependencies**

   ```bash
   python -m venv .venv
   source .venv/bin/activate   # Windows: .venv\Scripts\activate
   pip install -r requirements.txt
   ```

3. **Configure your OpenAI API key**

   Copy the example env file and add your key:

   ```bash
   cp .env.example .env
   ```

   Edit `.env` and replace `your-openai-api-key-here` with your actual key. Alternatively, you can enter the key directly in the app sidebar.

4. **Run the app**

   ```bash
   streamlit run app.py
   ```

   The app will open in your browser at `http://localhost:8501`.

## Project Structure

```
ai-flashcards/
  app.py              # Main Streamlit application
  requirements.txt    # Python dependencies
  .env.example        # Environment variable template
  README.md           # This file
```

## License

MIT
