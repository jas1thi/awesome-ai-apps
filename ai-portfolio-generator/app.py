"""
AI Portfolio Generator
Generates a polished, deployable portfolio website for an AI/ML engineer.
Built with Streamlit + OpenRouter.
"""

import os
import sys
import streamlit as st
import streamlit.components.v1 as components
import json
import re
from openai import OpenAI

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from shared_theme import inject_theme, app_header

# ---------------------------------------------------------------------------
# Page config
# ---------------------------------------------------------------------------
st.set_page_config(
    page_title="AI Portfolio Generator",
    page_icon="🎨",
    layout="wide",
    initial_sidebar_state="expanded",
)

inject_theme()
app_header("AI Portfolio Generator", "Generate a stunning, deployable portfolio website in one click", "creative")

# ---------------------------------------------------------------------------
# Session-state defaults
# ---------------------------------------------------------------------------
DEFAULT_PROFILE = {
    "name": "Jaswanthi Boyapati",
    "title": "AI/ML Engineer",
    "email": "jaswanthi@example.com",
    "linkedin": "https://linkedin.com/in/jaswanthi-boyapati",
    "github": "https://github.com/jaswanthi",
    "education": [
        "MS Data Science, University of Houston",
        "BTech Aeronautical Engineering",
    ],
    "certifications": [
        "AWS Solutions Architect",
        "AWS AI Practitioner (1000/1000)",
    ],
    "skills": [
        "Python", "PyTorch", "TensorFlow", "AWS", "Docker",
        "RAG", "LLM Apps", "Streamlit", "Google ADK", "FastAPI", "SQL",
    ],
    "experience": [
        {"role": "AI Engineer", "company": "Libsys", "period": "2024 - Present",
         "bullets": ["Building AI-powered library management solutions", "Designing RAG pipelines and LLM integrations"]},
        {"role": "AI Research Assistant", "company": "University of Houston", "period": "2023 - 2024",
         "bullets": ["Conducted NLP and computer-vision research", "Published findings on transformer architectures"]},
        {"role": "Software Engineer", "company": "Capgemini", "period": "2021 - 2022",
         "bullets": ["Developed enterprise Java/Python microservices", "Automated CI/CD pipelines for ML models"]},
        {"role": "Software Engineer", "company": "Virtusa", "period": "2019 - 2021",
         "bullets": ["Built REST APIs and data pipelines", "Improved system performance by 40%"]},
    ],
    "projects": [
        {"name": "AutoResearch Hub", "desc": "Autonomous AI research loops for job hunting and learning"},
        {"name": "AI Interview Coach", "desc": "Multi-agent interview simulator for AI/ML roles"},
        {"name": "Company Research Team", "desc": "Multi-agent system for pre-interview company research"},
        {"name": "Resume-Job Matcher", "desc": "AI-powered job fit analysis and resume optimization"},
        {"name": "AGS Website", "desc": "Full-stack website with modern UI"},
        {"name": "Site Status Agent", "desc": "Automated website monitoring agent"},
    ],
}

if "profile" not in st.session_state:
    st.session_state.profile = json.loads(json.dumps(DEFAULT_PROFILE))
if "generated_html" not in st.session_state:
    st.session_state.generated_html = None
if "enhanced" not in st.session_state:
    st.session_state.enhanced = False

# ---------------------------------------------------------------------------
# Sidebar - Settings & API Key
# ---------------------------------------------------------------------------
st.sidebar.title("Settings")
api_key = st.sidebar.text_input("OpenRouter API Key", type="password", help="Your OpenRouter API key (openrouter.ai)")
template = st.sidebar.selectbox("Portfolio Template", ["Minimal Dark", "Gradient Modern", "Academic Professional"])

