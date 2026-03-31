"""
GitPulse - Bloomberg Terminal for GitHub AI/ML Repos
Inspired by sdan's Sentor (OSINT tracking 350k+ signals) and
sdan's continualcode project. Tracks trending AI repos, rising
stars, and open-source momentum in real-time.
"""
import json
import time
import hashlib
from datetime import datetime, timezone, timedelta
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

# GitHub API (works without token for basic queries, rate-limited to 60/hr)
GITHUB_API = "https://api.github.com"
HEADERS = {
    "Accept": "application/vnd.github.v3+json",
    "User-Agent": "GitPulse/1.0",
}

# Tracked topics for AI/ML
TRACKED_TOPICS = [
    "machine-learning", "deep-learning", "artificial-intelligence",
    "llm", "transformer", "pytorch", "tensorflow", "langchain",
    "agent", "rag", "fine-tuning", "computer-vision", "nlp",
    "reinforcement-learning", "diffusion", "multimodal",
]

REPOS_FILE = DATA_DIR / "repos.json"
PULSE_FILE = DATA_DIR / "pulse.json"


def load_data(filepath):
    if filepath.exists():
        return json.loads(filepath.read_text())
    return []


def save_data(filepath, data):
    filepath.write_text(json.dumps(data, indent=2))


def fetch_trending_repos(query: str, sort: str = "stars", days: int = 7, per_page: int = 30) -> list:
    """Fetch trending repos from GitHub Search API."""
    since = (datetime.now(timezone.utc) - timedelta(days=days)).strftime("%Y-%m-%d")
    search_query = f"{query} created:>{since}"

    try:
        resp = requests.get(
            f"{GITHUB_API}/search/repositories",
            params={
                "q": search_query,
                "sort": sort,
                "order": "desc",
                "per_page": per_page,
            },
            headers=HEADERS,
            timeout=15,
        )

        if resp.status_code == 403:
            return []  # Rate limited

        resp.raise_for_status()
        data = resp.json()

        repos = []
        for item in data.get("items", []):
            repo = {
                "id": str(item["id"]),
                "name": item["full_name"],
                "description": (item.get("description") or "")[:200],
                "url": item["html_url"],
                "stars": item["stargazers_count"],
                "forks": item["forks_count"],
                "watchers": item["watchers_count"],
                "language": item.get("language", "Unknown"),
                "topics": item.get("topics", []),
                "created_at": item["created_at"],
                "updated_at": item["updated_at"],
                "owner": {
                    "name": item["owner"]["login"],
                    "avatar": item["owner"]["avatar_url"],
                    "url": item["owner"]["html_url"],
                },
                "open_issues": item.get("open_issues_count", 0),
                "license": (item.get("license") or {}).get("spdx_id", "None"),
                "size_kb": item.get("size", 0),
                "fetched_at": datetime.now(timezone.utc).isoformat(),
                "query": query,
            }

            # Compute momentum score
            created = datetime.fromisoformat(item["created_at"].replace("Z", "+00:00"))
            age_days = max((datetime.now(timezone.utc) - created).days, 1)
            repo["stars_per_day"] = round(item["stargazers_count"] / age_days, 1)
            repo["momentum"] = round(
                (item["stargazers_count"] * 2 + item["forks_count"] * 3) / age_days, 1
            )

            repos.append(repo)

        return repos

    except Exception as e:
        print(f"Error fetching repos for '{query}': {e}")
        return []


def fetch_hot_repos(language: str = "python", per_page: int = 20) -> list:
    """Fetch repos with most stars gained recently."""
    since = (datetime.now(timezone.utc) - timedelta(days=3)).strftime("%Y-%m-%d")
    query = f"language:{language} pushed:>{since} stars:>100"

    try:
        resp = requests.get(
            f"{GITHUB_API}/search/repositories",
            params={
                "q": query,
                "sort": "stars",
                "order": "desc",
                "per_page": per_page,
            },
            headers=HEADERS,
            timeout=15,
        )
        if resp.status_code != 200:
            return []

        repos = []
        for item in resp.json().get("items", []):
            repos.append({
                "id": str(item["id"]),
                "name": item["full_name"],
                "description": (item.get("description") or "")[:200],
                "url": item["html_url"],
                "stars": item["stargazers_count"],
                "forks": item["forks_count"],
                "language": item.get("language", "Unknown"),
                "topics": item.get("topics", [])[:5],
                "updated_at": item["updated_at"],
                "owner_avatar": item["owner"]["avatar_url"],
            })
        return repos
    except Exception:
        return []


