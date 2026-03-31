"""
RAG Chat Docs - Retrieval Augmented Generation Chat Application
Upload documents, build a vector knowledge base, and chat with your files.
Inspired by awesome-llm-apps RAG tutorials.
"""

import csv
import hashlib
import io
import os
import sys
import re
import tempfile
import time
from pathlib import Path
from typing import Generator

import chromadb
import streamlit as st
from openai import OpenAI

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from shared_theme import inject_theme, app_header

# ---------------------------------------------------------------------------
# Optional heavy imports (graceful degradation)
# ---------------------------------------------------------------------------
try:
    from PyPDF2 import PdfReader
except ImportError:
    PdfReader = None

try:
    from docx import Document as DocxDocument
except ImportError:
    DocxDocument = None

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------
CHROMA_DIR = os.path.join(tempfile.gettempdir(), "rag_chat_docs_chroma")
SUPPORTED_EXTENSIONS = {".pdf", ".docx", ".txt", ".md", ".csv"}
DEFAULT_COLLECTION = "default"
EMBEDDING_MODELS = [
    "openai/text-embedding-3-small",
]
CHAT_MODELS = [
    "anthropic/claude-sonnet-4.6",
    "anthropic/claude-opus-4.6",
    "openai/gpt-5.4",
    "openai/gpt-5.4-mini",
    "google/gemini-3-flash-preview",
]

# ---------------------------------------------------------------------------
# Page config
# ---------------------------------------------------------------------------
st.set_page_config(
    page_title="RAG Chat Docs",
    page_icon="\U0001f4da",
    layout="wide",
    initial_sidebar_state="expanded",
)

inject_theme()

# ---------------------------------------------------------------------------
# Session state defaults
# ---------------------------------------------------------------------------
_defaults = {
    "openai_api_key": "",
    "messages": [],
    "collection_name": DEFAULT_COLLECTION,
    "chunk_size": 1000,
    "chunk_overlap": 200,
    "top_k": 5,
    "temperature": 0.3,
    "embedding_model": EMBEDDING_MODELS[0],
    "chat_model": CHAT_MODELS[0],
    "search_type": "Similarity",
    "citation_mode": True,
    "history_window": 10,
    "active_tab": "Chat",
    "uploaded_file_registry": {},  # collection -> {filename: {chunks, hash}}
}
for key, val in _defaults.items():
    if key not in st.session_state:
        st.session_state[key] = val


# ===================================================================
# HELPER UTILITIES
# ===================================================================


def _file_hash(content: bytes) -> str:
    return hashlib.sha256(content).hexdigest()[:16]


# ---------------------------------------------------------------------------
# Text extraction
# ---------------------------------------------------------------------------


def extract_text_pdf(file_bytes: bytes) -> list[dict]:
    """Return list of {'text': ..., 'page': ...} dicts."""
    if PdfReader is None:
        st.error("PyPDF2 is not installed. Cannot process PDF files.")
        return []
    reader = PdfReader(io.BytesIO(file_bytes))
    pages = []
    for i, page in enumerate(reader.pages):
        text = page.extract_text() or ""
        if text.strip():
            pages.append({"text": text, "page": i + 1})
    return pages


def extract_text_docx(file_bytes: bytes) -> list[dict]:
    if DocxDocument is None:
        st.error("python-docx is not installed. Cannot process DOCX files.")
        return []
    doc = DocxDocument(io.BytesIO(file_bytes))
    full_text = "\n".join(p.text for p in doc.paragraphs if p.text.strip())
    if full_text.strip():
        return [{"text": full_text, "page": 1}]
    return []


def extract_text_csv(file_bytes: bytes) -> list[dict]:
    text = file_bytes.decode("utf-8", errors="replace")
    reader = csv.reader(io.StringIO(text))
    rows = list(reader)
    if not rows:
        return []
    chunks = []
    header = rows[0]
    for i, row in enumerate(rows[1:], start=2):
        line = " | ".join(f"{h}: {v}" for h, v in zip(header, row) if v.strip())
        if line:
            chunks.append({"text": line, "page": i})
    # Also store full CSV as one block for context
    if chunks:
        return chunks
    return [{"text": text, "page": 1}]


def extract_text_plain(file_bytes: bytes) -> list[dict]:
    text = file_bytes.decode("utf-8", errors="replace")
    if text.strip():
        return [{"text": text, "page": 1}]
    return []