# ---------------------------------------------------------------------------
# Helper: AI Enhancement via OpenRouter
# ---------------------------------------------------------------------------
def enhance_with_ai(profile: dict, api_key: str) -> dict:
    """Use AI to rewrite project descriptions and generate About Me."""
    client = OpenAI(api_key=api_key, base_url="https://openrouter.ai/api/v1")

    projects_text = "\n".join(f"- {p['name']}: {p['desc']}" for p in profile["projects"])
    skills_text = ", ".join(profile["skills"])
    exp_text = "\n".join(f"- {e['role']} at {e['company']}" for e in profile["experience"])

    prompt = f"""You are a professional portfolio copywriter for tech professionals.

Given this AI/ML engineer's info, produce JSON with exactly these keys:
- "about": A compelling 3-4 sentence professional summary / About Me paragraph. First person.
- "tagline": A single punchy tagline (under 12 words).
- "projects": A list of objects with "name" and "desc" where each desc is rewritten to be more impactful (1-2 sentences each, highlight tech and outcomes).

Engineer info:
Name: {profile['name']}
Title: {profile['title']}
Skills: {skills_text}
Experience:
{exp_text}
Projects:
{projects_text}

Return ONLY valid JSON, no markdown fences."""

    resp = client.chat.completions.create(
        model="anthropic/claude-sonnet-4.6",
        messages=[{"role": "user", "content": prompt}],
        temperature=0.7,
        max_tokens=1000,
    )
    raw = resp.choices[0].message.content.strip()
    # Strip markdown fences if present
    raw = re.sub(r"^```(?:json)?\s*", "", raw)
    raw = re.sub(r"\s*```$", "", raw)
    return json.loads(raw)


# ---------------------------------------------------------------------------
# HTML Generation
# ---------------------------------------------------------------------------

def _css_minimal_dark() -> str:
    return """
    :root{--bg:#0d1117;--surface:#161b22;--border:#30363d;--text:#e6edf3;--muted:#8b949e;--accent:#58a6ff;--accent2:#1f6feb;--gradient:linear-gradient(135deg,#58a6ff,#1f6feb)}
    *{margin:0;padding:0;box-sizing:border-box}
    html{scroll-behavior:smooth;font-size:16px}
    body{background:var(--bg);color:var(--text);font-family:'Segoe UI',system-ui,-apple-system,sans-serif;line-height:1.6}
    a{color:var(--accent);text-decoration:none}
    a:hover{text-decoration:underline}
    .container{max-width:1100px;margin:0 auto;padding:0 24px}
    nav{position:fixed;top:0;left:0;right:0;z-index:100;background:rgba(13,17,23,.85);backdrop-filter:blur(12px);border-bottom:1px solid var(--border);padding:14px 0}
    nav .inner{display:flex;justify-content:space-between;align-items:center;max-width:1100px;margin:0 auto;padding:0 24px}
    nav .logo{font-weight:700;font-size:1.1rem;background:var(--gradient);-webkit-background-clip:text;-webkit-text-fill-color:transparent}
    nav .links a{margin-left:24px;color:var(--muted);font-size:.9rem;transition:color .2s}
    nav .links a:hover{color:var(--accent);text-decoration:none}
    .hero{min-height:100vh;display:flex;flex-direction:column;justify-content:center;align-items:center;text-align:center;padding:120px 24px 80px}
    .hero h1{font-size:3.2rem;font-weight:800;margin-bottom:12px;background:var(--gradient);-webkit-background-clip:text;-webkit-text-fill-color:transparent}
    .hero .tagline{font-size:1.35rem;color:var(--muted);margin-bottom:32px;max-width:600px}
    .hero .cta{display:inline-block;padding:12px 32px;border-radius:8px;background:var(--accent2);color:#fff;font-weight:600;transition:transform .2s,box-shadow .2s}
    .hero .cta:hover{transform:translateY(-2px);box-shadow:0 4px 20px rgba(31,111,235,.4);text-decoration:none}
    section{padding:80px 0}
    section .sec-title{font-size:1.8rem;font-weight:700;margin-bottom:40px;text-align:center;position:relative}
    section .sec-title::after{content:'';display:block;width:60px;height:3px;background:var(--gradient);margin:12px auto 0;border-radius:2px}
    .about-text{max-width:740px;margin:0 auto;text-align:center;font-size:1.05rem;color:var(--muted);line-height:1.8}
    .skills-grid{display:flex;flex-wrap:wrap;justify-content:center;gap:12px}
    .skill-tag{padding:8px 20px;border-radius:20px;background:var(--surface);border:1px solid var(--border);font-size:.9rem;transition:border-color .2s,transform .2s}
    .skill-tag:hover{border-color:var(--accent);transform:translateY(-2px)}
    .timeline{position:relative;max-width:740px;margin:0 auto}
    .timeline::before{content:'';position:absolute;left:0;top:0;bottom:0;width:2px;background:var(--border)}
    .tl-item{position:relative;padding:0 0 40px 36px}
    .tl-item::before{content:'';position:absolute;left:-5px;top:6px;width:12px;height:12px;border-radius:50%;background:var(--accent);border:2px solid var(--bg)}
    .tl-item h3{font-size:1.1rem;font-weight:600}
    .tl-item .meta{font-size:.85rem;color:var(--accent);margin-bottom:6px}
    .tl-item ul{margin-top:6px;padding-left:18px;color:var(--muted);font-size:.95rem}
    .projects-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(320px,1fr));gap:20px}
    .proj-card{background:var(--surface);border:1px solid var(--border);border-radius:12px;padding:28px;transition:border-color .25s,transform .25s}
    .proj-card:hover{border-color:var(--accent);transform:translateY(-4px)}
    .proj-card h3{font-size:1.1rem;margin-bottom:8px}
    .proj-card p{color:var(--muted);font-size:.93rem}
    .cert-list{max-width:600px;margin:0 auto;list-style:none}
    .cert-list li{padding:14px 20px;border-left:3px solid var(--accent);margin-bottom:12px;background:var(--surface);border-radius:0 8px 8px 0;font-size:.95rem}
    .edu-list{max-width:600px;margin:0 auto;list-style:none}
    .edu-list li{padding:14px 20px;border-left:3px solid var(--accent2);margin-bottom:12px;background:var(--surface);border-radius:0 8px 8px 0;font-size:.95rem}
    .contact{text-align:center}
    .contact p{color:var(--muted);margin-bottom:20px}
    .contact .links-row a{margin:0 14px;font-size:1rem}
    footer{text-align:center;padding:40px 0;color:var(--muted);font-size:.8rem;border-top:1px solid var(--border)}
    @media(max-width:640px){.hero h1{font-size:2.2rem}.hero .tagline{font-size:1.05rem}.projects-grid{grid-template-columns:1fr}nav .links a{margin-left:14px;font-size:.8rem}}
    """

