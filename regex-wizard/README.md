# Regex Wizard

AI-Powered Regular Expression Generator & Explainer -- a Streamlit web app that translates between plain English and regex patterns, with a live testing playground and a curated library of common patterns.

**Built by Jaswanthi Boyapati** | AI Engineer

---

## Features

### English to Regex (AI-Powered)
- Describe what you want to match in plain English
- Get a generated regex pattern with a detailed breakdown of each component
- View common variations and code snippets in Python, JavaScript, and Java

### Regex to English (AI-Powered)
- Paste any regex pattern and get a clear, plain-English explanation
- Component-by-component breakdown
- Example matches and non-matches

### Live Test Area (No API Key Required)
- Enter any regex pattern and paste sample text
- See matches highlighted in real-time
- Support for regex flags: IGNORECASE, MULTILINE, DOTALL
- Match statistics: total matches, unique matches, capture groups
- Detailed match list with positions and group captures
- Auto-generated code snippets

### Common Patterns Library (No API Key Required)
- 17 pre-built patterns covering everyday use cases:
  - Email Address, US Phone Number, URL, IPv4 Address
  - Date (MM/DD/YYYY), Date (ISO 8601), Credit Card Number
  - SSN, Hex Color Code, Strong Password, Username
  - IPv6 Address, HTML Tag, US ZIP Code, MAC Address
  - Floating Point Number, URL Slug
- Each pattern includes: description, component breakdown, example matches/non-matches, code snippets, and an interactive test area

### Regex Cheat Sheet (Sidebar)
- Character Classes, Quantifiers, Anchors, Groups & Lookaround, Flags
- Quick reference always visible in the sidebar

### Wizard-Themed UI
- Purple and gold color scheme with custom CSS
- Gradient backgrounds, glowing highlights, polished card layouts

---

## Setup

### 1. Clone or download the project

```bash
cd regex-wizard
```

### 2. Create a virtual environment (recommended)

```bash
python -m venv venv
source venv/bin/activate  # macOS/Linux
# or: venv\Scripts\activate  # Windows
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure OpenAI API key (optional)

Copy the example env file and add your key:

```bash
cp .env.example .env
```

Edit `.env` and replace `sk-your-api-key-here` with your actual OpenAI API key from https://platform.openai.com/api-keys.

> **Note:** The Live Test Area and Common Patterns Library work without any API key. Only the English-to-Regex and Regex-to-English translation features require an OpenAI API key.

### 5. Run the app

```bash
streamlit run app.py
```

The app will open in your browser at `http://localhost:8501`.

---

## Project Structure

```
regex-wizard/
  app.py               # Main Streamlit application
  common_patterns.py   # 17 common regex patterns with metadata
  requirements.txt     # Python dependencies
  .env.example         # Template for environment variables
  README.md            # This file
```

---

## Tech Stack

- **Streamlit** -- interactive web UI
- **OpenAI API** -- natural language to regex translation
- **Python re module** -- real-time pattern matching and testing
- **python-dotenv** -- environment variable management

---

## Author

**Jaswanthi Boyapati** -- AI Engineer | MS Data Science | AWS Certified

---
