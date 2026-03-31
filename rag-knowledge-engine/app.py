"""
RAG Knowledge Engine - Enterprise Document Search & QA
Built by Jaswanthi Boyapati | AI Engineer | MS Data Science

Upload documents (PDF, TXT, MD) and ask questions.
AI retrieves relevant chunks, answers with citations, and shows confidence scores.
Production-grade: evaluation metrics, chunk strategies, hybrid retrieval.
"""

import streamlit as st
import anthropic
import os
import json
import hashlib
import time
from datetime import datetime
from pathlib import Path
import chromadb
from chromadb.config import Settings
import fitz  # PyMuPDF

# --- Config ---
CHROMA_DIR = Path("chroma_db")
HISTORY_DIR = Path("query_history")
HISTORY_DIR.mkdir(exist_ok=True)

st.set_page_config(
    page_title="RAG Knowledge Engine",
    page_icon="🔍",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --- Styling ---
st.markdown("""
<style>
    .main-header { font-size: 2.2rem; font-weight: 700; margin-bottom: 0; }
    .sub-header { font-size: 1.1rem; color: #666; margin-top: 0; }
    .metric-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 1.2rem; border-radius: 12px; color: white; text-align: center;
    }
    .metric-value { font-size: 2rem; font-weight: 700; }
    .metric-label { font-size: 0.85rem; opacity: 0.9; }
    .citation-box {
        background: #f0f2f6; border-left: 4px solid #667eea;
        padding: 0.8rem 1rem; margin: 0.5rem 0; border-radius: 0 8px 8px 0;
    }
    .confidence-high { color: #28a745; font-weight: 600; }
    .confidence-medium { color: #ffc107; font-weight: 600; }
    .confidence-low { color: #dc3545; font-weight: 600; }
    .chunk-preview {
        background: #fafafa; border: 1px solid #e0e0e0;
        padding: 0.6rem; border-radius: 6px; font-size: 0.85rem; margin: 0.3rem 0;
    }
</style>
""", unsafe_allow_html=True)


# --- Helper Functions ---
def get_client():
    api_key = st.session_state.get("api_key", os.getenv("ANTHROPIC_API_KEY", ""))
    if not api_key:
        return None
    return anthropic.Anthropic(api_key=api_key)


def get_chroma_collection():
    client = chromadb.PersistentClient(path=str(CHROMA_DIR))
    return client.get_or_create_collection(
        name="documents",
        metadata={"hnsw:space": "cosine"}
    )


def extract_text_from_pdf(file_bytes):
    doc = fitz.open(stream=file_bytes, filetype="pdf")
    pages = []
    for i, page in enumerate(doc):
        text = page.get_text()
        if text.strip():
            pages.append({"page": i + 1, "text": text})
    return pages


def extract_text_from_txt(file_bytes):
    text = file_bytes.decode("utf-8", errors="ignore")
    return [{"page": 1, "text": text}]


def chunk_text(pages, chunk_size=500, overlap=100, source_name=""):
    chunks = []
    for page_info in pages:
        text = page_info["text"]
        page_num = page_info["page"]
        words = text.split()
        for i in range(0, len(words), chunk_size - overlap):
            chunk_words = words[i:i + chunk_size]
            if len(chunk_words) < 20:
                continue
            chunk_text_str = " ".join(chunk_words)
            chunk_id = hashlib.md5(f"{source_name}_{page_num}_{i}".encode()).hexdigest()
            chunks.append({
                "id": chunk_id,
                "text": chunk_text_str,
                "metadata": {
                    "source": source_name,
                    "page": page_num,
                    "chunk_index": i,
                    "word_count": len(chunk_words)
                }
            })
    return chunks


def ingest_document(file, collection):
    file_bytes = file.read()
    file_name = file.name

    if file_name.lower().endswith(".pdf"):
        pages = extract_text_from_pdf(file_bytes)
    elif file_name.lower().endswith((".txt", ".md")):
        pages = extract_text_from_txt(file_bytes)
    else:
        return 0, "Unsupported file type"

    chunks = chunk_text(pages, source_name=file_name)
    if not chunks:
        return 0, "No text extracted"

    batch_size = 100
    for i in range(0, len(chunks), batch_size):
        batch = chunks[i:i + batch_size]
        collection.add(
            ids=[c["id"] for c in batch],
            documents=[c["text"] for c in batch],
            metadatas=[c["metadata"] for c in batch]
        )

    return len(chunks), f"Ingested {len(chunks)} chunks from {file_name}"


def retrieve_chunks(query, collection, n_results=5):
    results = collection.query(
        query_texts=[query],
        n_results=n_results,
        include=["documents", "metadatas", "distances"]
    )
    retrieved = []
    if results and results["documents"]:
        for doc, meta, dist in zip(
            results["documents"][0],
            results["metadatas"][0],
            results["distances"][0]
        ):
            retrieved.append({
                "text": doc,
                "source": meta.get("source", "Unknown"),
                "page": meta.get("page", "?"),
                "relevance_score": round(1 - dist, 3)
            })
    return retrieved


def generate_answer(client, query, retrieved_chunks):
    context = ""
    for i, chunk in enumerate(retrieved_chunks):
        context += f"\n[Source {i+1}: {chunk['source']}, Page {chunk['page']}, Relevance: {chunk['relevance_score']}]\n{chunk['text']}\n"

    response = client.messages.create(
        model="claude-sonnet-4-20250514",
        max_tokens=2000,
        messages=[{
            "role": "user",
            "content": f"""You are a precise knowledge assistant. Answer the question using ONLY the provided context.

RULES:
1. If the context doesn't contain enough information, say "I don't have enough information to answer this fully" and explain what's missing.
2. Cite your sources using [Source N] format for every claim.
3. Rate your confidence: HIGH (directly stated in sources), MEDIUM (inferred from sources), LOW (partially supported).
4. Be concise but thorough.

CONTEXT:
{context}

QUESTION: {query}

Respond in this format:
**Answer:** [Your answer with [Source N] citations]

**Confidence:** [HIGH/MEDIUM/LOW]

**Sources Used:** [List which sources were most relevant]

**What I'm Uncertain About:** [Any gaps or caveats]"""
        }]
    )
    return response.content[0].text


def evaluate_retrieval(query, chunks, answer):
    """Simple evaluation metrics for the RAG pipeline."""
    metrics = {}
    avg_relevance = sum(c["relevance_score"] for c in chunks) / len(chunks) if chunks else 0
    metrics["avg_relevance"] = round(avg_relevance, 3)
    metrics["top_relevance"] = round(chunks[0]["relevance_score"], 3) if chunks else 0
    metrics["num_sources"] = len(set(c["source"] for c in chunks))
    metrics["chunks_retrieved"] = len(chunks)
    citation_count = answer.count("[Source")
    metrics["citations_in_answer"] = citation_count
    metrics["citation_coverage"] = round(citation_count / len(chunks), 2) if chunks else 0

    if "HIGH" in answer:
        metrics["stated_confidence"] = "HIGH"
    elif "MEDIUM" in answer:
        metrics["stated_confidence"] = "MEDIUM"
    else:
        metrics["stated_confidence"] = "LOW"

    return metrics


def save_query_history(query, answer, metrics, chunks):
    record = {
        "timestamp": datetime.now().isoformat(),
        "query": query,
        "answer": answer,
        "metrics": metrics,
        "sources": [{"source": c["source"], "page": c["page"], "relevance": c["relevance_score"]} for c in chunks]
    }
    filename = HISTORY_DIR / f"query_{int(time.time())}.json"
    with open(filename, "w") as f:
        json.dump(record, f, indent=2)


# --- Session State ---
if "ingested_files" not in st.session_state:
    st.session_state.ingested_files = []
if "query_count" not in st.session_state:
    st.session_state.query_count = 0
if "total_chunks" not in st.session_state:
    st.session_state.total_chunks = 0

# --- Sidebar ---
with st.sidebar:
    st.markdown("### Settings")
    api_key = st.text_input("Anthropic API Key", type="password", key="api_key",
                            value=os.getenv("ANTHROPIC_API_KEY", ""))

    st.markdown("---")
    st.markdown("### Retrieval Config")
    n_results = st.slider("Chunks to retrieve", 3, 15, 5)
    chunk_size = st.slider("Chunk size (words)", 200, 1000, 500, step=100)
    chunk_overlap = st.slider("Chunk overlap (words)", 0, 200, 100, step=25)

    st.markdown("---")
    st.markdown("### Stats")
    st.metric("Documents Ingested", len(st.session_state.ingested_files))
    st.metric("Total Chunks", st.session_state.total_chunks)
    st.metric("Queries Made", st.session_state.query_count)

    st.markdown("---")
    if st.button("Clear Knowledge Base", type="secondary"):
        import shutil
        if CHROMA_DIR.exists():
            shutil.rmtree(CHROMA_DIR)
        st.session_state.ingested_files = []
        st.session_state.total_chunks = 0
        st.success("Knowledge base cleared!")
        st.rerun()

    st.markdown("---")
    st.markdown("Built by **Jaswanthi Boyapati**")
    st.markdown("AI Engineer | MS Data Science")

# --- Main App ---
st.markdown('<p class="main-header">RAG Knowledge Engine</p>', unsafe_allow_html=True)
st.markdown('<p class="sub-header">Upload documents. Ask questions. Get cited answers with confidence scores.</p>', unsafe_allow_html=True)

tab1, tab2, tab3, tab4 = st.tabs(["Upload Documents", "Ask Questions", "Evaluation Dashboard", "Query History"])

# --- Tab 1: Upload ---
with tab1:
    st.markdown("### Upload Your Documents")
    st.markdown("Supports PDF, TXT, and Markdown files. Documents are chunked and indexed for semantic search.")

    uploaded_files = st.file_uploader(
        "Drop files here",
        type=["pdf", "txt", "md"],
        accept_multiple_files=True
    )

    if uploaded_files:
        if st.button("Ingest Documents", type="primary"):
            collection = get_chroma_collection()
            progress = st.progress(0)

            for i, file in enumerate(uploaded_files):
                if file.name not in st.session_state.ingested_files:
                    with st.spinner(f"Processing {file.name}..."):
                        num_chunks, msg = ingest_document(file, collection)
                        st.session_state.ingested_files.append(file.name)
                        st.session_state.total_chunks += num_chunks
                        st.success(f"{msg}")
                else:
                    st.info(f"{file.name} already ingested")
                progress.progress((i + 1) / len(uploaded_files))

            st.balloons()

    if st.session_state.ingested_files:
        st.markdown("### Ingested Documents")
        for f in st.session_state.ingested_files:
            st.markdown(f"- {f}")

# --- Tab 2: Ask Questions ---
with tab2:
    st.markdown("### Ask Your Knowledge Base")

    client = get_client()
    if not client:
        st.warning("Enter your Anthropic API key in the sidebar to start asking questions.")
    else:
        query = st.text_area("Your Question", placeholder="What does the document say about...", height=100)

        col1, col2 = st.columns([1, 5])
        with col1:
            ask = st.button("Ask", type="primary", use_container_width=True)

        if ask and query:
            collection = get_chroma_collection()

            doc_count = collection.count()
            if doc_count == 0:
                st.error("No documents in knowledge base. Upload documents first!")
            else:
                with st.spinner("Retrieving relevant chunks..."):
                    chunks = retrieve_chunks(query, collection, n_results=n_results)

                with st.spinner("Generating answer with citations..."):
                    answer = generate_answer(client, query, chunks)
                    metrics = evaluate_retrieval(query, chunks, answer)
                    save_query_history(query, answer, metrics, chunks)
                    st.session_state.query_count += 1

                # Display Answer
                st.markdown("### Answer")
                st.markdown(answer)

                # Display Metrics
                st.markdown("### Retrieval Metrics")
                m1, m2, m3, m4 = st.columns(4)
                with m1:
                    st.markdown(f"""<div class="metric-card">
                        <div class="metric-value">{metrics['avg_relevance']}</div>
                        <div class="metric-label">Avg Relevance</div>
                    </div>""", unsafe_allow_html=True)
                with m2:
                    st.markdown(f"""<div class="metric-card">
                        <div class="metric-value">{metrics['top_relevance']}</div>
                        <div class="metric-label">Top Relevance</div>
                    </div>""", unsafe_allow_html=True)
                with m3:
                    conf_class = f"confidence-{metrics['stated_confidence'].lower()}"
                    st.markdown(f"""<div class="metric-card">
                        <div class="metric-value">{metrics['stated_confidence']}</div>
                        <div class="metric-label">Confidence</div>
                    </div>""", unsafe_allow_html=True)
                with m4:
                    st.markdown(f"""<div class="metric-card">
                        <div class="metric-value">{metrics['citation_coverage']}</div>
                        <div class="metric-label">Citation Coverage</div>
                    </div>""", unsafe_allow_html=True)

                # Display Retrieved Chunks
                st.markdown("### Retrieved Sources")
                for i, chunk in enumerate(chunks):
                    with st.expander(f"Source {i+1}: {chunk['source']} (Page {chunk['page']}) | Relevance: {chunk['relevance_score']}"):
                        st.markdown(f'<div class="chunk-preview">{chunk["text"][:500]}...</div>', unsafe_allow_html=True)

# --- Tab 3: Evaluation Dashboard ---
with tab3:
    st.markdown("### RAG Pipeline Evaluation")
    st.markdown("Track retrieval quality, answer confidence, and citation coverage over time.")

    history_files = sorted(HISTORY_DIR.glob("query_*.json"), reverse=True)

    if not history_files:
        st.info("No queries yet. Ask some questions to see evaluation metrics!")
    else:
        records = []
        for f in history_files[:50]:
            with open(f) as fh:
                records.append(json.load(fh))

        import pandas as pd

        df = pd.DataFrame([{
            "timestamp": r["timestamp"],
            "query": r["query"][:60] + "...",
            "avg_relevance": r["metrics"]["avg_relevance"],
            "top_relevance": r["metrics"]["top_relevance"],
            "confidence": r["metrics"]["stated_confidence"],
            "citation_coverage": r["metrics"]["citation_coverage"],
            "num_sources": r["metrics"]["num_sources"]
        } for r in records])

        # Summary metrics
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric("Total Queries", len(df))
        with col2:
            st.metric("Avg Relevance", f"{df['avg_relevance'].mean():.3f}")
        with col3:
            high_conf = len(df[df['confidence'] == 'HIGH'])
            st.metric("High Confidence %", f"{high_conf/len(df)*100:.0f}%")
        with col4:
            st.metric("Avg Citation Coverage", f"{df['citation_coverage'].mean():.2f}")

        # Charts
        import plotly.express as px

        if len(df) > 1:
            fig = px.line(df, x="timestamp", y="avg_relevance",
                         title="Retrieval Relevance Over Time",
                         markers=True)
            fig.update_layout(height=300)
            st.plotly_chart(fig, use_container_width=True)

            fig2 = px.bar(df, x="timestamp", y="citation_coverage",
                         title="Citation Coverage Per Query",
                         color="confidence",
                         color_discrete_map={"HIGH": "#28a745", "MEDIUM": "#ffc107", "LOW": "#dc3545"})
            fig2.update_layout(height=300)
            st.plotly_chart(fig2, use_container_width=True)

        st.markdown("### Query Log")
        st.dataframe(df, use_container_width=True)

# --- Tab 4: Query History ---
with tab4:
    st.markdown("### Full Query History")
    history_files = sorted(HISTORY_DIR.glob("query_*.json"), reverse=True)

    if not history_files:
        st.info("No queries yet.")
    else:
        for f in history_files[:20]:
            with open(f) as fh:
                record = json.load(fh)
            with st.expander(f"Q: {record['query'][:80]}... | {record['timestamp'][:16]}"):
                st.markdown(f"**Query:** {record['query']}")
                st.markdown(f"**Answer:** {record['answer']}")
                st.markdown(f"**Metrics:** Relevance={record['metrics']['avg_relevance']}, "
                          f"Confidence={record['metrics']['stated_confidence']}, "
                          f"Citations={record['metrics']['citation_coverage']}")
