"""
GitFolio Analyzer - GitHub Profile Analyzer & Scorer
Built by Jaswanthi Boyapati
"""

import os
import time
import json
from datetime import datetime, timezone

import streamlit as st
import requests
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd

try:
    from openai import OpenAI
except ImportError:
    OpenAI = None

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------
GITHUB_TOKEN = os.getenv("GITHUB_TOKEN")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
GITHUB_API = "https://api.github.com"

# ---------------------------------------------------------------------------
# Page config & custom CSS
# ---------------------------------------------------------------------------
st.set_page_config(
    page_title="GitFolio Analyzer",
    page_icon="",
    layout="wide",
    initial_sidebar_state="expanded",
)

CUSTOM_CSS = """
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&family=Fira+Code:wght@400;500;600;700&display=swap" rel="stylesheet">
<style>
    /* ── Base & Typography ─────────────────────────────── */
    .stApp {
        background-color: #0d1117;
        background-image:
            repeating-linear-gradient(0deg, transparent, transparent 49px, rgba(48,54,61,0.15) 49px, rgba(48,54,61,0.15) 50px),
            repeating-linear-gradient(90deg, transparent, transparent 49px, rgba(48,54,61,0.15) 49px, rgba(48,54,61,0.15) 50px);
        color: #c9d1d9;
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
    }
    .stApp header {
        background-color: rgba(1,4,9,0.85) !important;
        backdrop-filter: blur(12px);
        -webkit-backdrop-filter: blur(12px);
    }

    /* ── Sidebar ───────────────────────────────────────── */
    section[data-testid="stSidebar"] {
        background-color: #010409;
        border-right: 1px solid rgba(48,54,61,0.6);
    }
    section[data-testid="stSidebar"] h1,
    section[data-testid="stSidebar"] h2,
    section[data-testid="stSidebar"] h3,
    section[data-testid="stSidebar"] h4 {
        color: #58a6ff !important;
        font-family: 'Inter', sans-serif;
    }

    /* ── Headings ──────────────────────────────────────── */
    h1, h2, h3, h4 {
        color: #58a6ff !important;
        font-family: 'Inter', sans-serif;
        font-weight: 700;
    }

    /* ── App Banner ────────────────────────────────────── */
    .gitfolio-banner {
        text-align: center;
        padding: 48px 20px 32px;
        margin-bottom: 8px;
    }
    .gitfolio-banner h1 {
        font-family: 'Inter', sans-serif;
        font-size: 3.2rem;
        font-weight: 800;
        background: linear-gradient(135deg, #3fb950 0%, #58a6ff 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        text-shadow: 0 0 40px rgba(63,185,80,0.3), 0 0 80px rgba(88,166,255,0.15);
        margin-bottom: 8px;
        letter-spacing: -0.02em;
    }
    .gitfolio-banner .subtitle {
        color: #8b949e;
        font-size: 1.1rem;
        font-weight: 400;
        letter-spacing: 0.01em;
    }

    /* ── Green Accent ──────────────────────────────────── */
    .green-accent {
        color: #3fb950;
        font-weight: 700;
        font-family: 'Fira Code', monospace;
    }

    /* ── Score Card (Circular Style) ───────────────────── */
    .score-card {
        background: rgba(255,255,255,0.03);
        backdrop-filter: blur(10px);
        -webkit-backdrop-filter: blur(10px);
        border: 1px solid rgba(48,54,61,0.8);
        border-radius: 16px;
        padding: 32px 24px;
        text-align: center;
        margin-bottom: 16px;
        transition: all 0.3s ease;
    }
    .score-card:hover {
        border-color: rgba(63,185,80,0.4);
        box-shadow: 0 4px 24px rgba(63,185,80,0.08);
    }
    .score-number {
        display: inline-flex;
        align-items: center;
        justify-content: center;
        width: 120px;
        height: 120px;
        border-radius: 50%;
        font-size: 48px;
        font-weight: 800;
        font-family: 'Fira Code', monospace;
        background: rgba(0,0,0,0.3);
        color: #f0f6fc;
        border: 4px solid;
        border-image: linear-gradient(135deg, #3fb950, #58a6ff) 1;
        border-image-slice: 1;
        /* Fallback for circular border-image (use box-shadow trick) */
        border: none;
        box-shadow: 0 0 0 4px #3fb950, 0 0 20px rgba(63,185,80,0.25);
    }
    .score-number.score-high {
        box-shadow: 0 0 0 4px #3fb950, 0 0 24px rgba(63,185,80,0.3);
        color: #3fb950;
    }
    .score-number.score-mid {
        box-shadow: 0 0 0 4px #d29922, 0 0 24px rgba(210,153,34,0.3);
        color: #d29922;
    }
    .score-number.score-low {
        box-shadow: 0 0 0 4px #f85149, 0 0 24px rgba(248,81,73,0.3);
        color: #f85149;
    }

    /* ── Metric Cards (Glassmorphism) ──────────────────── */
    .metric-card {
        background: rgba(255,255,255,0.03);
        backdrop-filter: blur(10px);
        -webkit-backdrop-filter: blur(10px);
        border: 1px solid rgba(48,54,61,0.8);
        border-radius: 16px;
        padding: 20px;
        text-align: center;
        margin-bottom: 10px;
        transition: all 0.3s ease;
    }
    .metric-card:hover {
        border-color: rgba(88,166,255,0.4);
        transform: translateY(-2px);
        box-shadow: 0 8px 24px rgba(0,0,0,0.3);
    }
    .metric-value {
        font-size: 28px;
        font-weight: 700;
        color: #f0f6fc;
        font-family: 'Fira Code', monospace;
    }
    .metric-label {
        font-size: 13px;
        color: #8b949e;
        margin-top: 4px;
        font-family: 'Inter', sans-serif;
    }

    /* ── Streamlit native metric override ──────────────── */
    div[data-testid="stMetric"] {
        background: rgba(255,255,255,0.03);
        backdrop-filter: blur(10px);
        -webkit-backdrop-filter: blur(10px);
        border: 1px solid rgba(48,54,61,0.8);
        border-radius: 16px;
        padding: 16px;
        transition: all 0.3s ease;
    }
    div[data-testid="stMetric"]:hover {
        border-color: rgba(88,166,255,0.4);
        transform: translateY(-2px);
        box-shadow: 0 8px 24px rgba(0,0,0,0.3);
    }
    div[data-testid="stMetric"] [data-testid="stMetricValue"] {
        font-family: 'Fira Code', monospace;
        color: #f0f6fc;
    }
    div[data-testid="stMetric"] [data-testid="stMetricLabel"] {
        color: #8b949e;
        font-family: 'Inter', sans-serif;
    }

    /* ── Repo Cards ────────────────────────────────────── */
    .repo-card {
        background: rgba(255,255,255,0.03);
        backdrop-filter: blur(10px);
        -webkit-backdrop-filter: blur(10px);
        border: 1px solid rgba(48,54,61,0.8);
        border-left: 3px solid #58a6ff;
        border-radius: 16px;
        padding: 18px 20px;
        margin-bottom: 12px;
        transition: all 0.3s ease;
    }
    .repo-card:hover {
        border-color: rgba(88,166,255,0.5);
        border-left-color: #3fb950;
        transform: translateX(4px);
        box-shadow: 0 4px 20px rgba(0,0,0,0.3);
    }
    .repo-name {
        color: #58a6ff;
        font-weight: 600;
        font-size: 16px;
        font-family: 'Inter', sans-serif;
    }
    .repo-desc {
        color: #8b949e;
        font-size: 13px;
        font-family: 'Inter', sans-serif;
        line-height: 1.5;
    }

    /* ── Suggestion Box ────────────────────────────────── */
    .suggestion-box {
        background: rgba(255,255,255,0.03);
        backdrop-filter: blur(10px);
        -webkit-backdrop-filter: blur(10px);
        border-left: 4px solid #3fb950;
        border: 1px solid rgba(48,54,61,0.8);
        border-left: 4px solid #3fb950;
        border-radius: 12px;
        padding: 18px 20px;
        margin: 12px 0;
        color: #c9d1d9;
        font-family: 'Inter', sans-serif;
        line-height: 1.6;
        transition: all 0.3s ease;
    }
    .suggestion-box:hover {
        border-color: rgba(63,185,80,0.5);
        box-shadow: 0 4px 16px rgba(63,185,80,0.08);
    }

    /* ── Rate Limit Warning ────────────────────────────── */
    .rate-limit-warning {
        background-color: rgba(45,27,0,0.6);
        border: 1px solid #d29922;
        border-radius: 12px;
        padding: 14px 18px;
        color: #d29922;
        font-family: 'Inter', sans-serif;
    }

    /* ── Buttons ───────────────────────────────────────── */
    .stButton > button {
        background: linear-gradient(135deg, #238636 0%, #2ea043 100%);
        color: #ffffff;
        border: none;
        border-radius: 12px;
        font-weight: 600;
        font-family: 'Inter', sans-serif;
        padding: 10px 24px;
        transition: all 0.3s ease;
        box-shadow: 0 2px 8px rgba(35,134,54,0.3);
    }
    .stButton > button:hover {
        filter: brightness(1.1);
        box-shadow: 0 4px 16px rgba(46,160,67,0.4);
        transform: translateY(-1px);
    }
    .stButton > button:active {
        transform: translateY(0);
    }
    .stDownloadButton > button {
        background: linear-gradient(135deg, #238636 0%, #2ea043 100%);
        color: #ffffff;
        border: none;
        border-radius: 12px;
        font-weight: 600;
        font-family: 'Inter', sans-serif;
        transition: all 0.3s ease;
        box-shadow: 0 2px 8px rgba(35,134,54,0.3);
    }
    .stDownloadButton > button:hover {
        filter: brightness(1.1);
        box-shadow: 0 4px 16px rgba(46,160,67,0.4);
        transform: translateY(-1px);
    }

    /* ── Text Input ────────────────────────────────────── */
    .stTextInput > div > div > input {
        background-color: #0d1117;
        border: 1px solid rgba(48,54,61,0.8);
        color: #c9d1d9;
        border-radius: 12px;
        font-family: 'Inter', sans-serif;
        padding: 10px 16px;
        transition: all 0.3s ease;
    }
    .stTextInput > div > div > input:focus {
        border-color: #58a6ff;
        box-shadow: 0 0 0 3px rgba(88,166,255,0.15);
    }

    /* ── Avatar styling ────────────────────────────────── */
    img[style*="max-width"] {
        border-radius: 50%;
        border: 3px solid #3fb950;
        box-shadow: 0 0 20px rgba(63,185,80,0.2);
        transition: all 0.3s ease;
    }
    img[style*="max-width"]:hover {
        box-shadow: 0 0 30px rgba(63,185,80,0.35);
        transform: scale(1.03);
    }

    /* ── Radio buttons ─────────────────────────────────── */
    .stRadio > div {
        font-family: 'Inter', sans-serif;
    }

    /* ── Comparison VS divider ─────────────────────────── */
    div[data-testid="column"]:first-child {
        border-right: 1px solid rgba(48,54,61,0.4);
    }

    /* ── Dataframe styling ─────────────────────────────── */
    .stDataFrame {
        border-radius: 12px;
        overflow: hidden;
    }

    /* ── Scrollbar ─────────────────────────────────────── */
    ::-webkit-scrollbar {
        width: 8px;
        height: 8px;
    }
    ::-webkit-scrollbar-track {
        background: #010409;
    }
    ::-webkit-scrollbar-thumb {
        background: #30363d;
        border-radius: 4px;
    }
    ::-webkit-scrollbar-thumb:hover {
        background: #484f58;
    }

    /* ── Plotly chart containers ────────────────────────── */
    .stPlotlyChart {
        border-radius: 16px;
        overflow: hidden;
    }

    /* ── Spinner ────────────────────────────────────────── */
    .stSpinner > div {
        border-top-color: #3fb950 !important;
    }

    /* ── Divider / hr ──────────────────────────────────── */
    hr {
        border-color: rgba(48,54,61,0.5) !important;
    }
</style>
"""
st.markdown(CUSTOM_CSS, unsafe_allow_html=True)

