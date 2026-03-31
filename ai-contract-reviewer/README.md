# AI Contract Reviewer

AI-powered legal document analysis. Upload contracts, get instant risk scoring, clause-by-clause review, missing clause detection, and negotiation strategies.

## Features
- Risk scoring (1-100) with risk level classification
- Clause-by-clause analysis with risk flags
- Plain-English explanations of legal jargon
- Suggested revisions for risky clauses
- Missing clause detection with suggested text
- Red flag identification (deal-breakers)
- Negotiation priority list with approach and fallback strategies
- Professional redline summary generation
- Role-based analysis (contractor/company/neutral)
- PDF and text input support

## Tech Stack
Python, Streamlit, Claude API (long context), PyMuPDF

## Run
```bash
export ANTHROPIC_API_KEY=your_key
pip install -r requirements.txt
streamlit run app.py
```

## Built By
Jaswanthi Boyapati | AI Engineer | MS Data Science | AWS Certified
