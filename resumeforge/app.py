"""
ResumeForge - AI-Powered Resume Tailoring Tool
Paste a job description, get a tailored resume analysis and suggestions.

Analyzes keyword matches, identifies gaps, suggests improvements,
and generates tailored bullet points for your experience.

Inspired by sdan's approach of building practical tools that
solve real problems with clean UI.
"""
import json
import re
import hashlib
from datetime import datetime, timezone
from pathlib import Path
from collections import Counter
from flask import Flask, render_template, jsonify, request

BASE_DIR = Path(__file__).parent
DATA_DIR = BASE_DIR / "data"
DATA_DIR.mkdir(exist_ok=True)

app = Flask(
    __name__,
    template_folder=str(BASE_DIR / "templates"),
    static_folder=str(BASE_DIR / "static"),
)

# Your profile - edit this to match your resume
YOUR_PROFILE = {
    "name": "Jaswanthi Boyapati",
    "title": "AI/ML Engineer",
    "education": [
        {"degree": "Master's", "field": "Computer Science / Engineering", "school": "University of Houston"},
        {"degree": "Previous education", "field": "Engineering", "school": "University of Pittsburgh"},
    ],
    "skills": {
        "languages": ["Python", "JavaScript", "TypeScript", "SQL", "HTML/CSS"],
        "ml_ai": [
            "PyTorch", "TensorFlow", "Deep Learning", "CNNs", "RNNs",
            "Transformers", "LLMs", "NLP", "Computer Vision",
            "Machine Learning", "Neural Networks", "Reinforcement Learning",
        ],
        "frameworks": [
            "Flask", "Django", "React", "Node.js", "FastAPI",
            "LangChain", "Google ADK", "Agents",
        ],
        "tools": [
            "Docker", "Kubernetes", "Airflow", "CI/CD",
            "Git", "Linux", "AWS", "GCP", "PostgreSQL",
            "MongoDB", "Redis",
        ],
        "soft": [
            "Problem Solving", "Communication", "Team Collaboration",
            "Research", "Technical Writing",
        ],
    },
    "experience_highlights": [
        "Built AI agent systems using Google ADK",
        "Developed full-stack web applications",
        "Implemented ML pipelines and models",
        "Experience with site monitoring and automation agents",
        "Deep learning fundamentals (CNNs, transformers)",
        "Built autonomous research and intelligence tools",
    ],
}

ANALYSES_FILE = DATA_DIR / "analyses.json"


def load_analyses():
    if ANALYSES_FILE.exists():
        try:
            return json.loads(ANALYSES_FILE.read_text())
        except json.JSONDecodeError:
            pass
    return []


def save_analyses(analyses):
    ANALYSES_FILE.write_text(json.dumps(analyses, indent=2))


def extract_keywords(text: str) -> dict:
    """Extract skills and requirements from job description."""
    text_lower = text.lower()

    # Technical skill patterns
    skill_patterns = {
        "Python": r"\bpython\b",
        "Java": r"\bjava\b(?!script)",
        "JavaScript": r"\bjavascript\b|\bjs\b",
        "TypeScript": r"\btypescript\b|\bts\b",
        "C++": r"\bc\+\+\b",
        "Go": r"\bgolang\b|\bgo\b",
        "Rust": r"\brust\b",
        "SQL": r"\bsql\b",
        "R": r"\br\b(?=\s+programming|\s+language)",
        "PyTorch": r"\bpytorch\b",
        "TensorFlow": r"\btensorflow\b|\btf\b",
        "Keras": r"\bkeras\b",
        "scikit-learn": r"\bscikit.learn\b|\bsklearn\b",
        "NumPy": r"\bnumpy\b",
        "Pandas": r"\bpandas\b",
        "Deep Learning": r"\bdeep.?learning\b",
        "Machine Learning": r"\bmachine.?learning\b|\bml\b",
        "NLP": r"\bnlp\b|\bnatural.?language\b",
        "Computer Vision": r"\bcomputer.?vision\b|\bcv\b",
        "LLM": r"\bllm\b|\blarge.?language\b",
        "Transformers": r"\btransformer\b",
        "Neural Networks": r"\bneural.?network\b",
        "CNN": r"\bcnn\b|\bconvolutional\b",
        "RNN": r"\brnn\b|\brecurrent\b",
        "GAN": r"\bgan\b|\bgenerative.?adversarial\b",
        "Reinforcement Learning": r"\breinforcement.?learning\b|\brl\b",
        "RAG": r"\brag\b|\bretrieval.?augmented\b",
        "Fine-tuning": r"\bfine.?tun\b",
        "Docker": r"\bdocker\b",
        "Kubernetes": r"\bkubernetes\b|\bk8s\b",
        "AWS": r"\baws\b|\bamazon.?web\b",
        "GCP": r"\bgcp\b|\bgoogle.?cloud\b",
        "Azure": r"\bazure\b",
        "React": r"\breact\b",
        "Node.js": r"\bnode\.?js\b|\bnode\b",
        "Flask": r"\bflask\b",
        "Django": r"\bdjango\b",
        "FastAPI": r"\bfastapi\b",
        "Git": r"\bgit\b",
        "CI/CD": r"\bci.?cd\b|\bcontinuous.?integration\b",
        "Airflow": r"\bairflow\b",
        "Spark": r"\bspark\b|\bpyspark\b",
        "PostgreSQL": r"\bpostgres\b|\bpostgresql\b",
        "MongoDB": r"\bmongodb\b|\bmongo\b",
        "Redis": r"\bredis\b",
        "Elasticsearch": r"\belastic\b",
        "REST API": r"\brest\b|\bapi\b",
        "GraphQL": r"\bgraphql\b",
        "Linux": r"\blinux\b|\bunix\b",
        "Agile": r"\bagile\b|\bscrum\b",
        "MLOps": r"\bmlops\b",
        "Data Pipeline": r"\bdata.?pipeline\b|\betl\b",
        "A/B Testing": r"\ba.?b.?test\b",
        "LangChain": r"\blangchain\b",
        "Agents": r"\bagent\b",
        "Embeddings": r"\bembedding\b",
        "Vector Database": r"\bvector.?d[ab]\b|\bpinecone\b|\bchroma\b|\bweaviate\b",
    }

    found_skills = {}
    for skill, pattern in skill_patterns.items():
        matches = re.findall(pattern, text_lower)
        if matches:
            found_skills[skill] = len(matches)

    # Extract experience requirements
    exp_patterns = {
        "years": re.findall(r"(\d+)\+?\s*years?\s*(?:of\s+)?experience", text_lower),
        "degree": re.findall(r"(bachelor|master|phd|doctorate|bs|ms|msc)", text_lower),
    }

    # Extract role type signals
    role_signals = []
    role_patterns = {
        "entry_level": r"entry.?level|junior|new.?grad|0-2.?years",
        "mid_level": r"mid.?level|2-5.?years|3-5.?years",
        "senior": r"senior|5\+.?years|lead|principal|staff",
    }
    for level, pattern in role_patterns.items():
        if re.search(pattern, text_lower):
            role_signals.append(level)

    return {
        "skills": found_skills,
        "experience": exp_patterns,
        "role_signals": role_signals,
    }