# ---------------------------------------------------------------------------
# GitHub API helpers
# ---------------------------------------------------------------------------
def _headers():
    h = {"Accept": "application/vnd.github+json"}
    if GITHUB_TOKEN and GITHUB_TOKEN != "optional":
        h["Authorization"] = f"Bearer {GITHUB_TOKEN}"
    return h


def _get(url: str, params: dict | None = None) -> dict | list | None:
    """GET with basic rate-limit handling."""
    try:
        resp = requests.get(url, headers=_headers(), params=params, timeout=15)
        if resp.status_code == 403:
            reset_ts = resp.headers.get("X-RateLimit-Reset")
            if reset_ts:
                wait = max(int(reset_ts) - int(time.time()), 0)
                st.warning(f"GitHub API rate limit hit. Resets in {wait}s. Add a GITHUB_TOKEN in .env for 5000 req/hr.")
            else:
                st.warning("GitHub API rate limit reached. Try again shortly or add a GITHUB_TOKEN.")
            return None
        if resp.status_code == 404:
            return None
        resp.raise_for_status()
        return resp.json()
    except requests.RequestException as exc:
        st.error(f"Request failed: {exc}")
        return None


def fetch_user(username: str) -> dict | None:
    return _get(f"{GITHUB_API}/users/{username}")