EXTRACTORS = {
    ".pdf": extract_text_pdf,
    ".docx": extract_text_docx,
    ".csv": extract_text_csv,
    ".txt": extract_text_plain,
    ".md": extract_text_plain,
}


# ---------------------------------------------------------------------------
# Chunking
# ---------------------------------------------------------------------------


def recursive_chunk(text: str, chunk_size: int, overlap: int) -> list[str]:
    """Split text recursively by paragraphs, sentences, then characters."""
    if len(text) <= chunk_size:
        return [text]

    separators = ["\n\n", "\n", ". ", " ", ""]
    chunks: list[str] = []

    def _split(t: str, seps: list[str]) -> list[str]:
        if not seps:
            # Character-level fallback
            parts = []
            for i in range(0, len(t), chunk_size - overlap):
                parts.append(t[i : i + chunk_size])
            return parts

        sep = seps[0]
        if sep:
            pieces = t.split(sep)
        else:
            return _split(t, seps[1:])

        merged: list[str] = []
        current = ""
        for piece in pieces:
            candidate = (current + sep + piece) if current else piece
            if len(candidate) <= chunk_size:
                current = candidate
            else:
                if current:
                    merged.append(current)
                if len(piece) > chunk_size:
                    merged.extend(_split(piece, seps[1:]))
                else:
                    current = piece
        if current:
            merged.append(current)
        return merged

    raw = _split(text, separators)

    # Apply overlap
    for i, chunk in enumerate(raw):
        if i > 0 and overlap > 0:
            prev_tail = raw[i - 1][-overlap:]
            chunk = prev_tail + chunk
        chunks.append(chunk.strip())

    return [c for c in chunks if c]


# ---------------------------------------------------------------------------
# ChromaDB helpers
# ---------------------------------------------------------------------------


def get_chroma_client() -> chromadb.PersistentClient:
    os.makedirs(CHROMA_DIR, exist_ok=True)
    return chromadb.PersistentClient(path=CHROMA_DIR)


def get_or_create_collection(name: str) -> chromadb.Collection:
    client = get_chroma_client()
    return client.get_or_create_collection(
        name=name,
        metadata={"hnsw:space": "cosine"},
    )


def list_collections() -> list[str]:
    client = get_chroma_client()
    return [c.name for c in client.list_collections()]


def delete_collection(name: str) -> None:
    client = get_chroma_client()
    try:
        client.delete_collection(name)
    except Exception:
        pass


def collection_stats(name: str) -> dict:
    try:
        col = get_or_create_collection(name)
        count = col.count()
        meta = col.get(limit=1, include=["metadatas"])
        docs = set()
        if meta and meta.get("metadatas"):
            all_meta = col.get(include=["metadatas"])
            for m in all_meta["metadatas"]:
                docs.add(m.get("source", "unknown"))
        return {"chunks": count, "documents": len(docs), "doc_names": sorted(docs)}
    except Exception:
        return {"chunks": 0, "documents": 0, "doc_names": []}


# ---------------------------------------------------------------------------
# Embedding
# ---------------------------------------------------------------------------


def get_openai_client() -> OpenAI:
    return OpenAI(api_key=st.session_state.openai_api_key, base_url="https://openrouter.ai/api/v1")


def embed_texts(texts: list[str], model: str | None = None) -> list[list[float]]:
    model = model or st.session_state.embedding_model
    client = get_openai_client()
    # OpenAI embedding API has a batch limit; chunk into groups of 100
    all_embeddings: list[list[float]] = []
    for i in range(0, len(texts), 100):
        batch = texts[i : i + 100]
        resp = client.embeddings.create(input=batch, model=model)
        all_embeddings.extend([d.embedding for d in resp.data])
    return all_embeddings


# ---------------------------------------------------------------------------
# Ingestion
# ---------------------------------------------------------------------------