def _css_gradient_modern() -> str:
    return """
    :root{--bg:#0f0c29;--surface:rgba(255,255,255,.06);--border:rgba(255,255,255,.1);--text:#f0f0f0;--muted:#b0b0c0;--accent:#f857a6;--accent2:#ff5858;--gradient:linear-gradient(135deg,#667eea,#764ba2,#f857a6)}
    *{margin:0;padding:0;box-sizing:border-box}
    html{scroll-behavior:smooth;font-size:16px}
    body{background:linear-gradient(160deg,#0f0c29,#302b63,#24243e);color:var(--text);font-family:'Segoe UI',system-ui,-apple-system,sans-serif;line-height:1.6;min-height:100vh}
    a{color:var(--accent);text-decoration:none}
    a:hover{text-decoration:underline}
    .container{max-width:1100px;margin:0 auto;padding:0 24px}
    nav{position:fixed;top:0;left:0;right:0;z-index:100;background:rgba(15,12,41,.8);backdrop-filter:blur(14px);border-bottom:1px solid var(--border);padding:14px 0}
    nav .inner{display:flex;justify-content:space-between;align-items:center;max-width:1100px;margin:0 auto;padding:0 24px}
    nav .logo{font-weight:700;font-size:1.1rem;background:var(--gradient);-webkit-background-clip:text;-webkit-text-fill-color:transparent}
    nav .links a{margin-left:24px;color:var(--muted);font-size:.9rem;transition:color .2s}
    nav .links a:hover{color:var(--accent);text-decoration:none}
    .hero{min-height:100vh;display:flex;flex-direction:column;justify-content:center;align-items:center;text-align:center;padding:120px 24px 80px;position:relative;overflow:hidden}
    .hero::before{content:'';position:absolute;width:500px;height:500px;background:radial-gradient(circle,rgba(248,87,166,.15),transparent 70%);top:-100px;right:-100px;border-radius:50%}
    .hero::after{content:'';position:absolute;width:400px;height:400px;background:radial-gradient(circle,rgba(102,126,234,.15),transparent 70%);bottom:-50px;left:-50px;border-radius:50%}
    .hero h1{font-size:3.4rem;font-weight:800;margin-bottom:12px;background:var(--gradient);-webkit-background-clip:text;-webkit-text-fill-color:transparent;position:relative;z-index:1}
    .hero .tagline{font-size:1.35rem;color:var(--muted);margin-bottom:32px;max-width:600px;position:relative;z-index:1}
    .hero .cta{display:inline-block;padding:12px 32px;border-radius:30px;background:linear-gradient(135deg,#f857a6,#ff5858);color:#fff;font-weight:600;transition:transform .2s,box-shadow .2s;position:relative;z-index:1}
    .hero .cta:hover{transform:translateY(-2px);box-shadow:0 6px 30px rgba(248,87,166,.35);text-decoration:none}
    section{padding:80px 0}
    section .sec-title{font-size:1.8rem;font-weight:700;margin-bottom:40px;text-align:center;position:relative}
    section .sec-title::after{content:'';display:block;width:60px;height:3px;background:var(--gradient);margin:12px auto 0;border-radius:2px}
    .about-text{max-width:740px;margin:0 auto;text-align:center;font-size:1.05rem;color:var(--muted);line-height:1.8}
    .skills-grid{display:flex;flex-wrap:wrap;justify-content:center;gap:12px}
    .skill-tag{padding:8px 20px;border-radius:20px;background:var(--surface);border:1px solid var(--border);font-size:.9rem;transition:border-color .2s,transform .2s,background .2s}
    .skill-tag:hover{border-color:var(--accent);transform:translateY(-2px);background:rgba(248,87,166,.1)}
    .timeline{position:relative;max-width:740px;margin:0 auto}
    .timeline::before{content:'';position:absolute;left:0;top:0;bottom:0;width:2px;background:linear-gradient(to bottom,var(--accent),var(--accent2))}
    .tl-item{position:relative;padding:0 0 40px 36px}
    .tl-item::before{content:'';position:absolute;left:-5px;top:6px;width:12px;height:12px;border-radius:50%;background:var(--accent);border:2px solid var(--bg);box-shadow:0 0 10px rgba(248,87,166,.4)}
    .tl-item h3{font-size:1.1rem;font-weight:600}
    .tl-item .meta{font-size:.85rem;color:var(--accent);margin-bottom:6px}
    .tl-item ul{margin-top:6px;padding-left:18px;color:var(--muted);font-size:.95rem}
    .projects-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(320px,1fr));gap:20px}
    .proj-card{background:var(--surface);border:1px solid var(--border);border-radius:16px;padding:28px;transition:border-color .25s,transform .25s,box-shadow .25s}
    .proj-card:hover{border-color:var(--accent);transform:translateY(-4px);box-shadow:0 8px 30px rgba(248,87,166,.12)}
    .proj-card h3{font-size:1.1rem;margin-bottom:8px;background:var(--gradient);-webkit-background-clip:text;-webkit-text-fill-color:transparent}
    .proj-card p{color:var(--muted);font-size:.93rem}
    .cert-list{max-width:600px;margin:0 auto;list-style:none}
    .cert-list li{padding:14px 20px;border-left:3px solid var(--accent);margin-bottom:12px;background:var(--surface);border-radius:0 8px 8px 0;font-size:.95rem}
    .edu-list{max-width:600px;margin:0 auto;list-style:none}
    .edu-list li{padding:14px 20px;border-left:3px solid var(--accent2);margin-bottom:12px;background:var(--surface);border-radius:0 8px 8px 0;font-size:.95rem}
    .contact{text-align:center}
    .contact p{color:var(--muted);margin-bottom:20px}
    .contact .links-row a{margin:0 14px;font-size:1rem}
    footer{text-align:center;padding:40px 0;color:var(--muted);font-size:.8rem;border-top:1px solid var(--border)}
    @media(max-width:640px){.hero h1{font-size:2.2rem}.hero .tagline{font-size:1.05rem}.projects-grid{grid-template-columns:1fr}nav .links a{margin-left:14px;font-size:.8rem}}
    """

