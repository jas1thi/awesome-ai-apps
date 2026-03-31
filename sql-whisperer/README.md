# SQL Whisperer

An AI-powered tool that translates between plain English and SQL. Paste your database schema, ask a question in natural language, and get a production-ready SQL query with explanations and performance tips. You can also paste any SQL query and get a clear, plain English explanation.

Built by **Jaswanthi Boyapati** -- AI Engineer | MS Data Science | AWS Certified

## Features

- **English to SQL** -- Describe what you need in plain English and get a syntactically correct SQL query for your chosen dialect (PostgreSQL, MySQL, SQLite, BigQuery, Snowflake).
- **SQL to English** -- Paste any SQL query and receive a plain English explanation suitable for non-technical stakeholders.
- **Schema visualization** -- Automatically parses CREATE TABLE statements and displays tables and columns in a clean card layout.
- **Multiple SQL dialects** -- Supports PostgreSQL, MySQL, SQLite, BigQuery, and Snowflake.
- **Preloaded sample schemas** -- E-Commerce, Social Media, and Web Analytics schemas with example queries to try instantly.
- **Step-by-step explanations** -- Every generated query comes with a numbered breakdown of its logic.
- **Performance tips** -- Receive concrete indexing and optimization suggestions for each query.
- **Query history** -- Sidebar tracks your recent translations across both modes using Streamlit session state.
- **Dark database-themed UI** -- Custom CSS with monospace fonts for SQL, blue accents, and a clean professional layout.

## Quick Start

### 1. Clone the repo

```bash
git clone https://github.com/your-username/sql-whisperer.git
cd sql-whisperer
```

### 2. Create a virtual environment (recommended)

```bash
python -m venv venv
source venv/bin/activate  # macOS/Linux
venv\Scripts\activate     # Windows
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure your API key

Copy the example env file and add your OpenAI API key:

```bash
cp .env.example .env
# Edit .env and replace your_key_here with your actual key
```

Alternatively, you can enter the key directly in the app sidebar.

### 5. Run the app

```bash
streamlit run app.py
```

The app will open at `http://localhost:8501`.

## Project Structure

```
sql-whisperer/
  app.py              # Main Streamlit application
  sample_schemas.py   # Preloaded database schemas and example queries
  requirements.txt    # Python dependencies
  .env.example        # Template for environment variables
  README.md           # This file
```

## Tech Stack

- **Streamlit** -- UI framework
- **OpenAI API** (gpt-4o-mini) -- LLM backend for translation
- **Python 3.10+**

## License

MIT
