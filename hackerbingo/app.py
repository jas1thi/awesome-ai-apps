"""
HackerBingo - Real-time buzzword bingo from Hacker News.
Generates a 5x5 bingo card with tech buzzwords.
Stories tick in live from HN and auto-mark matching squares.

Inspired by sdan's viral mini-apps.
"""
import json
import random
import requests
from flask import Flask, render_template, jsonify

BASE_DIR = __import__('pathlib').Path(__file__).parent

app = Flask(
    __name__,
    template_folder=str(BASE_DIR / "templates"),
    static_folder=str(BASE_DIR / "static"),
)

BUZZWORDS = [
    "AI", "LLM", "GPT", "AGI", "blockchain", "crypto", "Rust",
    "startup", "YC", "Series A", "open source", "Linux", "Apple",
    "Google", "Microsoft", "OpenAI", "Meta", "Nvidia", "cloud",
    "Kubernetes", "Docker", "React", "Next.js", "TypeScript",
    "Python", "machine learning", "neural network", "transformer",
    "fine-tune", "prompt", "agent", "RAG", "embedding",
    "self-driving", "robotics", "quantum", "Web3", "NFT",
    "remote work", "layoffs", "hiring", "10x", "burnout",
    "technical debt", "microservices", "serverless", "edge",
    "privacy", "GDPR", "security", "hack", "breach",
    "ChatGPT", "Claude", "Gemini", "Llama", "open weights",
    "SaaS", "B2B", "PLG", "ARR", "MRR", "churn",
    "PostgreSQL", "SQLite", "Redis", "S3", "Vercel",
    "Tailwind", "Svelte", "HTMX", "WebAssembly",
    "founder", "bootstrapped", "venture capital", "unicorn",
    "deep learning", "computer vision", "NLP", "reinforcement",
    "RISC-V", "ARM", "M4", "GPU", "TPU",
]


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/card")
def api_card():
    """Generate a random 5x5 bingo card."""
    words = random.sample(BUZZWORDS, 24)
    words.insert(12, "FREE")  # Center square
    card = [words[i:i+5] for i in range(0, 25, 5)]
    return jsonify({"card": card, "flat": words})


@app.route("/api/stories")
def api_stories():
    """Fetch latest HN stories for matching."""
    try:
        resp = requests.get(
            "https://hacker-news.firebaseio.com/v0/newstories.json", timeout=10
        )
        story_ids = resp.json()[:30]

        stories = []
        for sid in story_ids[:15]:
            try:
                s = requests.get(
                    f"https://hacker-news.firebaseio.com/v0/item/{sid}.json", timeout=5
                ).json()
                if s and "title" in s:
                    stories.append({
                        "id": sid,
                        "title": s["title"],
                        "url": s.get("url", f"https://news.ycombinator.com/item?id={sid}"),
                        "score": s.get("score", 0),
                        "by": s.get("by", ""),
                    })
            except Exception:
                continue

        return jsonify(stories)
    except Exception:
        return jsonify([])


if __name__ == "__main__":
    print("\n  HackerBingo - Tech Buzzword Bingo")
    print("  http://localhost:5062\n")
    app.run(host="0.0.0.0", port=5062, debug=True)
