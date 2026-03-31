"""
PaperFeed - Scroll AI/ML research papers like TikTok.
Inspired by sdan's WikWok (scroll Wikipedia like TikTok).
Fetches papers from arXiv, generates plain-English summaries,
and presents them in a beautiful infinite-scroll mobile-first UI.
"""
import json
import re
import hashlib
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from pathlib import Path
import requests
from flask import Flask, render_template, jsonify, request

BASE_DIR = Path(__file__).parent
DATA_DIR = BASE_DIR / "data"
DATA_DIR.mkdir(exist_ok=True)

app = Flask(
    __name__,
    template_folder=str(BASE_DIR / "templates"),
    static_folder=str(BASE_DIR / "static"),
)

# arXiv categories for AI/ML
CATEGORIES = {
    "cs.AI": "Artificial Intelligence",
    "cs.LG": "Machine Learning",
    "cs.CL": "Computation & Language (NLP)",
    "cs.CV": "Computer Vision",
    "cs.NE": "Neural & Evolutionary Computing",
    "cs.RO": "Robotics",
    "stat.ML": "Statistics - ML",
    "cs.IR": "Information Retrieval",
}

PAPERS_FILE = DATA_DIR / "papers.json"


def load_papers() -> list[dict]:
    if PAPERS_FILE.exists():
        return json.loads(PAPERS_FILE.read_text())
    return []


def save_papers(papers: list[dict]):
    PAPERS_FILE.write_text(json.dumps(papers, indent=2))


def fetch_arxiv_papers(category: str = "cs.AI", max_results: int = 30) -> list[dict]:
    """Fetch latest papers from arXiv API."""
    url = (
        f"http://export.arxiv.org/api/query?"
        f"search_query=cat:{category}&start=0&max_results={max_results}"
        f"&sortBy=submittedDate&sortOrder=descending"
    )

    try:
        resp = requests.get(url, timeout=15)
        resp.raise_for_status()
    except Exception as e:
        print(f"Error fetching arXiv: {e}")
        return []

    # Parse Atom XML
    ns = {
        "atom": "http://www.w3.org/2005/Atom",
        "arxiv": "http://arxiv.org/schemas/atom",
    }

    root = ET.fromstring(resp.text)
    papers = []

    for entry in root.findall("atom:entry", ns):
        paper_id = entry.find("atom:id", ns).text.strip()
        title = entry.find("atom:title", ns).text.strip().replace("\n", " ")
        summary = entry.find("atom:summary", ns).text.strip().replace("\n", " ")
        published = entry.find("atom:published", ns).text.strip()

        authors = []
        for author in entry.findall("atom:author", ns):
            name = author.find("atom:name", ns)
            if name is not None:
                authors.append(name.text.strip())

        # Get categories
        categories = []
        for cat in entry.findall("atom:category", ns):
            term = cat.get("term", "")
            if term:
                categories.append(term)

        # Get PDF link
        pdf_url = ""
        for link in entry.findall("atom:link", ns):
            if link.get("title") == "pdf":
                pdf_url = link.get("href", "")

        # Generate a simplified summary
        simple_summary = generate_simple_summary(title, summary)

        # Compute relevance tags
        tags = extract_tags(title, summary)

        paper = {
            "id": hashlib.md5(paper_id.encode()).hexdigest()[:10],
            "arxiv_id": paper_id.split("/abs/")[-1] if "/abs/" in paper_id else paper_id,
            "title": title,
            "authors": authors[:5],
            "abstract": summary,
            "simple_summary": simple_summary,
            "published": published,
            "categories": categories,
            "category_names": [CATEGORIES.get(c, c) for c in categories if c in CATEGORIES],
            "pdf_url": pdf_url or paper_id.replace("/abs/", "/pdf/"),
            "tags": tags,
            "likes": 0,
            "bookmarked": False,
        }
        papers.append(paper)

    return papers