def _css_academic() -> str:
    return """
    :root{--bg:#fafbfc;--surface:#ffffff;--border:#e1e4e8;--text:#24292e;--muted:#586069;--accent:#0366d6;--accent2:#005cc5;--gradient:linear-gradient(135deg,#0366d6,#005cc5)}
    *{margin:0;padding:0;box-sizing:border-box}
    html{scroll-behavior:smooth;font-size:16px}
    body{background:var(--bg);color:var(--text);font-family:'Georgia','Times New Roman',serif;line-height:1.7}
    h1,h2,h3,nav{font-family:'Segoe UI',system-ui,-apple-system,sans-serif}
    a{color:var(--accent);text-decoration:none}
    a:hover{text-decoration:underline}
    .container{max-width:1000px;margin:0 auto;padding:0 24px}
    nav{position:fixed;top:0;left:0;right:0;z-index:100;background:rgba(250,251,252,.92);backdrop-filter:blur(12px);border-bottom:1px solid var(--border);padding:14px 0}
    nav .inner{display:flex;justify-content:space-between;align-items:center;max-width:1000px;margin:0 auto;padding:0 24px}
    nav .logo{font-weight:700;font-size:1.1rem;color:var(--accent)}
    nav .links a{margin-left:24px;color:var(--muted);font-size:.9rem;transition:color .2s}
    nav .links a:hover{color:var(--accent);text-decoration:none}
    .hero{min-height:100vh;display:flex;flex-direction:column;justify-content:center;align-items:center;text-align:center;padding:120px 24px 80px}
    .hero h1{font-size:3rem;font-weight:800;margin-bottom:12px;color:var(--text)}
    .hero .tagline{font-size:1.25rem;color:var(--muted);margin-bottom:32px;max-width:600px;font-style:italic}
    .hero .cta{display:inline-block;padding:12px 32px;border-radius:6px;background:var(--accent);color:#fff;font-weight:600;font-family:'Segoe UI',sans-serif;transition:transform .2s,box-shadow .2s}
    .hero .cta:hover{transform:translateY(-2px);box-shadow:0 4px 16px rgba(3,102,214,.3);text-decoration:none}
    section{padding:80px 0}
    section .sec-title{font-size:1.7rem;font-weight:700;margin-bottom:40px;text-align:center;position:relative;font-family:'Segoe UI',sans-serif}
    section .sec-title::after{content:'';display:block;width:60px;height:2px;background:var(--accent);margin:12px auto 0}
    .about-text{max-width:700px;margin:0 auto;text-align:center;font-size:1.05rem;color:var(--muted);line-height:1.9}
    .skills-grid{display:flex;flex-wrap:wrap;justify-content:center;gap:10px}
    .skill-tag{padding:7px 18px;border-radius:4px;background:var(--surface);border:1px solid var(--border);font-size:.88rem;font-family:'Segoe UI',sans-serif;transition:border-color .2s,transform .2s}
    .skill-tag:hover{border-color:var(--accent);transform:translateY(-1px)}
    .timeline{position:relative;max-width:700px;margin:0 auto}
    .timeline::before{content:'';position:absolute;left:0;top:0;bottom:0;width:2px;background:var(--border)}
    .tl-item{position:relative;padding:0 0 36px 36px}
    .tl-item::before{content:'';position:absolute;left:-5px;top:6px;width:12px;height:12px;border-radius:50%;background:var(--accent);border:2px solid var(--bg)}
    .tl-item h3{font-size:1.05rem;font-weight:600;font-family:'Segoe UI',sans-serif}
    .tl-item .meta{font-size:.85rem;color:var(--accent);margin-bottom:6px;font-family:'Segoe UI',sans-serif}
    .tl-item ul{margin-top:6px;padding-left:18px;color:var(--muted);font-size:.95rem}
    .projects-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(300px,1fr));gap:20px}
    .proj-card{background:var(--surface);border:1px solid var(--border);border-radius:8px;padding:26px;transition:border-color .25s,transform .25s,box-shadow .25s}
    .proj-card:hover{border-color:var(--accent);transform:translateY(-3px);box-shadow:0 4px 16px rgba(0,0,0,.06)}
    .proj-card h3{font-size:1.05rem;margin-bottom:8px;font-family:'Segoe UI',sans-serif;color:var(--accent)}
    .proj-card p{color:var(--muted);font-size:.93rem}
    .cert-list{max-width:600px;margin:0 auto;list-style:none}
    .cert-list li{padding:14px 20px;border-left:3px solid var(--accent);margin-bottom:12px;background:var(--surface);border-radius:0 6px 6px 0;font-size:.95rem;font-family:'Segoe UI',sans-serif}
    .edu-list{max-width:600px;margin:0 auto;list-style:none}
    .edu-list li{padding:14px 20px;border-left:3px solid var(--accent2);margin-bottom:12px;background:var(--surface);border-radius:0 6px 6px 0;font-size:.95rem;font-family:'Segoe UI',sans-serif}
    .contact{text-align:center}
    .contact p{color:var(--muted);margin-bottom:20px}
    .contact .links-row a{margin:0 14px;font-size:1rem}
    footer{text-align:center;padding:40px 0;color:var(--muted);font-size:.8rem;border-top:1px solid var(--border);font-family:'Segoe UI',sans-serif}
    @media(max-width:640px){.hero h1{font-size:2.1rem}.hero .tagline{font-size:1.05rem}.projects-grid{grid-template-columns:1fr}nav .links a{margin-left:14px;font-size:.8rem}}
    """