def fetch_repos(username: str, per_page: int = 100) -> list:
    """Fetch up to 300 repos (3 pages)."""
    all_repos = []
    for page in range(1, 4):
        data = _get(
            f"{GITHUB_API}/users/{username}/repos",
            params={"per_page": per_page, "page": page, "sort": "updated"},
        )
        if not data:
            break
        all_repos.extend(data)
        if len(data) < per_page:
            break
    return all_repos


def fetch_readme(owner: str, repo: str) -> str | None:
    """Fetch decoded README content (first 5000 chars)."""
    data = _get(f"{GITHUB_API}/repos/{owner}/{repo}/readme")
    if data and "content" in data:
        import base64
        try:
            content = base64.b64decode(data["content"]).decode("utf-8", errors="replace")
            return content[:5000]
        except Exception:
            return None
    return None


# ---------------------------------------------------------------------------
# Analysis helpers
# ---------------------------------------------------------------------------
def compute_languages(repos: list) -> dict:
    lang_counts = {}
    for r in repos:
        lang = r.get("language")
        if lang:
            lang_counts[lang] = lang_counts.get(lang, 0) + 1
    return dict(sorted(lang_counts.items(), key=lambda x: x[1], reverse=True))


def compute_profile_score(user: dict, repos: list, readme_scores: dict) -> tuple[int, dict]:
    """Return (score, breakdown) where score is 0-100."""
    breakdown = {}

    # 1. Repo count (max 20 pts)
    repo_count = user.get("public_repos", 0)
    pts = min(repo_count / 30 * 20, 20)
    breakdown["Repo count"] = round(pts, 1)

    # 2. Total stars (max 20 pts)
    total_stars = sum(r.get("stargazers_count", 0) for r in repos)
    pts = min(total_stars / 100 * 20, 20)
    breakdown["Stars"] = round(pts, 1)

    # 3. Language diversity (max 15 pts)
    langs = compute_languages(repos)
    lang_count = len(langs)
    pts = min(lang_count / 8 * 15, 15)
    breakdown["Language diversity"] = round(pts, 1)

    # 4. README quality (max 15 pts)
    if readme_scores:
        avg_readme = sum(readme_scores.values()) / len(readme_scores)
        pts = avg_readme / 100 * 15
    else:
        pts = 0
    breakdown["README quality"] = round(pts, 1)

    # 5. Bio completeness (max 15 pts)
    pts = 0
    if user.get("bio"):
        pts += 5
    if user.get("blog"):
        pts += 3
    if user.get("company"):
        pts += 2
    if user.get("location"):
        pts += 2
    if user.get("twitter_username"):
        pts += 1.5
    if user.get("email"):
        pts += 1.5
    breakdown["Bio completeness"] = round(min(pts, 15), 1)

    # 6. Recent activity (max 15 pts) - repos updated in last 90 days
    now = datetime.now(timezone.utc)
    recent = 0
    for r in repos:
        pushed = r.get("pushed_at")
        if pushed:
            try:
                pushed_dt = datetime.fromisoformat(pushed.replace("Z", "+00:00"))
                if (now - pushed_dt).days <= 90:
                    recent += 1
            except ValueError:
                pass
    pts = min(recent / 10 * 15, 15)
    breakdown["Recent activity"] = round(pts, 1)

    total = sum(breakdown.values())
    return round(min(total, 100)), breakdown


