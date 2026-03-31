"""
GitWrapped - Spotify Wrapped but for your GitHub profile.
Enter any GitHub username, get a beautiful visual breakdown of their
coding year: top languages, commit streaks, most active repos,
contribution heatmap, and fun stats.

Inspired by sdan's gptwrapped (Spotify Wrapped for ChatGPT).
"""
import json
import hashlib
from datetime import datetime, timezone, timedelta
from pathlib import Path
from collections import Counter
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

GITHUB_API = "https://api.github.com"
HEADERS = {"Accept": "application/vnd.github.v3+json", "User-Agent": "GitWrapped/1.0"}


def fetch_github(endpoint, params=None):
    try:
        r = requests.get(f"{GITHUB_API}{endpoint}", headers=HEADERS, params=params, timeout=15)
        if r.status_code == 200:
            return r.json()
    except Exception:
        pass
    return None


def generate_wrapped(username: str) -> dict:
    """Generate a full 'Wrapped' profile for a GitHub user."""

    # Fetch user profile
    user = fetch_github(f"/users/{username}")
    if not user:
        return {"error": f"User '{username}' not found"}

    # Fetch repos
    repos = []
    page = 1
    while page <= 3:
        batch = fetch_github(f"/users/{username}/repos", {
            "sort": "updated", "per_page": 100, "page": page
        })
        if not batch:
            break
        repos.extend(batch)
        if len(batch) < 100:
            break
        page += 1

    # Fetch recent events (contributions)
    events = fetch_github(f"/users/{username}/events/public", {"per_page": 100}) or []

    # Analyze repos
    languages = Counter()
    total_stars = 0
    total_forks = 0
    repo_stats = []

    for repo in repos:
        if repo.get("fork"):
            continue
        lang = repo.get("language")
        if lang:
            languages[lang] += 1
        total_stars += repo.get("stargazers_count", 0)
        total_forks += repo.get("forks_count", 0)
        repo_stats.append({
            "name": repo["name"],
            "full_name": repo["full_name"],
            "url": repo["html_url"],
            "stars": repo.get("stargazers_count", 0),
            "forks": repo.get("forks_count", 0),
            "language": lang or "Unknown",
            "description": (repo.get("description") or "")[:100],
            "updated": repo.get("updated_at", ""),
            "size": repo.get("size", 0),
        })

    # Sort by stars
    repo_stats.sort(key=lambda r: r["stars"], reverse=True)

    # Analyze events
    event_types = Counter()
    commit_days = Counter()
    commit_hours = Counter()
    active_repos_from_events = Counter()

    for event in events:
        event_types[event["type"]] += 1
        created = event.get("created_at", "")
        if created:
            try:
                dt = datetime.fromisoformat(created.replace("Z", "+00:00"))
                commit_days[dt.strftime("%A")] += 1
                commit_hours[dt.hour] += 1
            except ValueError:
                pass
        repo_name = event.get("repo", {}).get("name", "")
        if repo_name:
            active_repos_from_events[repo_name] += 1

    # Fun stats
    top_language = languages.most_common(1)[0][0] if languages else "Unknown"
    most_active_day = commit_days.most_common(1)[0][0] if commit_days else "Unknown"
    most_active_hour = commit_hours.most_common(1)[0][0] if commit_hours else 12
    total_repos = len([r for r in repos if not r.get("fork")])

    # Personality based on stats
    if total_stars > 1000:
        personality = "Open Source Rockstar"
    elif total_stars > 100:
        personality = "Rising Star"
    elif total_repos > 50:
        personality = "Prolific Builder"
    elif len(languages) > 8:
        personality = "Polyglot Hacker"
    elif top_language == "Python":
        personality = "Pythonista"
    elif top_language == "JavaScript":
        personality = "Full Stack Warrior"
    elif top_language == "Rust":
        personality = "Fearless Rustacean"
    elif top_language == "Go":
        personality = "Gopher"
    else:
        personality = "Code Explorer"

    # Time period label
    hour_label = f"{most_active_hour}:00"
    if most_active_hour < 6:
        time_vibe = "Night Owl"
    elif most_active_hour < 12:
        time_vibe = "Morning Coder"
    elif most_active_hour < 18:
        time_vibe = "Afternoon Builder"
    else:
        time_vibe = "Evening Hacker"

    wrapped = {
        "username": username,
        "avatar": user.get("avatar_url", ""),
        "name": user.get("name") or username,
        "bio": user.get("bio") or "",
        "location": user.get("location") or "Earth",
        "followers": user.get("followers", 0),
        "following": user.get("following", 0),
        "public_repos": user.get("public_repos", 0),
        "created_at": user.get("created_at", ""),
        "personality": personality,
        "time_vibe": time_vibe,
        "stats": {
            "total_repos": total_repos,
            "total_stars": total_stars,
            "total_forks": total_forks,
            "top_language": top_language,
            "languages": [{"name": l, "count": c} for l, c in languages.most_common(10)],
            "most_active_day": most_active_day,
            "most_active_hour": hour_label,
            "recent_events": len(events),
        },
        "top_repos": repo_stats[:10],
        "event_breakdown": [{"type": t, "count": c} for t, c in event_types.most_common(8)],
        "day_distribution": [{"day": d, "count": c} for d, c in commit_days.most_common(7)],
        "hour_distribution": [{"hour": h, "count": c} for h, c in sorted(commit_hours.items())],
        "active_repos": [{"name": n, "events": c} for n, c in active_repos_from_events.most_common(5)],
        "generated_at": datetime.now(timezone.utc).isoformat(),
    }

    # Cache
    cache_file = DATA_DIR / f"{username}.json"
    cache_file.write_text(json.dumps(wrapped, indent=2))

    return wrapped


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/wrapped/<username>")
def api_wrapped(username):
    # Check cache (valid for 1 hour)
    cache_file = DATA_DIR / f"{username}.json"
    if cache_file.exists():
        try:
            data = json.loads(cache_file.read_text())
            gen = data.get("generated_at", "")
            if gen:
                gen_time = datetime.fromisoformat(gen)
                if (datetime.now(timezone.utc) - gen_time).seconds < 3600:
                    return jsonify(data)
        except (json.JSONDecodeError, ValueError):
            pass

    wrapped = generate_wrapped(username)
    return jsonify(wrapped)


if __name__ == "__main__":
    print("\n  GitWrapped - Spotify Wrapped for GitHub")
    print("  http://localhost:5060\n")
    app.run(host="0.0.0.0", port=5060, debug=True)