def ingest_file(
    file_name: str,
    file_bytes: bytes,
    collection_name: str,
    chunk_size: int,
    chunk_overlap: int,
) -> int:
    """Process a single file and add chunks to the collection. Returns chunk count."""
    ext = Path(file_name).suffix.lower()
    extractor = EXTRACTORS.get(ext)
    if extractor is None:
        st.warning(f"Unsupported file type: {ext}")
        return 0

    pages = extractor(file_bytes)
    if not pages:
        st.warning(f"No text extracted from {file_name}")
        return 0

    # Chunk each page/section
    all_chunks: list[dict] = []
    for page_info in pages:
        chunks = recursive_chunk(page_info["text"], chunk_size, chunk_overlap)
        for ci, chunk_text in enumerate(chunks):
            all_chunks.append(
                {
                    "text": chunk_text,
                    "source": file_name,
                    "page": page_info["page"],
                    "chunk_index": ci,
                }
            )

    if not all_chunks:
        return 0

    # Embed
    texts = [c["text"] for c in all_chunks]
    embeddings = embed_texts(texts)

    # Upsert into ChromaDB
    fhash = _file_hash(file_bytes)
    collection = get_or_create_collection(collection_name)
    ids = [f"{fhash}_{i}" for i in range(len(all_chunks))]
    metadatas = [
        {
            "source": c["source"],
            "page": c["page"],
            "chunk_index": c["chunk_index"],
            "file_hash": fhash,
        }
        for c in all_chunks
    ]
    collection.upsert(
        ids=ids,
        embeddings=embeddings,
        documents=texts,
        metadatas=metadatas,
    )

    # Update registry
    registry = st.session_state.uploaded_file_registry
    if collection_name not in registry:
        registry[collection_name] = {}
    registry[collection_name][file_name] = {
        "chunks": len(all_chunks),
        "hash": fhash,
    }

    return len(all_chunks)


def remove_document(collection_name: str, file_name: str) -> None:
    """Remove all chunks belonging to a document from the collection."""
    registry = st.session_state.uploaded_file_registry
    info = registry.get(collection_name, {}).get(file_name)
    if not info:
        return
    fhash = info["hash"]
    collection = get_or_create_collection(collection_name)
    # Delete by metadata filter
    try:
        collection.delete(where={"file_hash": fhash})
    except Exception:
        # Fallback: delete by reconstructed IDs
        ids = [f"{fhash}_{i}" for i in range(info["chunks"])]
        collection.delete(ids=ids)
    del registry[collection_name][file_name]


# ---------------------------------------------------------------------------
# Retrieval
# ---------------------------------------------------------------------------


def retrieve_chunks(
    query: str,
    collection_name: str,
    top_k: int,
    search_type: str = "Similarity",
) -> list[dict]:
    """Retrieve relevant chunks from the vector store."""
    collection = get_or_create_collection(collection_name)
    if collection.count() == 0:
        return []

    query_embedding = embed_texts([query])[0]

    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=min(top_k, collection.count()),
        include=["documents", "metadatas", "distances"],
    )

    chunks = []
    seen_texts = set()
    for doc, meta, dist in zip(
        results["documents"][0],
        results["metadatas"][0],
        results["distances"][0],
    ):
        # MMR-style diversity: skip near-duplicate chunks
        if search_type == "MMR":
            doc_fingerprint = doc[:200]
            if doc_fingerprint in seen_texts:
                continue
            seen_texts.add(doc_fingerprint)

        chunks.append(
            {
                "text": doc,
                "source": meta.get("source", "unknown"),
                "page": meta.get("page", 0),
                "chunk_index": meta.get("chunk_index", 0),
                "distance": dist,
                "relevance": max(0.0, 1.0 - dist),
            }
        )

    # Hybrid search: boost chunks that contain query keywords
    if search_type == "Hybrid":
        keywords = set(re.findall(r"\w{3,}", query.lower()))
        for chunk in chunks:
            chunk_lower = chunk["text"].lower()
            keyword_hits = sum(1 for kw in keywords if kw in chunk_lower)
            chunk["relevance"] += keyword_hits * 0.05

        chunks.sort(key=lambda c: c["relevance"], reverse=True)

    return chunks[:top_k]


# ---------------------------------------------------------------------------
# Generation
# ---------------------------------------------------------------------------

SYSTEM_PROMPT = """You are a knowledgeable assistant that answers questions based on the provided document context. Follow these rules:

1. Answer ONLY based on the provided context. If the context doesn't contain the answer, say so clearly.
2. Be precise and thorough in your answers.
3. When citation mode is on, reference sources using [1], [2], etc. and list the sources at the end.
4. Maintain a helpful, professional tone.
5. If the user asks something unrelated to the documents, politely redirect them."""

CONTEXT_TEMPLATE = """--- Retrieved Context ---
{context}
--- End Context ---

{citation_instruction}

User Question: {question}"""