def score_readme(content: str | None) -> int:
    """0-100 quality score for a README."""
    if content is None:
        return 0
    length = len(content)
    if length < 50:
        return 10
    if length < 200:
        return 30
    if length < 500:
        return 50
    if length < 1500:
        return 70
    if length < 3000:
        return 85
    return 100


def get_ai_suggestions(user: dict, repos: list, score: int, breakdown: dict) -> str | None:
    """Use OpenAI to generate profile improvement suggestions."""
    if not OPENAI_API_KEY or OPENAI_API_KEY == "optional" or OpenAI is None:
        return None
    try:
        client = OpenAI(api_key=OPENAI_API_KEY)
        top_repos = sorted(repos, key=lambda r: r.get("stargazers_count", 0), reverse=True)[:5]
        repo_summary = ", ".join(
            f"{r['name']} ({r.get('language', 'N/A')}, {r.get('stargazers_count', 0)} stars)"
            for r in top_repos
        )
        prompt = (
            f"You are a GitHub profile consultant. Analyze this profile and give 5 concise, "
            f"actionable suggestions to improve it.\n\n"
            f"Username: {user.get('login')}\n"
            f"Bio: {user.get('bio', 'None')}\n"
            f"Public repos: {user.get('public_repos', 0)}\n"
            f"Followers: {user.get('followers', 0)}\n"
            f"Profile score: {score}/100\n"
            f"Score breakdown: {json.dumps(breakdown)}\n"
            f"Top repos: {repo_summary}\n\n"
            f"Give 5 numbered suggestions. Be specific."
        )
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[{"role": "user", "content": prompt}],
            max_tokens=600,
            temperature=0.7,
        )
        return response.choices[0].message.content
    except Exception as exc:
        return f"AI suggestion error: {exc}"


