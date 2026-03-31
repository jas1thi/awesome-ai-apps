# RAG Knowledge Engine

Enterprise-grade Retrieval-Augmented Generation platform. Upload documents, ask questions, get cited answers with confidence scores and evaluation metrics.

## Features
- PDF/TXT/MD document ingestion with configurable chunking
- Semantic search via ChromaDB with cosine similarity
- Claude-powered answer generation with source citations
- Confidence scoring (HIGH/MEDIUM/LOW)
- Retrieval evaluation dashboard (relevance, citation coverage)
- Query history with full audit trail

## Tech Stack
Python, Streamlit, Claude API, ChromaDB, PyMuPDF, Plotly, AWS-ready

## Run
```bash
export ANTHROPIC_API_KEY=your_key
pip install -r requirements.txt
streamlit run app.py
```

## Built By
Jaswanthi Boyapati | AI Engineer | MS Data Science | AWS Certified