def build_context_block(chunks: list[dict], citation_mode: bool) -> tuple[str, str]:
    """Build the context string and citation instruction."""
    if not chunks:
        return "No relevant documents found.", ""

    context_parts = []
    for i, chunk in enumerate(chunks, 1):
        header = f"[Source {i}] {chunk['source']} (Page {chunk['page']}, Chunk {chunk['chunk_index']}) [Relevance: {chunk['relevance']:.0%}]"
        context_parts.append(f"{header}\n{chunk['text']}")

    context = "\n\n".join(context_parts)

    citation_instruction = ""
    if citation_mode:
        citation_instruction = (
            "IMPORTANT: Cite your sources using [1], [2], etc. corresponding to the source numbers above. "
            "At the end of your answer, list the sources you cited."
        )

    return context, citation_instruction


def stream_chat_response(
    question: str,
    chunks: list[dict],
    conversation_history: list[dict],
    citation_mode: bool,
    temperature: float,
    model: str,
) -> Generator[str, None, None]:
    """Stream the LLM response."""
    context, citation_instruction = build_context_block(chunks, citation_mode)

    user_content = CONTEXT_TEMPLATE.format(
        context=context,
        citation_instruction=citation_instruction,
        question=question,
    )

    # Build messages with conversation history
    messages = [{"role": "system", "content": SYSTEM_PROMPT}]

    # Add recent conversation history
    history_window = st.session_state.history_window
    recent = conversation_history[-(history_window * 2) :]
    for msg in recent:
        if msg["role"] in ("user", "assistant"):
            messages.append({"role": msg["role"], "content": msg["content"]})

    messages.append({"role": "user", "content": user_content})

    client = get_openai_client()
    stream = client.chat.completions.create(
        model=model,
        messages=messages,
        temperature=temperature,
        stream=True,
        max_tokens=4096,
    )

    for chunk in stream:
        if chunk.choices[0].delta.content:
            yield chunk.choices[0].delta.content


# ===================================================================
# SIDEBAR
# ===================================================================

app_header("RAG Chat", "Upload documents and chat with them using retrieval-augmented generation")

with st.sidebar:
    st.markdown("## RAG Chat Docs")
    st.caption("Chat with your documents using AI")

    # --- API Key ---
    st.markdown("---")
    api_key = st.text_input(
        "OpenRouter API Key",
        type="password",
        value=st.session_state.openai_api_key,
        placeholder="sk-or-...",
        help="Your OpenRouter API key (openrouter.ai)",
    )
    if api_key:
        st.session_state.openai_api_key = api_key

    # --- Collection Management ---
    st.markdown("---")
    st.markdown("### Collections")

    existing = list_collections()
    col_options = existing if existing else [DEFAULT_COLLECTION]

    col1, col2 = st.columns([3, 1])
    with col1:
        new_col_name = st.text_input(
            "New collection",
            placeholder="e.g., Research Papers",
            label_visibility="collapsed",
        )
    with col2:
        if st.button("Create", use_container_width=True) and new_col_name:
            get_or_create_collection(new_col_name.strip())
            st.session_state.collection_name = new_col_name.strip()
            st.rerun()

    # Refresh after potential creation
    existing = list_collections()
    col_options = existing if existing else [DEFAULT_COLLECTION]

    current_idx = 0
    if st.session_state.collection_name in col_options:
        current_idx = col_options.index(st.session_state.collection_name)

    selected_collection = st.selectbox(
        "Active collection",
        col_options,
        index=current_idx,
    )
    st.session_state.collection_name = selected_collection

    # Collection stats
    stats = collection_stats(selected_collection)
    sc1, sc2 = st.columns(2)
    sc1.markdown(
        f'<div class="stat-card"><h3>{stats["documents"]}</h3><p>Documents</p></div>',
        unsafe_allow_html=True,
    )
    sc2.markdown(
        f'<div class="stat-card"><h3>{stats["chunks"]}</h3><p>Chunks</p></div>',
        unsafe_allow_html=True,
    )

    if stats["doc_names"]:
        with st.expander("Documents in collection"):
            for doc_name in stats["doc_names"]:
                dc1, dc2 = st.columns([4, 1])
                dc1.caption(doc_name)
                if dc2.button("\u2716", key=f"rm_{doc_name}", help="Remove document"):
                    remove_document(selected_collection, doc_name)
                    st.rerun()

    if existing and selected_collection != DEFAULT_COLLECTION:
        if st.button("Delete collection", type="secondary", use_container_width=True):
            delete_collection(selected_collection)
            reg = st.session_state.uploaded_file_registry
            if selected_collection in reg:
                del reg[selected_collection]
            st.session_state.collection_name = DEFAULT_COLLECTION
            st.rerun()

    # --- RAG Settings ---
    st.markdown("---")
    st.markdown("### RAG Settings")

    st.session_state.chat_model = st.selectbox("Chat model", CHAT_MODELS)
    st.session_state.embedding_model = st.selectbox("Embedding model", EMBEDDING_MODELS)

    st.session_state.chunk_size = st.slider("Chunk size", 500, 2000, st.session_state.chunk_size, step=100)
    st.session_state.chunk_overlap = st.slider("Chunk overlap", 50, 500, st.session_state.chunk_overlap, step=50)
    st.session_state.top_k = st.slider("Top-K retrieval", 1, 10, st.session_state.top_k)
    st.session_state.temperature = st.slider("Temperature", 0.0, 1.0, st.session_state.temperature, step=0.05)
    st.session_state.search_type = st.selectbox("Search type", ["Similarity", "Hybrid", "MMR"])
    st.session_state.citation_mode = st.toggle("Citation mode [1][2][3]", value=st.session_state.citation_mode)
    st.session_state.history_window = st.slider("Conversation history (exchanges)", 1, 20, st.session_state.history_window)

    # --- Clear Chat ---
    st.markdown("---")
    if st.button("Clear conversation", use_container_width=True):
        st.session_state.messages = []
        st.rerun()