def generate_fallback_suggestions(score: int, breakdown: dict, user: dict, repos: list) -> list[str]:
    """Rule-based suggestions when OpenAI is not available."""
    tips = []
    if breakdown.get("Bio completeness", 0) < 10:
        missing = []
        if not user.get("bio"):
            missing.append("bio")
        if not user.get("blog"):
            missing.append("website/blog link")
        if not user.get("location"):
            missing.append("location")
        if missing:
            tips.append(f"Complete your profile by adding: {', '.join(missing)}.")
    if breakdown.get("README quality", 0) < 10:
        tips.append("Add detailed READMEs to your top repositories with descriptions, setup instructions, and screenshots.")
    if breakdown.get("Stars", 0) < 5:
        tips.append("Boost stars by sharing projects on social media, Reddit, and Hacker News. Add topics/tags to repos for discoverability.")
    if breakdown.get("Language diversity", 0) < 8:
        tips.append("Diversify your skills by creating projects in new languages or contributing to open-source in different ecosystems.")
    if breakdown.get("Recent activity", 0) < 8:
        tips.append("Increase activity by committing regularly. Even small updates, docs, or refactors show consistency.")
    if breakdown.get("Repo count", 0) < 10:
        tips.append("Grow your portfolio with more public repos. Turn side projects, scripts, and learning exercises into repos.")
    total_stars = sum(r.get("stargazers_count", 0) for r in repos)
    if total_stars > 50 and not user.get("bio"):
        tips.append("You have a good star count but no bio. Add a compelling bio to convert visitors into followers.")
    if not tips:
        tips.append("Great profile! Keep contributing, mentoring, and building in public to maintain momentum.")
    return tips[:5]