def _escape(text: str) -> str:
    """HTML-escape user text."""
    return text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;")


def generate_html(profile: dict, template: str, about_text: str, tagline: str) -> str:
    css_map = {
        "Minimal Dark": _css_minimal_dark,
        "Gradient Modern": _css_gradient_modern,
        "Academic Professional": _css_academic,
    }
    css = css_map[template]()
    name = _escape(profile["name"])
    title = _escape(profile["title"])
    tagline_esc = _escape(tagline)
    about_esc = _escape(about_text)
    email = _escape(profile.get("email", ""))
    linkedin = _escape(profile.get("linkedin", ""))
    github = _escape(profile.get("github", ""))

    # Skills
    skills_html = "\n".join(f'        <span class="skill-tag">{_escape(s)}</span>' for s in profile["skills"])

    # Experience timeline
    tl_items = ""
    for exp in profile["experience"]:
        bullets = "\n".join(f"            <li>{_escape(b)}</li>" for b in exp.get("bullets", []))
        tl_items += f"""
        <div class="tl-item">
          <div class="meta">{_escape(exp['period'])}</div>
          <h3>{_escape(exp['role'])} &mdash; {_escape(exp['company'])}</h3>
          <ul>
{bullets}
          </ul>
        </div>"""

    # Projects grid
    proj_cards = ""
    for p in profile["projects"]:
        proj_cards += f"""
        <div class="proj-card">
          <h3>{_escape(p['name'])}</h3>
          <p>{_escape(p['desc'])}</p>
        </div>"""

    # Certifications
    cert_items = "\n".join(f'        <li>{_escape(c)}</li>' for c in profile.get("certifications", []))

    # Education
    edu_items = "\n".join(f'        <li>{_escape(e)}</li>' for e in profile.get("education", []))

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{name} | {title}</title>
  <style>{css}
  </style>