# ===================================================================
# MAIN AREA
# ===================================================================

# Tab navigation
tab_chat, tab_upload, tab_browse = st.tabs(["Chat", "Upload Documents", "Document Viewer"])

# -------------------------------------------------------------------
# TAB: Upload Documents
# -------------------------------------------------------------------
with tab_upload:
    st.markdown("### Upload Documents")
    st.caption(f"Files will be added to collection: **{st.session_state.collection_name}**")

    if not st.session_state.openai_api_key:
        st.warning("Please enter your OpenRouter API key in the sidebar to upload documents.")
    else:
        uploaded_files = st.file_uploader(
            "Choose files",
            type=["pdf", "docx", "txt", "md", "csv"],
            accept_multiple_files=True,
            help="Supported: PDF, DOCX, TXT, MD, CSV",
        )

        if uploaded_files:
            st.markdown(f"**{len(uploaded_files)} file(s) selected**")
            if st.button("Process and embed files", type="primary", use_container_width=True):
                progress = st.progress(0, text="Starting...")
                total_chunks = 0

                for i, uf in enumerate(uploaded_files):
                    progress.progress(
                        (i) / len(uploaded_files),
                        text=f"Processing {uf.name}...",
                    )
                    file_bytes = uf.read()

                    # Check for duplicate
                    fhash = _file_hash(file_bytes)
                    registry = st.session_state.uploaded_file_registry.get(
                        st.session_state.collection_name, {}
                    )
                    if uf.name in registry and registry[uf.name]["hash"] == fhash:
                        st.info(f"Skipped {uf.name} (already ingested, unchanged)")
                        continue

                    try:
                        n = ingest_file(
                            uf.name,
                            file_bytes,
                            st.session_state.collection_name,
                            st.session_state.chunk_size,
                            st.session_state.chunk_overlap,
                        )
                        total_chunks += n
                        st.success(f"{uf.name}: {n} chunks created")
                    except Exception as e:
                        st.error(f"Error processing {uf.name}: {e}")

                progress.progress(1.0, text="Done!")
                if total_chunks:
                    st.balloons()
                    st.success(f"Total: {total_chunks} chunks added to '{st.session_state.collection_name}'")

# -------------------------------------------------------------------
# TAB: Document Viewer
# -------------------------------------------------------------------
with tab_browse:
    st.markdown("### Document Viewer")
    st.caption("Browse uploaded documents and their chunks")

    if not st.session_state.openai_api_key:
        st.warning("Please enter your OpenRouter API key in the sidebar.")
    else:
        stats = collection_stats(st.session_state.collection_name)

        if not stats["doc_names"]:
            st.info("No documents in this collection yet. Upload some files first.")
        else:
            selected_doc = st.selectbox("Select document", stats["doc_names"])

            if selected_doc:
                collection = get_or_create_collection(st.session_state.collection_name)
                # Fetch chunks for this document
                try:
                    results = collection.get(
                        where={"source": selected_doc},
                        include=["documents", "metadatas"],
                    )
                except Exception:
                    results = {"documents": [], "metadatas": []}

                if results["documents"]:
                    st.markdown(f"**{len(results['documents'])} chunks** from *{selected_doc}*")

                    # Sort by chunk_index
                    paired = list(zip(results["documents"], results["metadatas"]))
                    paired.sort(key=lambda x: (x[1].get("page", 0), x[1].get("chunk_index", 0)))

                    for idx, (doc_text, meta) in enumerate(paired):
                        with st.expander(
                            f"Chunk {idx + 1} | Page {meta.get('page', '?')} | {len(doc_text)} chars"
                        ):
                            st.markdown(
                                f'<div class="chunk-preview">{doc_text[:2000]}</div>',
                                unsafe_allow_html=True,
                            )
                            if len(doc_text) > 2000:
                                st.caption(f"...truncated ({len(doc_text)} total characters)")
                else:
                    st.info("No chunks found for this document.")