def generate_report(user: dict, repos: list, score: int, breakdown: dict, languages: dict) -> str:
    """Generate a downloadable text report."""
    lines = [
        "=" * 60,
        "GITFOLIO ANALYZER - PROFILE REPORT",
        "=" * 60,
        f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
        "",
        "PROFILE OVERVIEW",
        "-" * 40,
        f"Username:     {user.get('login', 'N/A')}",
        f"Name:         {user.get('name', 'N/A')}",
        f"Bio:          {user.get('bio', 'N/A')}",
        f"Location:     {user.get('location', 'N/A')}",
        f"Company:      {user.get('company', 'N/A')}",
        f"Blog:         {user.get('blog', 'N/A')}",
        f"Followers:    {user.get('followers', 0)}",
        f"Following:    {user.get('following', 0)}",
        f"Public Repos: {user.get('public_repos', 0)}",
        "",
        "PROFILE SCORE",
        "-" * 40,
        f"Overall Score: {score}/100",
        "",
        "Breakdown:",
    ]
    for k, v in breakdown.items():
        lines.append(f"  {k}: {v}")

    total_stars = sum(r.get("stargazers_count", 0) for r in repos)
    total_forks = sum(r.get("forks_count", 0) for r in repos)
    lines += [
        "",
        "REPOSITORY STATS",
        "-" * 40,
        f"Total Stars:  {total_stars}",
        f"Total Forks:  {total_forks}",
        "",
        "Top Languages:",
    ]
    for lang, count in list(languages.items())[:10]:
        lines.append(f"  {lang}: {count} repos")

    top_repos = sorted(repos, key=lambda r: r.get("stargazers_count", 0), reverse=True)[:10]
    lines += ["", "TOP REPOS BY STARS", "-" * 40]
    for r in top_repos:
        lines.append(f"  {r['name']} - {r.get('stargazers_count', 0)} stars, {r.get('forks_count', 0)} forks")

    lines += ["", "=" * 60, "Report generated by GitFolio Analyzer", "Built by Jaswanthi Boyapati", "=" * 60]
    return "\n".join(lines)