def analyze_match(job_keywords: dict) -> dict:
    """Analyze how well your profile matches the job."""
    job_skills = set(job_keywords["skills"].keys())
    your_skills_flat = set()
    for category_skills in YOUR_PROFILE["skills"].values():
        your_skills_flat.update(s.lower() for s in category_skills)

    # Normalize for matching
    job_skills_lower = {s.lower() for s in job_skills}

    matched = job_skills_lower & your_skills_flat
    missing = job_skills_lower - your_skills_flat
    extra = your_skills_flat - job_skills_lower

    # Map back to original casing
    matched_display = [s for s in job_skills if s.lower() in matched]
    missing_display = [s for s in job_skills if s.lower() in missing]

    match_percentage = len(matched) / max(len(job_skills), 1) * 100

    # Category breakdown
    categories = {}
    for cat_name, cat_skills in YOUR_PROFILE["skills"].items():
        cat_lower = {s.lower() for s in cat_skills}
        cat_matched = job_skills_lower & cat_lower
        cat_missing = job_skills_lower - cat_lower
        if cat_matched or any(s.lower() in cat_lower for s in job_skills):
            categories[cat_name] = {
                "matched": [s for s in matched_display if s.lower() in cat_lower],
                "total_in_job": len([s for s in job_skills if s.lower() in cat_lower or s.lower() in cat_matched]),
            }

    return {
        "match_percentage": round(match_percentage),
        "matched_skills": matched_display,
        "missing_skills": missing_display,
        "total_job_skills": len(job_skills),
        "total_matched": len(matched),
        "categories": categories,
    }


