"""
Chat with PDF - A Streamlit RAG Application
Inspired by awesome-llm-apps RAG tutorials.

Upload one or more PDFs and have a conversation with their contents using
a simple in-memory RAG pipeline (no external vector DB required).
"""

import io
import os
import sys
import streamlit as st
import numpy as np
from PyPDF2 import PdfReader
from openai import OpenAI

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from shared_theme import inject_theme, app_header

# ---------------------------------------------------------------------------
# Page config
# ---------------------------------------------------------------------------
st.set_page_config(
    page_title="Chat with PDF",
    page_icon="📄",
    layout="wide",
)

inject_theme()

# ---------------------------------------------------------------------------
# Session state defaults
# ---------------------------------------------------------------------------
_defaults = {
    "messages": [],
    "chunks": [],          # list[dict] with keys: text, source, page
    "embeddings": None,    # np.ndarray  (n_chunks, dim)
    "files_processed": [],
    "total_pages": 0,
    "total_tokens_est": 0,
}
for key, val in _defaults.items():
    if key not in st.session_state:
        st.session_state[key] = val

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def extract_text_from_pdf(pdf_file) -> list[dict]:
    """Return a list of {'page': int, 'text': str} for every page."""
    reader = PdfReader(pdf_file)
    pages = []
    for i, page in enumerate(reader.pages):
        text = page.extract_text() or ""
        if text.strip():
            pages.append({"page": i + 1, "text": text})
    return pages


def chunk_text(
    pages: list[dict],
    source_name: str,
    chunk_size: int = 1000,
    overlap: int = 200,
) -> list[dict]:
    """Split extracted pages into overlapping chunks."""
    chunks = []
    for page_info in pages:
        text = page_info["text"]
        page_num = page_info["page"]
        start = 0
        while start < len(text):
            end = start + chunk_size
            chunk_text_str = text[start:end]
            if chunk_text_str.strip():
                chunks.append(
                    {
                        "text": chunk_text_str,
                        "source": source_name,
                        "page": page_num,
                    }
                )
            start += chunk_size - overlap
    return chunks


def get_embeddings(client: OpenAI, texts: list[str], model: str = "openai/text-embedding-3-small") -> np.ndarray:
    """Embed a batch of texts using OpenAI embeddings API. Handles batching for large inputs."""
    all_embeddings = []
    batch_size = 256  # OpenAI recommended max batch
    for i in range(0, len(texts), batch_size):
        batch = texts[i : i + batch_size]
        response = client.embeddings.create(input=batch, model=model)
        batch_embs = [item.embedding for item in response.data]
        all_embeddings.extend(batch_embs)
    return np.array(all_embeddings, dtype=np.float32)


def cosine_similarity(query_vec: np.ndarray, corpus_vecs: np.ndarray) -> np.ndarray:
    """Compute cosine similarity between a query vector and a matrix of corpus vectors."""
    # Normalize
    query_norm = query_vec / (np.linalg.norm(query_vec) + 1e-10)
    corpus_norms = corpus_vecs / (
        np.linalg.norm(corpus_vecs, axis=1, keepdims=True) + 1e-10
    )
    return corpus_norms @ query_norm


def retrieve_top_k(
    client: OpenAI,
    query: str,
    chunks: list[dict],
    embeddings: np.ndarray,
    top_k: int = 5,
) -> list[dict]:
    """Embed the query and return the top-k most similar chunks."""
    query_emb = get_embeddings(client, [query])[0]
    scores = cosine_similarity(query_emb, embeddings)
    top_indices = np.argsort(scores)[::-1][:top_k]
    results = []
    for idx in top_indices:
        chunk = chunks[idx].copy()
        chunk["score"] = float(scores[idx])
        results.append(chunk)
    return results