# -------------------------------------------------------------------
# TAB: Chat
# -------------------------------------------------------------------
with tab_chat:
    if not st.session_state.openai_api_key:
        st.markdown("### Welcome to RAG Chat Docs")
        st.info(
            "Enter your OpenRouter API key in the sidebar to get started. "
            "Then upload documents and start chatting!"
        )
        st.markdown(
            """
**How it works:**
1. Enter your OpenRouter API key in the sidebar
2. Upload documents (PDF, DOCX, TXT, MD, CSV) in the Upload tab
3. Documents are chunked, embedded, and stored in a local vector database
4. Ask questions -- the system retrieves relevant chunks and uses them to generate answers
5. Sources are cited so you can verify the information

**Features:**
- Multiple document collections
- Configurable chunking, retrieval, and generation parameters
- Hybrid search (semantic + keyword)
- Citation mode with numbered source references
- Conversation history for follow-up questions
"""
        )
    else:
        # Display existing messages
        for msg in st.session_state.messages:
            with st.chat_message(msg["role"]):
                st.markdown(msg["content"])
                # Show sources if present
                if msg.get("sources"):
                    with st.expander(f"Sources ({len(msg['sources'])} chunks retrieved)"):
                        for i, src in enumerate(msg["sources"], 1):
                            relevance_pct = f"{src['relevance']:.0%}"
                            st.markdown(
                                f'<span class="source-chip">[{i}] {src["source"]} - '
                                f'Page {src["page"]}, Chunk {src["chunk_index"]} '
                                f'({relevance_pct} relevant)</span>',
                                unsafe_allow_html=True,
                            )
                            st.markdown(
                                f'<div class="chunk-preview">{src["text"][:500]}...</div>',
                                unsafe_allow_html=True,
                            )

        # Chat input
        if prompt := st.chat_input("Ask a question about your documents..."):
            # Add user message
            st.session_state.messages.append({"role": "user", "content": prompt})
            with st.chat_message("user"):
                st.markdown(prompt)

            # Retrieve and generate
            with st.chat_message("assistant"):
                stats = collection_stats(st.session_state.collection_name)
                if stats["chunks"] == 0:
                    response_text = (
                        "There are no documents in the current collection. "
                        "Please upload some documents first using the Upload tab."
                    )
                    st.markdown(response_text)
                    st.session_state.messages.append(
                        {"role": "assistant", "content": response_text}
                    )
                else:
                    # Retrieve relevant chunks
                    with st.spinner("Searching documents..."):
                        chunks = retrieve_chunks(
                            prompt,
                            st.session_state.collection_name,
                            st.session_state.top_k,
                            st.session_state.search_type,
                        )

                    # Stream the response
                    response_text = st.write_stream(
                        stream_chat_response(
                            prompt,
                            chunks,
                            st.session_state.messages,
                            st.session_state.citation_mode,
                            st.session_state.temperature,
                            st.session_state.chat_model,
                        )
                    )

                    # Show sources
                    if chunks:
                        with st.expander(f"Sources ({len(chunks)} chunks retrieved)"):
                            for i, src in enumerate(chunks, 1):
                                relevance_pct = f"{src['relevance']:.0%}"
                                st.markdown(
                                    f'<span class="source-chip">[{i}] {src["source"]} - '
                                    f'Page {src["page"]}, Chunk {src["chunk_index"]} '
                                    f'({relevance_pct} relevant)</span>',
                                    unsafe_allow_html=True,
                                )
                                st.markdown(
                                    f'<div class="chunk-preview">{src["text"][:500]}...</div>',
                                    unsafe_allow_html=True,
                                )

                    # Save to history
                    st.session_state.messages.append(
                        {
                            "role": "assistant",
                            "content": response_text,
                            "sources": chunks,
                        }
                    )