</head>
<body>

  <!-- Navigation -->
  <nav>
    <div class="inner">
      <div class="logo">{name}</div>
      <div class="links">
        <a href="#about">About</a>
        <a href="#skills">Skills</a>
        <a href="#experience">Experience</a>
        <a href="#projects">Projects</a>
        <a href="#contact">Contact</a>
      </div>
    </div>
  </nav>

  <!-- Hero -->
  <section class="hero" id="hero">
    <h1>{name}</h1>
    <p class="tagline">{tagline_esc}</p>
    <a class="cta" href="#projects">View My Work</a>
  </section>

  <!-- About -->
  <section id="about">
    <div class="container">
      <h2 class="sec-title">About Me</h2>
      <p class="about-text">{about_esc}</p>
    </div>
  </section>

  <!-- Skills -->
  <section id="skills">
    <div class="container">
      <h2 class="sec-title">Skills &amp; Technologies</h2>
      <div class="skills-grid">
{skills_html}
      </div>
    </div>
  </section>

  <!-- Experience -->
  <section id="experience">
    <div class="container">
      <h2 class="sec-title">Experience</h2>
      <div class="timeline">
{tl_items}
      </div>
    </div>
  </section>

  <!-- Projects -->
  <section id="projects">
    <div class="container">
      <h2 class="sec-title">Projects</h2>
      <div class="projects-grid">
{proj_cards}
      </div>
    </div>
  </section>

  <!-- Certifications -->
  <section id="certifications">
    <div class="container">
      <h2 class="sec-title">Certifications</h2>
      <ul class="cert-list">
{cert_items}
      </ul>
    </div>
  </section>

  <!-- Education -->
  <section id="education">
    <div class="container">
      <h2 class="sec-title">Education</h2>
      <ul class="edu-list">
{edu_items}
      </ul>
    </div>
  </section>

  <!-- Contact -->
  <section id="contact">
    <div class="container contact">
      <h2 class="sec-title">Get In Touch</h2>
      <p>I'm always open to discussing new opportunities, AI projects, or collaborations.</p>
      <div class="links-row">
        {"<a href='mailto:" + email + "'>Email</a>" if email else ""}
        {"<a href='" + linkedin + "' target='_blank'>LinkedIn</a>" if linkedin else ""}
        {"<a href='" + github + "' target='_blank'>GitHub</a>" if github else ""}
      </div>
    </div>
  </section>

  <footer>
    <div class="container">
      <p>&copy; 2026 {name}. Built with AI Portfolio Generator.</p>
    </div>
  </footer>