def build_context_prompt(retrieved_chunks: list[dict]) -> str:
    """Format retrieved chunks into a context block for the LLM."""
    parts = []
    for i, chunk in enumerate(retrieved_chunks, 1):
        parts.append(
            f"[Source {i} | {chunk['source']} - Page {chunk['page']} | "
            f"Similarity: {chunk['score']:.2f}]\n{chunk['text']}"
        )
    return "\n\n---\n\n".join(parts)


def estimate_tokens(text: str) -> int:
    """Rough token estimate (~4 chars per token for English text)."""
    return len(text) // 4


# ---------------------------------------------------------------------------
# Sidebar
# ---------------------------------------------------------------------------
with st.sidebar:
    st.title("Chat with PDF")
    st.caption("Upload PDFs and ask questions about their content.")

    # API key
    api_key = st.text_input("OpenRouter API Key", type="password", help="Your OpenRouter API key (openrouter.ai)")
    if api_key:
        client = OpenAI(api_key=api_key, base_url="https://openrouter.ai/api/v1")
    else:
        client = None

    st.divider()

    # Settings
    st.subheader("RAG Settings")
    chunk_size = st.slider("Chunk size (chars)", 500, 2000, 1000, step=100)
    chunk_overlap = st.slider("Overlap (chars)", 50, 500, 200, step=50)
    top_k = st.slider("Top-k results", 1, 10, 5)
    temperature = st.slider("Temperature", 0.0, 1.0, 0.3, step=0.05)

    st.divider()

    # File uploader (multi-PDF)
    uploaded_files = st.file_uploader(
        "Upload PDF(s)",
        type=["pdf"],
        accept_multiple_files=True,
    )

    # Process button
    if uploaded_files and client:
        new_files = [
            f for f in uploaded_files
            if f.name not in st.session_state.files_processed
        ]
        if new_files:
            if st.button("Process PDFs", type="primary", use_container_width=True):
                all_new_chunks: list[dict] = []
                progress = st.progress(0, text="Processing PDFs...")

                for file_idx, pdf_file in enumerate(new_files):
                    progress.progress(
                        (file_idx) / len(new_files),
                        text=f"Extracting text from {pdf_file.name}...",
                    )
                    pages = extract_text_from_pdf(pdf_file)
                    st.session_state.total_pages += len(pages)
                    chunks = chunk_text(pages, pdf_file.name, chunk_size, chunk_overlap)
                    all_new_chunks.extend(chunks)
                    st.session_state.files_processed.append(pdf_file.name)

                if all_new_chunks:
                    progress.progress(0.7, text="Generating embeddings...")
                    texts = [c["text"] for c in all_new_chunks]
                    new_embeddings = get_embeddings(client, texts)

                    # Merge with existing
                    st.session_state.chunks.extend(all_new_chunks)
                    if st.session_state.embeddings is not None:
                        st.session_state.embeddings = np.vstack(
                            [st.session_state.embeddings, new_embeddings]
                        )
                    else:
                        st.session_state.embeddings = new_embeddings

                    st.session_state.total_tokens_est += sum(
                        estimate_tokens(c["text"]) for c in all_new_chunks
                    )

                progress.progress(1.0, text="Done!")
                st.rerun()
        else:
            st.success("All uploaded PDFs are already processed.")

    elif uploaded_files and not client:
        st.warning("Enter your OpenRouter API key to process PDFs.")

    st.divider()

    # Document stats
    if st.session_state.chunks:
        st.subheader("Document Stats")
        col1, col2 = st.columns(2)
        col1.metric("Pages", st.session_state.total_pages)
        col2.metric("Chunks", len(st.session_state.chunks))
        st.metric("Est. Tokens", f"{st.session_state.total_tokens_est:,}")
        st.caption("Files indexed: " + ", ".join(st.session_state.files_processed))

    # Clear chat
    if st.session_state.messages:
        if st.button("Clear Chat", use_container_width=True):
            st.session_state.messages = []
            st.rerun()

    # Reset everything
    if st.session_state.chunks:
        if st.button("Reset All Data", use_container_width=True):
            for key, val in _defaults.items():
                st.session_state[key] = val
            st.rerun()

