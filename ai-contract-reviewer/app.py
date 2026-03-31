"""
AI Contract Reviewer - Legal Document Analysis & Risk Assessment
Built by Jaswanthi Boyapati | AI Engineer | MS Data Science

Upload contracts (PDF/TXT). AI analyzes clauses, flags risks,
suggests edits, and generates a risk assessment report.
"""

import streamlit as st
import anthropic
import os
import json
import time
from datetime import datetime
from pathlib import Path
import fitz  # PyMuPDF

# --- Config ---
REVIEWS_DIR = Path("contract_reviews")
REVIEWS_DIR.mkdir(exist_ok=True)

st.set_page_config(
    page_title="AI Contract Reviewer",
    page_icon="📋",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --- Styling ---
st.markdown("""
<style>
    .main-header { font-size: 2.2rem; font-weight: 700; }
    .sub-header { font-size: 1.1rem; color: #666; margin-top: -10px; }
    .risk-high { background: #f8d7da; border-left: 4px solid #dc3545; padding: 0.8rem 1rem; margin: 0.5rem 0; border-radius: 0 8px 8px 0; }
    .risk-medium { background: #fff3cd; border-left: 4px solid #ffc107; padding: 0.8rem 1rem; margin: 0.5rem 0; border-radius: 0 8px 8px 0; }
    .risk-low { background: #d4edda; border-left: 4px solid #28a745; padding: 0.8rem 1rem; margin: 0.5rem 0; border-radius: 0 8px 8px 0; }
    .score-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 1.5rem; border-radius: 12px; color: white; text-align: center;
    }
    .score-value { font-size: 2.5rem; font-weight: 700; }
    .score-label { font-size: 0.9rem; opacity: 0.9; }
    .clause-box { background: #f8f9fa; border: 1px solid #dee2e6; padding: 0.8rem; border-radius: 8px; margin: 0.4rem 0; }
    .suggestion { background: #e8f4f8; border-left: 3px solid #17a2b8; padding: 0.5rem 0.8rem; margin: 0.3rem 0; border-radius: 0 6px 6px 0; }
</style>
""", unsafe_allow_html=True)

SAMPLE_CONTRACT = """INDEPENDENT CONTRACTOR AGREEMENT

This Independent Contractor Agreement ("Agreement") is entered into as of [DATE], by and between:

Company: TechStartup Inc., a Delaware corporation ("Company")
Contractor: [Contractor Name] ("Contractor")

1. SERVICES
Contractor agrees to provide software development services as described in Exhibit A. Contractor shall complete all deliverables by the deadlines specified.

2. COMPENSATION
Company shall pay Contractor a flat fee of $[AMOUNT] upon completion of all deliverables. Payment shall be made within 90 days of invoice receipt. No partial payments shall be made for incomplete work.

3. INTELLECTUAL PROPERTY
All work product, inventions, discoveries, and developments created by Contractor during the term of this Agreement, whether or not related to the services, shall be the sole and exclusive property of the Company. Contractor hereby assigns all rights, title, and interest in all work product to Company, including any prior inventions or works that may be incorporated.

4. NON-COMPETE
Contractor agrees not to engage in any business that competes with the Company, directly or indirectly, for a period of 3 years following termination of this Agreement, in any geographic location worldwide.

5. CONFIDENTIALITY
Contractor shall not disclose any information obtained during the engagement, including but not limited to business plans, customer lists, financial information, or technical data, for a period of 10 years following termination. This includes information that may be publicly available.

6. TERMINATION
Company may terminate this Agreement at any time, for any reason, with immediate effect. Contractor may not terminate this Agreement without 90 days written notice and Company approval.

7. LIABILITY
Contractor shall indemnify and hold harmless the Company from any and all claims, damages, losses, and expenses, including attorney's fees, arising from or related to Contractor's services, regardless of fault.

8. DISPUTE RESOLUTION
Any disputes shall be resolved through binding arbitration in Company's home jurisdiction, with each party bearing their own costs. The arbitrator's decision shall be final and non-appealable.

9. GOVERNING LAW
This Agreement shall be governed by the laws of the State of Delaware.

10. ENTIRE AGREEMENT
This Agreement constitutes the entire agreement between the parties. No modifications shall be valid unless in writing and signed by both parties.
"""


def get_client():
    api_key = st.session_state.get("api_key", os.getenv("ANTHROPIC_API_KEY", ""))
    if not api_key:
        return None
    return anthropic.Anthropic(api_key=api_key)


def extract_pdf_text(file_bytes):
    doc = fitz.open(stream=file_bytes, filetype="pdf")
    text = ""
    for page in doc:
        text += page.get_text() + "\n"
    return text


def analyze_contract(client, contract_text, user_role="contractor"):
    response = client.messages.create(
        model="claude-sonnet-4-20250514",
        max_tokens=4000,
        messages=[{
            "role": "user",
            "content": f"""You are an expert contract analyst. Analyze this contract from the perspective of the {user_role.upper()}.

CONTRACT TEXT:
{contract_text}

Respond in this EXACT JSON format (no markdown, raw JSON only):
{{
    "overall_risk_score": <int 1-100, where 100 = extremely risky for the {user_role}>,
    "risk_level": "<Low/Medium/High/Critical>",
    "executive_summary": "<3-4 sentence summary of the contract and key concerns>",
    "contract_type": "<type of contract detected>",
    "parties": {{
        "party_a": "<name/description>",
        "party_b": "<name/description>"
    }},
    "key_terms": {{
        "duration": "<contract duration or term>",
        "compensation": "<payment terms summary>",
        "termination": "<termination conditions summary>"
    }},
    "risky_clauses": [
        {{
            "clause_number": "<section number>",
            "clause_title": "<title>",
            "risk_level": "<High/Medium/Low>",
            "original_text": "<the problematic text from the contract>",
            "why_risky": "<plain-English explanation of why this is risky>",
            "potential_impact": "<what could go wrong>",
            "suggested_revision": "<specific rewritten text to make it fairer>",
            "negotiation_tip": "<how to bring this up in negotiation>"
        }}
    ],
    "missing_clauses": [
        {{
            "clause": "<what's missing>",
            "importance": "<Critical/Important/Nice-to-have>",
            "why_needed": "<why this should be included>",
            "suggested_text": "<sample clause text to add>"
        }}
    ],
    "favorable_clauses": [
        {{
            "clause_number": "<section>",
            "clause_title": "<title>",
            "why_favorable": "<why this is good for the {user_role}>"
        }}
    ],
    "red_flags": [
        "<List of absolute deal-breakers or legally questionable terms>"
    ],
    "negotiation_priority": [
        {{
            "priority": <int 1-5>,
            "item": "<what to negotiate>",
            "approach": "<how to approach the negotiation>",
            "fallback": "<acceptable compromise>"
        }}
    ]
}}"""
        }]
    )

    text = response.content[0].text.strip()
    if text.startswith("```"):
        text = text.split("\n", 1)[1]
        if text.endswith("```"):
            text = text[:-3]
    return json.loads(text)


def generate_redline_summary(client, analysis, contract_text):
    response = client.messages.create(
        model="claude-sonnet-4-20250514",
        max_tokens=2000,
        messages=[{
            "role": "user",
            "content": f"""Based on this contract analysis, write a professional redline summary that could be sent back to the other party.

Analysis: {json.dumps(analysis, indent=2)}

Write a professional email/memo format that:
1. Thanks them for the contract
2. Lists the specific clauses you'd like to discuss (numbered)
3. For each clause, provides your proposed revision
4. Maintains a professional, collaborative tone
5. Ends with a request to schedule a call to discuss

Keep it concise and professional."""
        }]
    )
    return response.content[0].text


def save_review(contract_name, analysis, redline):
    review = {
        "contract": contract_name,
        "timestamp": datetime.now().isoformat(),
        "analysis": analysis,
        "redline_summary": redline
    }
    safe_name = "".join(c if c.isalnum() else "_" for c in contract_name)
    filename = REVIEWS_DIR / f"review_{safe_name}_{int(time.time())}.json"
    with open(filename, "w") as f:
        json.dump(review, f, indent=2)
    return filename


# --- Session State ---
if "contract_analysis" not in st.session_state:
    st.session_state.contract_analysis = None
if "redline" not in st.session_state:
    st.session_state.redline = None
if "reviews_count" not in st.session_state:
    st.session_state.reviews_count = 0

# --- Sidebar ---
with st.sidebar:
    st.markdown("### Settings")
    api_key = st.text_input("Anthropic API Key", type="password", key="api_key",
                            value=os.getenv("ANTHROPIC_API_KEY", ""))

    st.markdown("---")
    st.markdown("### Your Role")
    user_role = st.radio("Analyze contract as:", ["Contractor", "Company/Employer", "Neutral"])

    st.markdown("---")
    st.markdown("### Stats")
    st.metric("Contracts Reviewed", st.session_state.reviews_count)
    saved_count = len(list(REVIEWS_DIR.glob("review_*.json")))
    st.metric("Reviews Saved", saved_count)

    st.markdown("---")
    st.markdown("Built by **Jaswanthi Boyapati**")
    st.markdown("AI Engineer | MS Data Science")
    st.markdown("---")
    st.caption("This tool provides AI-generated analysis for educational purposes. Always consult a qualified attorney for legal advice.")

# --- Main ---
st.markdown('<p class="main-header">AI Contract Reviewer</p>', unsafe_allow_html=True)
st.markdown('<p class="sub-header">Upload a contract. Get instant risk analysis, clause-by-clause review, and negotiation strategies.</p>', unsafe_allow_html=True)

tab1, tab2, tab3 = st.tabs(["Review Contract", "Redline Summary", "Past Reviews"])

with tab1:
    input_method = st.radio("Input Method", ["Upload PDF", "Paste Text", "Use Sample Contract"], horizontal=True)

    contract_text = ""
    contract_name = ""

    if input_method == "Upload PDF":
        uploaded = st.file_uploader("Upload Contract (PDF or TXT)", type=["pdf", "txt"])
        if uploaded:
            contract_name = uploaded.name
            if uploaded.name.lower().endswith(".pdf"):
                contract_text = extract_pdf_text(uploaded.read())
            else:
                contract_text = uploaded.read().decode("utf-8", errors="ignore")
            st.text_area("Extracted Text (editable)", contract_text, height=300, key="extracted")

    elif input_method == "Paste Text":
        contract_name = st.text_input("Contract Name", placeholder="e.g., Freelance Agreement with TechCorp")
        contract_text = st.text_area("Paste Contract Text", height=400)

    elif input_method == "Use Sample Contract":
        contract_name = "Sample Independent Contractor Agreement"
        contract_text = SAMPLE_CONTRACT
        st.text_area("Sample Contract", contract_text, height=300, disabled=True)

    if st.button("Analyze Contract", type="primary", use_container_width=True):
        client = get_client()
        if not client:
            st.error("Enter your Anthropic API key in the sidebar.")
        elif not contract_text.strip():
            st.error("Provide a contract to analyze.")
        else:
            with st.spinner("Analyzing contract clauses..."):
                try:
                    analysis = analyze_contract(client, contract_text, user_role.lower())
                    st.session_state.contract_analysis = analysis
                    st.session_state.reviews_count += 1
                except Exception as e:
                    st.error(f"Analysis failed: {e}")
                    analysis = None

            if analysis:
                with st.spinner("Generating redline summary..."):
                    redline = generate_redline_summary(client, analysis, contract_text)
                    st.session_state.redline = redline
                    save_review(contract_name or "unnamed", analysis, redline)
                st.success("Analysis complete!")

    # Display Results
    if st.session_state.contract_analysis:
        analysis = st.session_state.contract_analysis

        st.markdown("---")

        # Risk Score Header
        c1, c2, c3, c4 = st.columns(4)
        risk_color = {"Low": "#28a745", "Medium": "#ffc107", "High": "#dc3545", "Critical": "#721c24"}.get(analysis["risk_level"], "#666")

        with c1:
            st.markdown(f"""<div class="score-card">
                <div class="score-value">{analysis['overall_risk_score']}/100</div>
                <div class="score-label">Risk Score</div>
            </div>""", unsafe_allow_html=True)
        with c2:
            st.markdown(f"""<div class="score-card" style="background: {risk_color}">
                <div class="score-value">{analysis['risk_level']}</div>
                <div class="score-label">Risk Level</div>
            </div>""", unsafe_allow_html=True)
        with c3:
            st.markdown(f"""<div class="score-card">
                <div class="score-value">{len(analysis.get('risky_clauses', []))}</div>
                <div class="score-label">Risky Clauses</div>
            </div>""", unsafe_allow_html=True)
        with c4:
            st.markdown(f"""<div class="score-card">
                <div class="score-value">{len(analysis.get('red_flags', []))}</div>
                <div class="score-label">Red Flags</div>
            </div>""", unsafe_allow_html=True)

        st.markdown(f"**Type:** {analysis.get('contract_type', 'N/A')}")
        st.markdown(f"**Summary:** {analysis['executive_summary']}")

        # Key Terms
        st.markdown("### Key Terms")
        kt = analysis.get("key_terms", {})
        kc1, kc2, kc3 = st.columns(3)
        with kc1:
            st.info(f"**Duration:** {kt.get('duration', 'N/A')}")
        with kc2:
            st.info(f"**Compensation:** {kt.get('compensation', 'N/A')}")
        with kc3:
            st.info(f"**Termination:** {kt.get('termination', 'N/A')}")

        # Red Flags
        if analysis.get("red_flags"):
            st.markdown("### Red Flags")
            for flag in analysis["red_flags"]:
                st.error(f"**{flag}**")

        # Risky Clauses
        st.markdown("### Risky Clauses (Detailed)")
        for clause in analysis.get("risky_clauses", []):
            risk_class = f"risk-{clause['risk_level'].lower()}"
            with st.expander(f"{'🔴' if clause['risk_level']=='High' else '🟡' if clause['risk_level']=='Medium' else '🟢'} Section {clause['clause_number']}: {clause['clause_title']} [{clause['risk_level']} Risk]"):
                st.markdown(f"**Original Text:**")
                st.markdown(f'<div class="clause-box">{clause["original_text"]}</div>', unsafe_allow_html=True)
                st.markdown(f"**Why This Is Risky:** {clause['why_risky']}")
                st.markdown(f"**Potential Impact:** {clause['potential_impact']}")
                st.markdown(f"**Suggested Revision:**")
                st.markdown(f'<div class="suggestion">{clause["suggested_revision"]}</div>', unsafe_allow_html=True)
                st.markdown(f"**Negotiation Tip:** {clause['negotiation_tip']}")

        # Missing Clauses
        if analysis.get("missing_clauses"):
            st.markdown("### Missing Clauses")
            for mc in analysis["missing_clauses"]:
                importance_icon = {"Critical": "🚨", "Important": "⚠️", "Nice-to-have": "💡"}.get(mc["importance"], "📋")
                with st.expander(f"{importance_icon} {mc['clause']} [{mc['importance']}]"):
                    st.markdown(f"**Why Needed:** {mc['why_needed']}")
                    st.markdown(f"**Suggested Text:**")
                    st.markdown(f'<div class="suggestion">{mc["suggested_text"]}</div>', unsafe_allow_html=True)

        # Favorable Clauses
        if analysis.get("favorable_clauses"):
            st.markdown("### Favorable Clauses")
            for fc in analysis["favorable_clauses"]:
                st.success(f"**Section {fc['clause_number']}: {fc['clause_title']}** - {fc['why_favorable']}")

        # Negotiation Priority
        st.markdown("### Negotiation Priority List")
        for item in analysis.get("negotiation_priority", []):
            st.markdown(f"**#{item['priority']}** {item['item']}")
            st.markdown(f"  - *Approach:* {item['approach']}")
            st.markdown(f"  - *Fallback:* {item['fallback']}")

# --- Tab 2: Redline ---
with tab2:
    st.markdown("### Redline Summary")
    st.markdown("Copy this and send it back to the other party.")

    if st.session_state.redline:
        st.markdown(st.session_state.redline)
        st.download_button(
            "Download Redline Summary",
            st.session_state.redline,
            file_name="redline_summary.md",
            mime="text/markdown"
        )
    else:
        st.info("Analyze a contract first to generate a redline summary.")

# --- Tab 3: Past Reviews ---
with tab3:
    st.markdown("### Past Contract Reviews")
    review_files = sorted(REVIEWS_DIR.glob("review_*.json"), reverse=True)

    if not review_files:
        st.info("No reviews yet.")
    else:
        for f in review_files[:10]:
            with open(f) as fh:
                review = json.load(fh)
            risk = review["analysis"]["overall_risk_score"]
            level = review["analysis"]["risk_level"]
            with st.expander(f"{review['contract']} | Risk: {risk}/100 ({level}) | {review['timestamp'][:16]}"):
                st.markdown(review["analysis"]["executive_summary"])
                st.markdown("**Red Flags:**")
                for flag in review["analysis"].get("red_flags", []):
                    st.error(flag)