</body>
</html>"""
    return html


# ===========================================================================
# MAIN UI
# ===========================================================================
# Main content area (header is rendered by shared_theme at the top)
st.markdown("Edit your info below, pick a template, and export.")

tab_edit, tab_preview, tab_export = st.tabs(["Profile Editor", "Live Preview", "Export"])

# ---------------------------------------------------------------------------
# TAB 1 - Profile Editor
# ---------------------------------------------------------------------------
with tab_edit:
    p = st.session_state.profile

    col1, col2 = st.columns(2)
    with col1:
        p["name"] = st.text_input("Full Name", value=p["name"])
        p["title"] = st.text_input("Professional Title", value=p["title"])
        p["email"] = st.text_input("Email", value=p.get("email", ""))
    with col2:
        p["linkedin"] = st.text_input("LinkedIn URL", value=p.get("linkedin", ""))
        p["github"] = st.text_input("GitHub URL", value=p.get("github", ""))

    st.subheader("Education")
    edu_text = st.text_area("Education (one per line)", value="\n".join(p["education"]), height=80)
    p["education"] = [line.strip() for line in edu_text.split("\n") if line.strip()]

    st.subheader("Certifications")
    cert_text = st.text_area("Certifications (one per line)", value="\n".join(p["certifications"]), height=80)
    p["certifications"] = [line.strip() for line in cert_text.split("\n") if line.strip()]

    st.subheader("Skills")
    skills_text = st.text_area("Skills (comma-separated)", value=", ".join(p["skills"]), height=60)
    p["skills"] = [s.strip() for s in skills_text.split(",") if s.strip()]

    st.subheader("Experience")
    for i, exp in enumerate(p["experience"]):
        with st.expander(f"{exp['role']} at {exp['company']}", expanded=False):
            exp["role"] = st.text_input("Role", value=exp["role"], key=f"role_{i}")
            exp["company"] = st.text_input("Company", value=exp["company"], key=f"comp_{i}")
            exp["period"] = st.text_input("Period", value=exp["period"], key=f"per_{i}")
            bullets_str = st.text_area("Bullets (one per line)", value="\n".join(exp.get("bullets", [])), key=f"bul_{i}", height=80)
            exp["bullets"] = [b.strip() for b in bullets_str.split("\n") if b.strip()]

    if st.button("+ Add Experience"):
        p["experience"].append({"role": "Role", "company": "Company", "period": "Year - Year", "bullets": ["Description"]})
        st.rerun()

    st.subheader("Projects")
    for i, proj in enumerate(p["projects"]):
        c1, c2, c3 = st.columns([3, 7, 1])
        with c1:
            proj["name"] = st.text_input("Name", value=proj["name"], key=f"pname_{i}", label_visibility="collapsed")
        with c2:
            proj["desc"] = st.text_input("Description", value=proj["desc"], key=f"pdesc_{i}", label_visibility="collapsed")
        with c3:
            if st.button("X", key=f"pdel_{i}"):
                p["projects"].pop(i)
                st.rerun()

    if st.button("+ Add Project"):
        p["projects"].append({"name": "New Project", "desc": "Project description"})
        st.rerun()

    st.divider()

    # AI Enhancement button
    st.subheader("AI Enhancement (Optional)")
    st.caption("Uses AI to rewrite project descriptions and generate a compelling About Me section.")
    if st.button("Enhance with AI", type="primary", disabled=not api_key):
        if not api_key:
            st.error("Please enter your OpenRouter API key in the sidebar.")
        else:
            with st.spinner("Enhancing your portfolio with AI..."):
                try:
                    result = enhance_with_ai(p, api_key)
                    st.session_state.enhanced_about = result.get("about", "")
                    st.session_state.enhanced_tagline = result.get("tagline", p["title"])
                    # Update project descriptions
                    enhanced_projects = {ep["name"]: ep["desc"] for ep in result.get("projects", [])}
                    for proj in p["projects"]:
                        if proj["name"] in enhanced_projects:
                            proj["desc"] = enhanced_projects[proj["name"]]
                    st.session_state.enhanced = True
                    st.success("Portfolio enhanced! Switch to Live Preview to see the result.")
                except Exception as e:
                    st.error(f"Enhancement failed: {e}")

    if not api_key:
        st.info("Enter your OpenRouter API key in the sidebar to enable AI enhancement. You can still generate without it.")

# ---------------------------------------------------------------------------
# Defaults for non-enhanced mode
# ---------------------------------------------------------------------------
def _default_about(profile):
    return (
        f"I'm {profile['name']}, an {profile['title']} with expertise in "
        f"{', '.join(profile['skills'][:5])} and more. "
        f"With experience at {', '.join(e['company'] for e in profile['experience'])}, "
        f"I build intelligent systems that solve real-world problems. "
        f"I hold a {profile['education'][0]} and am passionate about pushing the boundaries of AI."
    )

def _default_tagline(profile):
    return f"{profile['title']} | Building intelligent systems that matter"

# ---------------------------------------------------------------------------
# TAB 2 - Live Preview
# ---------------------------------------------------------------------------
with tab_preview:
    p = st.session_state.profile
    about = st.session_state.get("enhanced_about", _default_about(p))
    tagline = st.session_state.get("enhanced_tagline", _default_tagline(p))

    if st.button("Generate / Refresh Preview", type="primary"):
        st.session_state.generated_html = generate_html(p, template, about, tagline)

    if st.session_state.generated_html:
        st.success(f"Preview generated with **{template}** template.")
        components.html(st.session_state.generated_html, height=800, scrolling=True)
    else:
        st.info("Click **Generate / Refresh Preview** to see your portfolio.")

# ---------------------------------------------------------------------------
# TAB 3 - Export
# ---------------------------------------------------------------------------
with tab_export:
    p = st.session_state.profile
    about = st.session_state.get("enhanced_about", _default_about(p))
    tagline = st.session_state.get("enhanced_tagline", _default_tagline(p))

    st.markdown("### Download your portfolio as a single HTML file")
    st.markdown("The file is fully self-contained (all CSS inline) and can be deployed to any static host: GitHub Pages, Netlify, Vercel, S3, etc.")

    export_template = st.selectbox("Export Template", ["Minimal Dark", "Gradient Modern", "Academic Professional"], key="export_tpl")

    if st.button("Build HTML for Download", type="primary"):
        st.session_state.export_html = generate_html(p, export_template, about, tagline)
        st.success("HTML built! Click the download button below.")

    if st.session_state.get("export_html"):
        safe_name = p["name"].lower().replace(" ", "-")
        st.download_button(
            label="Download portfolio.html",
            data=st.session_state.export_html,
            file_name=f"{safe_name}-portfolio.html",
            mime="text/html",
        )