# ---------------------------------------------------------------------------
# Main chat area
# ---------------------------------------------------------------------------

# Header
app_header("Chat with PDF", "Upload PDFs and have intelligent conversations with your documents")

if not st.session_state.chunks:
    st.info(
        "Upload one or more PDFs in the sidebar and click **Process PDFs** to get started. "
        "You will need an OpenRouter API key."
    )

    # Show a preview if files are uploaded but not yet processed
    if uploaded_files:
        st.subheader("PDF Preview")
        for pdf_file in uploaded_files:
            with st.expander(f"{pdf_file.name}"):
                try:
                    reader = PdfReader(pdf_file)
                    st.caption(f"{len(reader.pages)} pages")
                    first_page_text = reader.pages[0].extract_text() or ""
                    preview = first_page_text[:500]
                    if len(first_page_text) > 500:
                        preview += "..."
                    st.text(preview)
                    # Reset file pointer for later processing
                    pdf_file.seek(0)
                except Exception as e:
                    st.error(f"Could not preview: {e}")

else:
    # Render chat history
    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])
            # Show sources for assistant messages
            if msg["role"] == "assistant" and "sources" in msg:
                with st.expander("View source chunks"):
                    for src in msg["sources"]:
                        st.markdown(
                            f"**{src['source']}** - Page {src['page']} "
                            f"(similarity: {src['score']:.2f})"
                        )
                        st.text(src["text"][:300] + ("..." if len(src["text"]) > 300 else ""))
                        st.divider()

    # Chat input
    if prompt := st.chat_input("Ask a question about your PDF(s)..."):
        if not client:
            st.error("Please enter your OpenRouter API key in the sidebar.")
        else:
            # Display user message
            st.session_state.messages.append({"role": "user", "content": prompt})
            with st.chat_message("user"):
                st.markdown(prompt)

            # Retrieve relevant chunks
            retrieved = retrieve_top_k(
                client,
                prompt,
                st.session_state.chunks,
                st.session_state.embeddings,
                top_k=top_k,
            )
            context = build_context_prompt(retrieved)

            # Build messages for the LLM
            system_prompt = (
                "You are a helpful assistant that answers questions based on the provided "
                "document context. Use ONLY the information from the context below to answer. "
                "If the context does not contain enough information to answer the question, "
                "say so clearly. When referencing information, mention the source file and "
                "page number.\n\n"
                f"CONTEXT:\n{context}"
            )

            llm_messages = [{"role": "system", "content": system_prompt}]
            # Include recent chat history for conversational context (last 10 exchanges)
            for msg in st.session_state.messages[-10:]:
                if msg["role"] in ("user", "assistant"):
                    llm_messages.append(
                        {"role": msg["role"], "content": msg["content"]}
                    )

            # Stream the response
            with st.chat_message("assistant"):
                response_placeholder = st.empty()
                full_response = ""

                stream = client.chat.completions.create(
                    model="anthropic/claude-sonnet-4.6",
                    messages=llm_messages,
                    temperature=temperature,
                    stream=True,
                )

                for chunk in stream:
                    delta = chunk.choices[0].delta
                    if delta.content:
                        full_response += delta.content
                        response_placeholder.markdown(full_response + "▌")

                response_placeholder.markdown(full_response)

                # Show sources
                with st.expander("View source chunks"):
                    for src in retrieved:
                        st.markdown(
                            f"**{src['source']}** - Page {src['page']} "
                            f"(similarity: {src['score']:.2f})"
                        )
                        st.text(src["text"][:300] + ("..." if len(src["text"]) > 300 else ""))
                        st.divider()

            # Save to history
            st.session_state.messages.append(
                {
                    "role": "assistant",
                    "content": full_response,
                    "sources": retrieved,
                }
            )
