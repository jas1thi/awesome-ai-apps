"""
SaaSRadar - Automated SaaS Idea Validator
Inspired by sdan's prediction market work (Fourcast) and autoresearch's
autonomous evaluation loop. Scans the internet for pain points,
validates ideas against market signals, and scores opportunities.

Fills the user's empty 'weekly SaaS ideas/' folder with real intel.
"""
import json
import time
import hashlib
import re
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

IDEAS_FILE = DATA_DIR / "ideas.json"
SCAN_FILE = DATA_DIR / "scans.json"

# Pain point detection patterns
PAIN_PATTERNS = [
    r"i wish there was",
    r"i need a tool",
    r"is there a",
    r"looking for a",
    r"struggling with",
    r"frustrated with",
    r"hate that",
    r"so annoying",
    r"manually doing",
    r"waste.{0,20}time",
    r"there must be a better way",
    r"anyone know.{0,30}tool",
    r"alternative to",
    r"too expensive",
    r"doesn't work",
    r"broken",
    r"terrible ux",
]

# SaaS categories that align with your skills
BUILDER_CATEGORIES = [
    "AI-powered tools",
    "Developer tools",
    "Automation & workflows",
    "Data analysis & dashboards",
    "API services",
    "Agent-based services",
    "Chrome extensions",
    "Slack/Discord bots",
    "Email tools",
    "Content creation",
]


def load_data(filepath, default=None):
    if filepath.exists():
        try:
            return json.loads(filepath.read_text())
        except json.JSONDecodeError:
            pass
    return default if default is not None else []


def save_data(filepath, data):
    filepath.write_text(json.dumps(data, indent=2))


def scan_reddit_for_pain_points(subreddit: str, limit: int = 25) -> list:
    """Scan a subreddit for posts expressing pain points."""
    results = []
    try:
        headers = {"User-Agent": "SaaSRadar/1.0 (Idea Validator)"}
        resp = requests.get(
            f"https://www.reddit.com/r/{subreddit}/hot.json?limit={limit}",
            headers=headers,
            timeout=10,
        )
        if resp.status_code != 200:
            return []

        for post in resp.json().get("data", {}).get("children", []):
            p = post["data"]
            title = p.get("title", "")
            body = p.get("selftext", "") or ""
            text = f"{title} {body}".lower()

            # Check for pain patterns
            matched_patterns = []
            for pattern in PAIN_PATTERNS:
                if re.search(pattern, text):
                    matched_patterns.append(pattern)

            if not matched_patterns:
                continue

            pain_score = min(len(matched_patterns) / 3, 1.0)
            engagement = p.get("score", 0) + p.get("num_comments", 0) * 2
            engagement_score = min(engagement / 100, 1.0)

            results.append({
                "id": hashlib.md5(p.get("permalink", "").encode()).hexdigest()[:10],
                "source": f"r/{subreddit}",
                "title": title[:200],
                "body": body[:500],
                "url": f"https://reddit.com{p.get('permalink', '')}",
                "upvotes": p.get("score", 0),
                "comments": p.get("num_comments", 0),
                "pain_patterns": matched_patterns,
                "pain_score": round(pain_score, 2),
                "engagement_score": round(engagement_score, 2),
                "timestamp": datetime.now(timezone.utc).isoformat(),
            })

    except Exception as e:
        print(f"Error scanning r/{subreddit}: {e}")

    return results


def scan_hackernews_for_pain_points(limit: int = 30) -> list:
    """Scan HN Ask/Show posts for pain points and opportunities."""
    results = []
    try:
        # Check Ask HN and Show HN
        for story_type in ["askstories", "showstories"]:
            resp = requests.get(
                f"https://hacker-news.firebaseio.com/v0/{story_type}.json",
                timeout=10,
            )
            story_ids = resp.json()[:limit]

            for sid in story_ids[:15]:
                try:
                    story = requests.get(
                        f"https://hacker-news.firebaseio.com/v0/item/{sid}.json",
                        timeout=5,
                    ).json()
                    if not story or "title" not in story:
                        continue

                    title = story.get("title", "")
                    text = story.get("text", "") or ""
                    combined = f"{title} {text}".lower()

                    matched = [p for p in PAIN_PATTERNS if re.search(p, combined)]
                    if not matched and story_type != "showstories":
                        continue

                    is_show = "Show HN" in title
                    url = story.get("url", f"https://news.ycombinator.com/item?id={sid}")

                    results.append({
                        "id": hashlib.md5(str(sid).encode()).hexdigest()[:10],
                        "source": "Show HN" if is_show else "Ask HN",
                        "title": title[:200],
                        "body": text[:500],
                        "url": url,
                        "upvotes": story.get("score", 0),
                        "comments": story.get("descendants", 0),
                        "pain_patterns": matched,
                        "pain_score": round(min(len(matched) / 3, 1.0), 2) if matched else 0.3,
                        "engagement_score": round(min(story.get("score", 0) / 200, 1.0), 2),
                        "timestamp": datetime.now(timezone.utc).isoformat(),
                        "is_competitor": is_show,
                    })
                except Exception:
                    continue

    except Exception as e:
        print(f"Error scanning HN: {e}")

    return results