# ---------------------------------------------------------------------------
# UI: Render a single profile analysis
# ---------------------------------------------------------------------------
def render_profile(username: str, col=None):
    """Fetch and render full profile analysis. If col is given, render inside it."""
    ctx = col if col else st

    with ctx:
        with st.spinner(f"Fetching profile for @{username}..."):
            user = fetch_user(username)
        if not user:
            st.error(f"Could not find GitHub user: {username}")
            return

        with st.spinner("Loading repositories..."):
            repos = fetch_repos(username)

        # ---- Profile header ----
        hcol1, hcol2 = st.columns([1, 3])
        with hcol1:
            avatar = user.get("avatar_url", "")
            if avatar:
                st.image(avatar, width=160)
        with hcol2:
            st.markdown(f"### {user.get('name') or username}")
            st.markdown(f"[@{user['login']}]({user.get('html_url', '')})")
            if user.get("bio"):
                st.markdown(f"*{user['bio']}*")
            meta_parts = []
            if user.get("location"):
                meta_parts.append(user["location"])
            if user.get("company"):
                meta_parts.append(user["company"])
            if user.get("blog"):
                meta_parts.append(user["blog"])
            if meta_parts:
                st.markdown(" | ".join(meta_parts))

        # ---- Key metrics ----
        st.markdown("---")
        m1, m2, m3, m4 = st.columns(4)
        total_stars = sum(r.get("stargazers_count", 0) for r in repos)
        total_forks = sum(r.get("forks_count", 0) for r in repos)
        m1.metric("Public Repos", user.get("public_repos", 0))
        m2.metric("Total Stars", total_stars)
        m3.metric("Followers", user.get("followers", 0))
        m4.metric("Following", user.get("following", 0))

        # ---- Languages pie chart ----
        languages = compute_languages(repos)
        if languages:
            st.markdown("#### Top Languages")
            df_lang = pd.DataFrame(
                {"Language": list(languages.keys())[:12], "Repos": list(languages.values())[:12]}
            )
            fig = px.pie(
                df_lang,
                names="Language",
                values="Repos",
                color_discrete_sequence=px.colors.sequential.Emrld,
                hole=0.4,
            )
            fig.update_layout(
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                font_color="#c9d1d9",
                legend_font_color="#8b949e",
                margin=dict(t=20, b=20, l=20, r=20),
                height=360,
            )
            st.plotly_chart(fig, use_container_width=True)

        # ---- Top repos ----
        LANG_COLORS = {
            "Python": "#3572A5", "JavaScript": "#f1e05a", "TypeScript": "#3178c6",
            "Java": "#b07219", "C++": "#f34b7d", "C": "#555555", "C#": "#178600",
            "Go": "#00ADD8", "Rust": "#dea584", "Ruby": "#701516", "PHP": "#4F5D95",
            "Swift": "#F05138", "Kotlin": "#A97BFF", "Dart": "#00B4AB",
            "HTML": "#e34c26", "CSS": "#563d7c", "Shell": "#89e051",
            "Jupyter Notebook": "#DA5B0B", "R": "#198CE7", "Scala": "#c22d40",
        }
        st.markdown("#### Top Repositories")
        top_repos = sorted(repos, key=lambda r: r.get("stargazers_count", 0), reverse=True)[:8]
        for r in top_repos:
            desc = r.get("description") or "No description"
            lang = r.get("language") or "N/A"
            stars = r.get("stargazers_count", 0)
            forks = r.get("forks_count", 0)
            lang_color = LANG_COLORS.get(lang, "#58a6ff")
            st.markdown(
                f'<div class="repo-card" style="border-left-color:{lang_color};">'
                f'<span class="repo-name">{r["name"]}</span> '
                f'<span style="color:{lang_color};font-size:12px;font-family:Fira Code,monospace;">({lang})</span><br>'
                f'<span class="repo-desc">{desc}</span><br>'
                f'<span class="green-accent">{stars} stars</span> &middot; '
                f'<span style="color:#8b949e;font-family:Fira Code,monospace;">{forks} forks</span>'
                f'</div>',
                unsafe_allow_html=True,
            )

        # ---- README quality ----
        st.markdown("#### README Quality Check (Top 5 Repos)")
        readme_scores_map = {}
        check_repos = top_repos[:5]
        for r in check_repos:
            with st.spinner(f"Checking README for {r['name']}..."):
                content = fetch_readme(username, r["name"])
            sc = score_readme(content)
            readme_scores_map[r["name"]] = sc
            if sc == 0:
                badge = "Missing"
                badge_color = "#f85149"
            elif sc < 50:
                badge = "Needs work"
                badge_color = "#d29922"
            elif sc < 80:
                badge = "Good"
                badge_color = "#3fb950"
            else:
                badge = "Excellent"
                badge_color = "#58a6ff"
            st.markdown(
                f'<div class="repo-card">'
                f'<span class="repo-name">{r["name"]}</span> &mdash; '
                f'<span style="color:{badge_color};font-weight:600;">{badge}</span> '
                f'<span style="color:#8b949e;">({sc}/100)</span>'
                f'</div>',
                unsafe_allow_html=True,
            )

        # ---- Profile score ----
        score, breakdown = compute_profile_score(user, repos, readme_scores_map)
        st.markdown("---")
        st.markdown("#### Profile Score")
        score_class = "score-high" if score >= 65 else ("score-mid" if score >= 40 else "score-low")
        st.markdown(
            f'<div class="score-card">'
            f'<div class="score-number {score_class}">{score}</div>'
            f'<div style="color:#8b949e;font-size:14px;margin-top:12px;font-family:Inter,sans-serif;">out of 100</div>'
            f'</div>',
            unsafe_allow_html=True,
        )

        # Breakdown bar chart
        df_breakdown = pd.DataFrame(
            {"Category": list(breakdown.keys()), "Points": list(breakdown.values())}
        )
        max_points = {"Repo count": 20, "Stars": 20, "Language diversity": 15,
                      "README quality": 15, "Bio completeness": 15, "Recent activity": 15}
        df_breakdown["Max"] = df_breakdown["Category"].map(max_points)
        fig2 = go.Figure()
        fig2.add_trace(go.Bar(
            y=df_breakdown["Category"], x=df_breakdown["Max"],
            orientation="h", name="Max", marker_color="#30363d",
        ))
        fig2.add_trace(go.Bar(
            y=df_breakdown["Category"], x=df_breakdown["Points"],
            orientation="h", name="Earned", marker_color="#3fb950",
        ))
        fig2.update_layout(
            barmode="overlay",
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            font_color="#c9d1d9",
            height=280,
            margin=dict(t=10, b=10, l=10, r=10),
            legend=dict(font=dict(color="#8b949e")),
            xaxis=dict(gridcolor="#21262d"),
            yaxis=dict(gridcolor="#21262d"),
        )
        st.plotly_chart(fig2, use_container_width=True)

        # ---- AI Suggestions ----
        st.markdown("#### Suggestions to Improve Your Profile")
        ai_text = get_ai_suggestions(user, repos, score, breakdown)
        if ai_text:
            st.markdown(f'<div class="suggestion-box">{ai_text}</div>', unsafe_allow_html=True)
        else:
            tips = generate_fallback_suggestions(score, breakdown, user, repos)
            for i, tip in enumerate(tips, 1):
                st.markdown(
                    f'<div class="suggestion-box"><strong>{i}.</strong> {tip}</div>',
                    unsafe_allow_html=True,
                )
            if not OPENAI_API_KEY or OPENAI_API_KEY == "optional":
                st.caption("Add an OPENAI_API_KEY in .env for AI-powered personalized suggestions.")

        # ---- Export ----
        report_text = generate_report(user, repos, score, breakdown, languages)
        st.download_button(
            label="Download Profile Report",
            data=report_text,
            file_name=f"gitfolio_{username}_report.txt",
            mime="text/plain",
        )

        return score, breakdown