def compute_pulse() -> dict:
    """Compute the overall AI/ML open-source pulse."""
    repos = load_data(REPOS_FILE)
    if not repos:
        return {"score": 0, "trends": [], "stats": {}}

    # Aggregate stats
    total_stars = sum(r.get("stars", 0) for r in repos)
    total_forks = sum(r.get("forks", 0) for r in repos)
    avg_momentum = sum(r.get("momentum", 0) for r in repos) / max(len(repos), 1)

    # Top languages
    lang_counts = {}
    for r in repos:
        lang = r.get("language", "Unknown")
        lang_counts[lang] = lang_counts.get(lang, 0) + 1

    top_languages = sorted(lang_counts.items(), key=lambda x: x[1], reverse=True)[:8]

    # Top topics from all repos
    topic_counts = {}
    for r in repos:
        for t in r.get("topics", []):
            topic_counts[t] = topic_counts.get(t, 0) + 1

    top_topics = sorted(topic_counts.items(), key=lambda x: x[1], reverse=True)[:15]

    # Rising repos (highest momentum)
    rising = sorted(repos, key=lambda r: r.get("momentum", 0), reverse=True)[:10]

    pulse = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "total_repos_tracked": len(repos),
        "total_stars": total_stars,
        "total_forks": total_forks,
        "avg_momentum": round(avg_momentum, 1),
        "top_languages": [{"lang": l, "count": c} for l, c in top_languages],
        "top_topics": [{"topic": t, "count": c} for t, c in top_topics],
        "rising_repos": rising[:10],
        "pulse_score": min(round(avg_momentum * 10), 100),
    }

    save_data(PULSE_FILE, pulse)
    return pulse


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/scan", methods=["POST"])
def api_scan():
    """Run a full scan of trending AI/ML repos."""
    all_repos = []

    # Search across multiple AI/ML topics
    queries = [
        "artificial intelligence",
        "machine learning",
        "LLM agent",
        "transformer model",
        "deep learning",
        "RAG retrieval",
        "fine-tuning LLM",
        "computer vision AI",
    ]

    for query in queries:
        repos = fetch_trending_repos(query, days=7, per_page=15)
        all_repos.extend(repos)
        time.sleep(1)  # Rate limit

    # Also get hot Python repos
    hot = fetch_hot_repos("python", 15)
    for r in hot:
        r["query"] = "hot_python"
    all_repos.extend(hot)

    # Deduplicate by name
    seen = set()
    unique = []
    for r in all_repos:
        if r["name"] not in seen:
            seen.add(r["name"])
            unique.append(r)

    # Sort by momentum
    unique.sort(key=lambda r: r.get("momentum", r.get("stars", 0)), reverse=True)

    save_data(REPOS_FILE, unique)
    pulse = compute_pulse()

    return jsonify({
        "status": "ok",
        "repos_found": len(unique),
        "pulse": pulse,
    })


@app.route("/api/repos")
def api_repos():
    """Get tracked repos."""
    repos = load_data(REPOS_FILE)
    sort = request.args.get("sort", "momentum")
    limit = int(request.args.get("limit", 50))
    language = request.args.get("language")
    topic = request.args.get("topic")

    if language:
        repos = [r for r in repos if r.get("language", "").lower() == language.lower()]
    if topic:
        repos = [r for r in repos if topic.lower() in [t.lower() for t in r.get("topics", [])]]

    sort_key = {
        "momentum": lambda r: r.get("momentum", 0),
        "stars": lambda r: r.get("stars", 0),
        "forks": lambda r: r.get("forks", 0),
        "recent": lambda r: r.get("created_at", ""),
    }.get(sort, lambda r: r.get("momentum", 0))

    repos.sort(key=sort_key, reverse=True)
    return jsonify(repos[:limit])


@app.route("/api/pulse")
def api_pulse():
    """Get the current AI/ML pulse."""
    pulse = load_data(PULSE_FILE)
    if not pulse:
        pulse = compute_pulse()
    return jsonify(pulse)


@app.route("/api/stats")
def api_stats():
    repos = load_data(REPOS_FILE)
    return jsonify({
        "total_repos": len(repos),
        "total_stars": sum(r.get("stars", 0) for r in repos),
        "languages": len(set(r.get("language") for r in repos)),
    })


if __name__ == "__main__":
    print("\n" + "=" * 50)
    print("  GitPulse - AI/ML Open Source Intelligence")
    print("  Bloomberg Terminal for GitHub")
    print("=" * 50)
    print(f"\n  Open: http://localhost:5053\n")
    app.run(host="0.0.0.0", port=5053, debug=True)