def generate_idea_from_signals(signals: list) -> list:
    """Analyze pain points and generate SaaS ideas."""
    ideas = []

    for signal in signals:
        title_lower = signal["title"].lower()
        body_lower = signal.get("body", "").lower()
        text = f"{title_lower} {body_lower}"

        # Extract the core pain point
        pain = signal["title"]

        # Try to identify the domain
        domains = {
            "email": ["email", "inbox", "newsletter", "outreach"],
            "scheduling": ["calendar", "meeting", "schedule", "booking"],
            "data": ["data", "analytics", "dashboard", "report", "csv", "excel"],
            "writing": ["writing", "content", "blog", "copy", "seo"],
            "code": ["code", "developer", "api", "git", "deploy", "debug"],
            "design": ["design", "ui", "ux", "figma", "mockup"],
            "marketing": ["marketing", "ads", "social media", "growth"],
            "sales": ["sales", "crm", "lead", "prospect", "outreach"],
            "productivity": ["productivity", "workflow", "automate", "task"],
            "ai": ["ai", "ml", "gpt", "llm", "model", "train"],
        }

        matched_domain = "general"
        for domain, keywords in domains.items():
            if any(k in text for k in keywords):
                matched_domain = domain
                break

        # Score the opportunity
        pain_score = signal.get("pain_score", 0)
        engagement = signal.get("engagement_score", 0)

        # Buildability based on our skills
        build_keywords = ["python", "api", "web", "bot", "automation", "ai", "data", "tool"]
        buildability = min(sum(1 for k in build_keywords if k in text) / 3, 1.0)
        if matched_domain in ["code", "ai", "data", "productivity"]:
            buildability = max(buildability, 0.7)

        overall = (pain_score * 0.35 + engagement * 0.25 + buildability * 0.25 + 0.15)

        idea = {
            "id": signal["id"],
            "pain_point": pain,
            "domain": matched_domain,
            "source": signal["source"],
            "source_url": signal["url"],
            "engagement": {
                "upvotes": signal.get("upvotes", 0),
                "comments": signal.get("comments", 0),
            },
            "scores": {
                "pain": round(pain_score, 2),
                "engagement": round(engagement, 2),
                "buildability": round(buildability, 2),
                "overall": round(overall, 2),
            },
            "priority": "high" if overall >= 0.6 else "medium" if overall >= 0.4 else "low",
            "is_competitor": signal.get("is_competitor", False),
            "generated_at": datetime.now(timezone.utc).isoformat(),
        }
        ideas.append(idea)

    # Sort by overall score
    ideas.sort(key=lambda i: i["scores"]["overall"], reverse=True)
    return ideas


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/scan", methods=["POST"])
def api_scan():
    """Run a full scan for SaaS opportunities."""
    all_signals = []

    # Scan relevant subreddits
    subreddits = [
        "SaaS", "startups", "Entrepreneur",
        "smallbusiness", "webdev", "programming",
        "productivity", "freelance",
    ]

    for sub in subreddits:
        signals = scan_reddit_for_pain_points(sub, limit=20)
        all_signals.extend(signals)
        time.sleep(1)

    # Scan HackerNews
    hn_signals = scan_hackernews_for_pain_points(limit=25)
    all_signals.extend(hn_signals)

    # Generate ideas from signals
    ideas = generate_idea_from_signals(all_signals)

    # Save
    existing = load_data(IDEAS_FILE, [])
    existing_ids = {i["id"] for i in existing}
    new_ideas = [i for i in ideas if i["id"] not in existing_ids]
    all_ideas = new_ideas + existing
    all_ideas.sort(key=lambda i: i["scores"]["overall"], reverse=True)
    save_data(IDEAS_FILE, all_ideas[:200])

    # Save scan record
    scans = load_data(SCAN_FILE, [])
    scans.append({
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "signals_found": len(all_signals),
        "ideas_generated": len(new_ideas),
        "sources_scanned": len(subreddits) + 1,
    })
    save_data(SCAN_FILE, scans[-50:])

    return jsonify({
        "status": "ok",
        "signals_found": len(all_signals),
        "new_ideas": len(new_ideas),
        "total_ideas": len(all_ideas),
    })


