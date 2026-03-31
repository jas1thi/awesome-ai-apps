# AI Mock Interviewer

An AI-powered mock interview simulator built with Streamlit and OpenAI. Practice technical, coding, system design, and behavioral interviews for top tech companies.

## Features

- **Role-specific interviews**: ML Engineer, Data Scientist, AI Engineer, Software Engineer, Forward Deployed Engineer
- **Company-tailored questions**: Google, Amazon, Meta, Apple, Anthropic, Palantir, Capital One, Generic FAANG
- **Four interview types**: Technical (ML/DL), Coding (Python/SQL), System Design (ML Systems), Behavioral (STAR Method)
- **Adjustable difficulty**: Easy, Medium, Hard, FAANG-Level
- **Real-time AI feedback**: Score (1-10), strengths, areas to improve, and model answers after each response
- **Chat-based interface**: Natural conversational flow with one question at a time
- **End-of-interview report card**: Overall assessment with score breakdown and recommendations
- **Offline fallback**: 20+ built-in questions when no API key is configured
- **Session tracking**: Questions asked, average score, and time spent

## Setup

1. Clone the repository and navigate to the project directory:
   ```bash
   cd ai-mock-interviewer
   ```

2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

3. Set up your OpenAI API key:
   ```bash
   cp .env.example .env
   # Edit .env and add your OpenAI API key
   ```

4. Run the app:
   ```bash
   streamlit run app.py
   ```

## Usage

1. Configure your interview settings in the sidebar (role, company, difficulty, interview type)
2. Set the number of questions (3-10)
3. Click **Start Interview**
4. Answer each question in the chat input
5. Review AI feedback after each answer
6. Click **End Interview** to see your full report card

## Tech Stack

- **Frontend**: Streamlit
- **AI Backend**: OpenAI GPT API
- **Language**: Python

## Built By

**Jaswanthi Boyapati** -- AI Engineer | MS Data Science | AWS Certified

- [LinkedIn](https://linkedin.com/in/jaswanthiboyapati)
- [GitHub](https://github.com/jaswanthiboyapati)