def generate_simple_summary(title: str, abstract: str) -> str:
    """Generate a plain-English TL;DR from the abstract.
    This is a rule-based summarizer. For production, plug in Claude API.
    """
    # Extract key sentences
    sentences = abstract.split(". ")
    if not sentences:
        return abstract[:200]

    # First sentence usually states the problem
    problem = sentences[0].strip()

    # Find the method/approach sentence
    method = ""
    for s in sentences:
        s_lower = s.lower()
        if any(w in s_lower for w in ["we propose", "we introduce", "we present", "our approach", "our method", "this paper"]):
            method = s.strip()
            break

    # Find results sentence
    result = ""
    for s in sentences:
        s_lower = s.lower()
        if any(w in s_lower for w in ["achieve", "outperform", "improve", "result", "demonstrate", "show that", "state-of-the-art"]):
            result = s.strip()
            break

    parts = []
    if problem:
        parts.append(problem)
    if method and method != problem:
        parts.append(method)
    if result and result != method and result != problem:
        parts.append(result)

    summary = ". ".join(parts)
    if not summary.endswith("."):
        summary += "."

    return summary[:500]


def extract_tags(title: str, abstract: str) -> list[str]:
    """Extract relevant tags from paper content."""
    text = f"{title} {abstract}".lower()
    possible_tags = [
        "transformer", "attention", "llm", "gpt", "bert", "diffusion",
        "reinforcement learning", "gan", "cnn", "rnn", "lstm",
        "graph neural", "self-supervised", "contrastive", "multimodal",
        "vision", "language model", "fine-tuning", "pre-training",
        "few-shot", "zero-shot", "prompt", "retrieval", "embedding",
        "agent", "reasoning", "chain-of-thought", "alignment",
        "safety", "robustness", "efficiency", "compression",
        "object detection", "segmentation", "generation",
        "speech", "audio", "video", "3d", "point cloud",
    ]
    return [tag for tag in possible_tags if tag in text][:6]


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/papers")
def api_papers():
    """Get papers, optionally filtered by category."""
    category = request.args.get("category", "cs.AI")
    offset = int(request.args.get("offset", 0))
    limit = int(request.args.get("limit", 10))
    refresh = request.args.get("refresh", "false") == "true"

    papers = load_papers()

    # Fetch new papers if needed or requested
    if not papers or refresh:
        all_papers = []
        for cat in ["cs.AI", "cs.LG", "cs.CL", "cs.CV"]:
            fetched = fetch_arxiv_papers(cat, max_results=40)
            all_papers.extend(fetched)

        # Deduplicate by arxiv_id
        seen = set()
        unique_papers = []
        for p in all_papers:
            if p["arxiv_id"] not in seen:
                seen.add(p["arxiv_id"])
                unique_papers.append(p)

        # Sort by date
        unique_papers.sort(key=lambda p: p["published"], reverse=True)
        save_papers(unique_papers)
        papers = unique_papers

    # Filter by category if specified and not "all"
    if category != "all":
        papers = [p for p in papers if category in p.get("categories", [])]

    # Paginate
    page = papers[offset:offset + limit]
    return jsonify({
        "papers": page,
        "total": len(papers),
        "offset": offset,
        "has_more": offset + limit < len(papers),
    })


@app.route("/api/papers/<paper_id>/like", methods=["POST"])
def like_paper(paper_id):
    papers = load_papers()
    for p in papers:
        if p["id"] == paper_id:
            p["likes"] = p.get("likes", 0) + 1
            save_papers(papers)
            return jsonify({"likes": p["likes"]})
    return jsonify({"error": "not found"}), 404


@app.route("/api/papers/<paper_id>/bookmark", methods=["POST"])
def bookmark_paper(paper_id):
    papers = load_papers()
    for p in papers:
        if p["id"] == paper_id:
            p["bookmarked"] = not p.get("bookmarked", False)
            save_papers(papers)
            return jsonify({"bookmarked": p["bookmarked"]})
    return jsonify({"error": "not found"}), 404


@app.route("/api/stats")
def api_stats():
    papers = load_papers()
    return jsonify({
        "total": len(papers),
        "categories": list(set(c for p in papers for c in p.get("categories", []))),
        "top_tags": _count_tags(papers),
    })


def _count_tags(papers):
    from collections import Counter
    tags = Counter()
    for p in papers:
        for t in p.get("tags", []):
            tags[t] += 1
    return [{"tag": t, "count": c} for t, c in tags.most_common(15)]


if __name__ == "__main__":
    print("\n" + "=" * 50)
    print("  PaperFeed - Scroll AI Papers Like TikTok")
    print("  Inspired by sdan's WikWok")
    print("=" * 50)
    print(f"\n  Open: http://localhost:5051\n")
    app.run(host="0.0.0.0", port=5051, debug=True)