def generate_suggestions(job_text: str, match_analysis: dict, job_keywords: dict) -> list:
    """Generate actionable suggestions for tailoring your resume."""
    suggestions = []

    # Skill gap suggestions
    missing = match_analysis["missing_skills"]
    if missing:
        critical_missing = [s for s in missing if job_keywords["skills"].get(s, 0) >= 2]
        if critical_missing:
            suggestions.append({
                "type": "critical_gap",
                "priority": "high",
                "title": "Critical Skill Gaps",
                "detail": f"The job mentions these skills multiple times but they're not on your resume: {', '.join(critical_missing)}",
                "action": "If you have any experience with these, add them. Even coursework or side projects count.",
            })

        nice_to_have = [s for s in missing if s not in (critical_missing if critical_missing else [])]
        if nice_to_have:
            suggestions.append({
                "type": "nice_to_have",
                "priority": "medium",
                "title": "Nice-to-Have Skills",
                "detail": f"Also mentioned: {', '.join(nice_to_have[:8])}",
                "action": "Add these if you have any exposure. Consider learning the top ones.",
            })

    # Match strength suggestions
    pct = match_analysis["match_percentage"]
    if pct >= 70:
        suggestions.append({
            "type": "strong_match",
            "priority": "info",
            "title": f"Strong Match ({pct}%)",
            "detail": "Your profile aligns well with this role. Focus on highlighting your matched skills prominently.",
            "action": "Prioritize these in your resume summary and bullet points.",
        })
    elif pct >= 40:
        suggestions.append({
            "type": "moderate_match",
            "priority": "medium",
            "title": f"Moderate Match ({pct}%)",
            "detail": "Decent overlap but some gaps. Emphasize transferable skills and relevant projects.",
            "action": "Tailor your experience descriptions to use the job's keywords.",
        })
    else:
        suggestions.append({
            "type": "weak_match",
            "priority": "low",
            "title": f"Weak Match ({pct}%)",
            "detail": "Significant skill gaps. Consider if this is the right target or if you can bridge the gaps.",
            "action": "Focus on transferable skills and willingness to learn.",
        })

    # Keyword optimization
    matched = match_analysis["matched_skills"]
    if matched:
        suggestions.append({
            "type": "keyword_optimization",
            "priority": "high",
            "title": "Use These Exact Keywords",
            "detail": f"Make sure your resume uses these exact terms (ATS matching): {', '.join(matched[:10])}",
            "action": "Mirror the job description's phrasing in your bullet points.",
        })

    # Experience level
    role_signals = job_keywords.get("role_signals", [])
    if "senior" in role_signals:
        suggestions.append({
            "type": "experience_level",
            "priority": "medium",
            "title": "Senior-Level Position",
            "detail": "This appears to be a senior role. Emphasize leadership, mentoring, and architectural decisions.",
            "action": "Lead with impact metrics and technical leadership examples.",
        })
    elif "entry_level" in role_signals:
        suggestions.append({
            "type": "experience_level",
            "priority": "info",
            "title": "Entry-Level Friendly",
            "detail": "Good fit for your experience level. Highlight projects, coursework, and eagerness to learn.",
            "action": "Your Masters degree and project portfolio are strong signals.",
        })

    # Tailored bullet point suggestions
    suggestions.append({
        "type": "bullet_points",
        "priority": "high",
        "title": "Tailored Bullet Points",
        "detail": "Reframe your experience using the job's language.",
        "action": generate_bullet_suggestions(matched, missing),
    })

    return suggestions


def generate_bullet_suggestions(matched: list, missing: list) -> str:
    """Generate tailored bullet point suggestions."""
    bullets = []

    if "Machine Learning" in matched or "Deep Learning" in matched:
        bullets.append("Built and deployed ML models using PyTorch/TensorFlow, achieving [X]% improvement in [metric]")
    if "LLM" in matched or "NLP" in matched:
        bullets.append("Developed LLM-powered applications for [use case], handling [X] queries/day")
    if "Agents" in matched or "LangChain" in matched:
        bullets.append("Architected autonomous AI agent systems using Google ADK, automating [process]")
    if "Docker" in matched or "Kubernetes" in matched:
        bullets.append("Containerized ML pipelines with Docker/K8s, reducing deployment time by [X]%")
    if "React" in matched or "JavaScript" in matched:
        bullets.append("Built responsive dashboards and web applications using React/Flask, serving [X] users")
    if "Data Pipeline" in matched or "Airflow" in matched:
        bullets.append("Designed and maintained data pipelines processing [X]GB daily using Airflow/Spark")
    if "AWS" in matched or "GCP" in matched:
        bullets.append("Deployed production ML services on cloud infrastructure (AWS/GCP), achieving [X]% uptime")

    if not bullets:
        bullets.append("Developed full-stack AI/ML applications integrating multiple technologies")
        bullets.append("Implemented automated research and data collection systems")

    return "Suggested bullets:\n- " + "\n- ".join(bullets)


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/analyze", methods=["POST"])
def api_analyze():
    """Analyze a job description against your profile."""
    data = request.json
    job_text = data.get("job_description", "")
    job_title = data.get("job_title", "Untitled Position")
    company = data.get("company", "Unknown Company")

    if not job_text:
        return jsonify({"error": "No job description provided"}), 400

    # Extract keywords
    keywords = extract_keywords(job_text)

    # Analyze match
    match_analysis = analyze_match(keywords)

    # Generate suggestions
    suggestions = generate_suggestions(job_text, match_analysis, keywords)

    analysis = {
        "id": hashlib.md5(job_text[:100].encode()).hexdigest()[:10],
        "job_title": job_title,
        "company": company,
        "analyzed_at": datetime.now(timezone.utc).isoformat(),
        "keywords": keywords,
        "match": match_analysis,
        "suggestions": suggestions,
    }

    # Save
    analyses = load_analyses()
    analyses.insert(0, analysis)
    save_analyses(analyses[:50])

    return jsonify(analysis)


@app.route("/api/analyses")
def api_analyses():
    return jsonify(load_analyses())


@app.route("/api/profile")
def api_profile():
    return jsonify(YOUR_PROFILE)


if __name__ == "__main__":
    print("\n" + "=" * 50)
    print("  ResumeForge - AI Resume Tailoring")
    print("  Paste a job description, get tailored advice")
    print("=" * 50)
    print(f"\n  Open: http://localhost:5056\n")
    app.run(host="0.0.0.0", port=5056, debug=True)