@app.route("/api/ideas")
def api_ideas():
    """Get scored SaaS ideas."""
    ideas = load_data(IDEAS_FILE, [])
    domain = request.args.get("domain")
    priority = request.args.get("priority")
    limit = int(request.args.get("limit", 50))

    if domain:
        ideas = [i for i in ideas if i["domain"] == domain]
    if priority:
        ideas = [i for i in ideas if i["priority"] == priority]

    return jsonify(ideas[:limit])


@app.route("/api/stats")
def api_stats():
    ideas = load_data(IDEAS_FILE, [])
    scans = load_data(SCAN_FILE, [])

    domain_counts = Counter(i["domain"] for i in ideas)
    priority_counts = Counter(i["priority"] for i in ideas)

    return jsonify({
        "total_ideas": len(ideas),
        "high_priority": priority_counts.get("high", 0),
        "medium_priority": priority_counts.get("medium", 0),
        "total_scans": len(scans),
        "domains": [{"domain": d, "count": c} for d, c in domain_counts.most_common(10)],
        "avg_score": round(sum(i["scores"]["overall"] for i in ideas) / max(len(ideas), 1), 2),
        "last_scan": scans[-1] if scans else None,
    })


@app.route("/api/domains")
def api_domains():
    ideas = load_data(IDEAS_FILE, [])
    domains = Counter(i["domain"] for i in ideas)
    return jsonify([{"domain": d, "count": c} for d, c in domains.most_common()])


@app.route("/api/competitors")
def api_competitors():
    """Get Show HN / competitor signals."""
    ideas = load_data(IDEAS_FILE, [])
    competitors = [i for i in ideas if i.get("is_competitor")]
    return jsonify(competitors)


@app.route("/api/weekly-report")
def api_weekly_report():
    """Generate a weekly SaaS ideas report and save to the weekly folder."""
    ideas = load_data(IDEAS_FILE, [])
    high = [i for i in ideas if i["priority"] == "high"]
    medium = [i for i in ideas if i["priority"] == "medium"]
    competitors = [i for i in ideas if i.get("is_competitor")]

    # Build markdown report
    date = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    lines = [
        f"# Weekly SaaS Ideas Report - {date}",
        f"*Generated by SaaSRadar*\n",
        f"**{len(ideas)}** total ideas | **{len(high)}** high priority | **{len(competitors)}** competitors spotted\n",
        "---\n",
        "## High Priority Opportunities",
    ]

    for idea in high[:10]:
        s = idea["scores"]
        lines.append(f"### [{idea['pain_point'][:80]}]({idea.get('source_url', '#')})")
        lines.append(f"- **Domain:** {idea['domain']} | **Source:** {idea['source']}")
        lines.append(f"- **Scores:** Pain {int(s['pain']*100)}% | Engagement {int(s['engagement']*100)}% | Buildability {int(s['buildability']*100)}%")
        lines.append(f"- **Overall:** {int(s['overall']*100)}%")
        lines.append(f"- Upvotes: {idea['engagement']['upvotes']} | Comments: {idea['engagement']['comments']}")
        lines.append("")

    if competitors:
        lines.append("## Competitor / Show HN Launches")
        for comp in competitors[:10]:
            lines.append(f"- [{comp['pain_point'][:80]}]({comp.get('source_url', '#')}) — {comp['source']}")
        lines.append("")

    if medium:
        lines.append("## Medium Priority (Watch List)")
        for idea in medium[:10]:
            lines.append(f"- [{idea['pain_point'][:80]}]({idea.get('source_url', '#')}) — {idea['domain']} ({int(idea['scores']['overall']*100)}%)")
        lines.append("")

    lines.append("---")
    lines.append("*Generated by SaaSRadar | http://localhost:5054*")

    report = "\n".join(lines)

    # Save to weekly SaaS ideas folder
    weekly_dir = Path(BASE_DIR).parent / "weekly SaaS ideas"
    weekly_dir.mkdir(exist_ok=True)
    report_file = weekly_dir / f"saas_ideas_{date}.md"
    report_file.write_text(report)

    return jsonify({"status": "ok", "file": str(report_file), "report": report})


if __name__ == "__main__":
    print("\n" + "=" * 50)
    print("  SaaSRadar - Automated Idea Validator")
    print("  Find your next SaaS opportunity")
    print("=" * 50)
    print(f"\n  Open: http://localhost:5054\n")
    app.run(host="0.0.0.0", port=5054, debug=True)