# ---------------------------------------------------------------------------
# Sidebar
# ---------------------------------------------------------------------------
with st.sidebar:
    st.markdown("## GitFolio Analyzer")
    st.markdown('<p style="color:#8b949e;">Analyze and score any GitHub profile</p>', unsafe_allow_html=True)
    st.markdown("---")

    mode = st.radio("Mode", ["Single Profile", "Compare Profiles"], index=0)

    st.markdown("---")
    st.markdown(
        '<p style="color:#484f58;font-size:12px;">'
        'Built by Jaswanthi Boyapati<br>'
        'GitHub REST API &middot; Streamlit &middot; Plotly'
        '</p>',
        unsafe_allow_html=True,
    )

    # Rate limit info
    rl = _get(f"{GITHUB_API}/rate_limit")
    if rl:
        core = rl.get("resources", {}).get("core", {})
        remaining = core.get("remaining", "?")
        limit = core.get("limit", "?")
        st.markdown(
            f'<p style="color:#484f58;font-size:11px;">API calls remaining: {remaining}/{limit}</p>',
            unsafe_allow_html=True,
        )

# ---------------------------------------------------------------------------
# Main content
# ---------------------------------------------------------------------------
st.markdown(
    '<div class="gitfolio-banner">'
    '<h1>GitFolio Analyzer</h1>'
    '<p class="subtitle">Analyze, score, and improve any GitHub profile</p>'
    '</div>',
    unsafe_allow_html=True,
)

if mode == "Single Profile":
    username = st.text_input("Enter GitHub username", placeholder="e.g. torvalds")
    if username:
        username = username.strip().lstrip("@")
        render_profile(username)

elif mode == "Compare Profiles":
    c1, c2 = st.columns(2)
    with c1:
        user1 = st.text_input("GitHub username 1", placeholder="e.g. torvalds", key="u1")
    with c2:
        user2 = st.text_input("GitHub username 2", placeholder="e.g. gvanrossum", key="u2")

    if user1 and user2:
        user1 = user1.strip().lstrip("@")
        user2 = user2.strip().lstrip("@")
        col_a, col_b = st.columns(2)
        result_a = render_profile(user1, col=col_a)
        result_b = render_profile(user2, col=col_b)

        # Summary comparison
        if result_a and result_b:
            st.markdown("---")
            st.markdown("#### Head-to-Head Comparison")
            score_a, bd_a = result_a
            score_b, bd_b = result_b
            comp_data = {
                "Category": list(bd_a.keys()) + ["TOTAL"],
                user1: list(bd_a.values()) + [score_a],
                user2: list(bd_b.values()) + [score_b],
            }
            df_comp = pd.DataFrame(comp_data)
            st.dataframe(df_comp, use_container_width=True, hide_index=True)

            if score_a > score_b:
                winner = user1
            elif score_b > score_a:
                winner = user2
            else:
                winner = "Tie"
            top_score = max(score_a, score_b)
            if winner == "Tie":
                result_text = "It is a tie!"
            else:
                result_text = f"@{winner} wins with {top_score}/100!"
            st.markdown(
                f'<div class="score-card"><span class="green-accent" style="font-size:24px;">'
                f'{result_text}'
                f'</span></div>',
                unsafe_allow_html=True,
            )
