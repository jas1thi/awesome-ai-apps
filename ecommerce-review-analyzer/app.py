"""
E-commerce Review Analyzer - AI-Powered Product Intelligence
Built by Jaswanthi Boyapati | AI Engineer | MS Data Science

Paste product reviews or enter a product URL. AI analyzes sentiment,
extracts complaints, identifies feature requests, and generates
competitive intelligence reports.
"""

import streamlit as st
import anthropic
import os
import json
import time
from datetime import datetime
from pathlib import Path
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd

# --- Config ---
REPORTS_DIR = Path("reports")
REPORTS_DIR.mkdir(exist_ok=True)

st.set_page_config(
    page_title="Review Analyzer",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --- Styling ---
st.markdown("""
<style>
    .main-header { font-size: 2.2rem; font-weight: 700; }
    .sub-header { font-size: 1.1rem; color: #666; margin-top: -10px; }
    .sentiment-positive { background: #d4edda; padding: 0.5rem 1rem; border-radius: 8px; border-left: 4px solid #28a745; }
    .sentiment-negative { background: #f8d7da; padding: 0.5rem 1rem; border-radius: 8px; border-left: 4px solid #dc3545; }
    .sentiment-neutral { background: #fff3cd; padding: 0.5rem 1rem; border-radius: 8px; border-left: 4px solid #ffc107; }
    .insight-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 1.2rem; border-radius: 12px; color: white; text-align: center; margin: 0.3rem 0;
    }
    .insight-value { font-size: 1.8rem; font-weight: 700; }
    .insight-label { font-size: 0.8rem; opacity: 0.9; }
    .complaint-item { background: #fff5f5; border-left: 3px solid #e53e3e; padding: 0.5rem 0.8rem; margin: 0.3rem 0; border-radius: 0 6px 6px 0; }
    .feature-item { background: #f0fff4; border-left: 3px solid #38a169; padding: 0.5rem 0.8rem; margin: 0.3rem 0; border-radius: 0 6px 6px 0; }
</style>
""", unsafe_allow_html=True)

SAMPLE_REVIEWS = """5 stars - Absolutely love this blender! Makes the smoothest smoothies I've ever had. The motor is incredibly powerful and quiet. Worth every penny.

4 stars - Good blender overall. Blends well and the self-cleaning feature is nice. Only complaint is the lid is hard to get off sometimes. Also wish it came in more colors.

2 stars - Disappointed. The blender started leaking from the bottom after just 3 weeks of use. Customer service was unhelpful and I had to wait 2 weeks for a replacement. The replacement works fine but I lost trust.

5 stars - Best purchase I've made this year! I use it every morning for smoothies and it handles frozen fruit like a champ. The preset programs are super convenient.

3 stars - It's okay. Does what it says but honestly not much better than my old $30 blender. For the price point, I expected more. The app connectivity feels gimmicky and adds no real value.

1 star - TERRIBLE customer experience. Blender arrived damaged, packaging was clearly inadequate. Took 3 calls to get a return label. Product itself seemed fine from what I could tell but I'll never buy from this brand again.

4 stars - Really solid blender. I've been using it for 2 months now for soups, smoothies, and even grinding coffee beans. It handles everything well. The noise level is surprisingly low compared to my previous Vitamix. The only downside is the small capacity - I wish they had a 72oz option.

5 stars - Game changer for meal prep! I make batches of soup, sauce, and baby food every week. The hot blend feature is amazing - you can literally make soup from raw ingredients in 6 minutes. Cleanup is super easy too.

2 stars - The product itself is fine but the mobile app is a disaster. Crashes constantly, can't connect via Bluetooth half the time, and the recipe suggestions are basic. If they're going to charge a premium for "smart" features, those features should actually work.

3 stars - Bought this as a gift. The recipient said it works well for basic smoothies but struggled with ice and frozen fruits. Had to add extra liquid every time. Marketing says it crushes ice effortlessly - that's not accurate.
"""


def get_client():
    api_key = st.session_state.get("api_key", os.getenv("ANTHROPIC_API_KEY", ""))
    if not api_key:
        return None
    return anthropic.Anthropic(api_key=api_key)


def analyze_reviews(client, reviews_text, product_name="Product"):
    response = client.messages.create(
        model="claude-sonnet-4-20250514",
        max_tokens=4000,
        messages=[{
            "role": "user",
            "content": f"""You are an expert e-commerce product analyst. Analyze these customer reviews and provide a comprehensive intelligence report.

PRODUCT: {product_name}

REVIEWS:
{reviews_text}

Respond in this EXACT JSON format (no markdown, just raw JSON):
{{
    "overall_sentiment": {{
        "score": <float 1-10>,
        "label": "<Very Negative/Negative/Mixed/Positive/Very Positive>",
        "summary": "<2-3 sentence overall sentiment summary>"
    }},
    "sentiment_breakdown": {{
        "positive_pct": <int>,
        "neutral_pct": <int>,
        "negative_pct": <int>,
        "total_reviews": <int>
    }},
    "top_complaints": [
        {{
            "issue": "<complaint title>",
            "frequency": "<how many reviews mention this>",
            "severity": "<High/Medium/Low>",
            "example_quote": "<direct quote from review>",
            "suggested_fix": "<actionable fix>"
        }}
    ],
    "top_praises": [
        {{
            "feature": "<praised feature>",
            "frequency": "<how many reviews mention this>",
            "sentiment_strength": "<Strong/Moderate>",
            "example_quote": "<direct quote>"
        }}
    ],
    "feature_requests": [
        {{
            "feature": "<requested feature>",
            "demand_level": "<High/Medium/Low>",
            "business_impact": "<why this matters>",
            "implementation_effort": "<Easy/Medium/Hard>"
        }}
    ],
    "competitive_insights": {{
        "strengths_vs_competitors": ["<strength 1>", "<strength 2>"],
        "weaknesses_vs_competitors": ["<weakness 1>", "<weakness 2>"],
        "market_positioning": "<where this product sits in the market>"
    }},
    "action_items": [
        {{
            "priority": "<P0/P1/P2>",
            "action": "<specific action to take>",
            "expected_impact": "<what improvement this would drive>",
            "effort": "<Low/Medium/High>"
        }}
    ],
    "review_quality_score": {{
        "authenticity": <float 1-10>,
        "detail_level": <float 1-10>,
        "actionability": <float 1-10>
    }}
}}"""
        }]
    )

    text = response.content[0].text.strip()
    if text.startswith("```"):
        text = text.split("\n", 1)[1]
        if text.endswith("```"):
            text = text[:-3]
    return json.loads(text)


def generate_executive_summary(client, analysis, product_name):
    response = client.messages.create(
        model="claude-sonnet-4-20250514",
        max_tokens=1500,
        messages=[{
            "role": "user",
            "content": f"""Based on this product review analysis for "{product_name}", write a concise executive summary for the product team.

Analysis data:
{json.dumps(analysis, indent=2)}

Write 3-4 paragraphs covering:
1. Overall customer perception and sentiment
2. Critical issues that need immediate attention
3. Growth opportunities and feature gaps
4. Recommended next steps ranked by impact

Be specific, data-driven, and actionable. Use numbers from the analysis."""
        }]
    )
    return response.content[0].text


def save_report(product_name, analysis, summary):
    report = {
        "product": product_name,
        "timestamp": datetime.now().isoformat(),
        "analysis": analysis,
        "executive_summary": summary
    }
    safe_name = "".join(c if c.isalnum() else "_" for c in product_name)
    filename = REPORTS_DIR / f"report_{safe_name}_{int(time.time())}.json"
    with open(filename, "w") as f:
        json.dump(report, f, indent=2)
    return filename


# --- Session State ---
if "analysis_result" not in st.session_state:
    st.session_state.analysis_result = None
if "exec_summary" not in st.session_state:
    st.session_state.exec_summary = None
if "analyses_count" not in st.session_state:
    st.session_state.analyses_count = 0

# --- Sidebar ---
with st.sidebar:
    st.markdown("### Settings")
    api_key = st.text_input("Anthropic API Key", type="password", key="api_key",
                            value=os.getenv("ANTHROPIC_API_KEY", ""))

    st.markdown("---")
    st.markdown("### Stats")
    st.metric("Analyses Run", st.session_state.analyses_count)
    report_count = len(list(REPORTS_DIR.glob("report_*.json")))
    st.metric("Reports Saved", report_count)

    st.markdown("---")
    st.markdown("### About")
    st.markdown("""
    **Review Analyzer** turns raw customer reviews into actionable product intelligence.

    **Use cases:**
    - Product teams analyzing feedback
    - E-commerce brands tracking sentiment
    - Competitor analysis
    - Market research
    """)
    st.markdown("---")
    st.markdown("Built by **Jaswanthi Boyapati**")
    st.markdown("AI Engineer | MS Data Science")

# --- Main ---
st.markdown('<p class="main-header">E-commerce Review Analyzer</p>', unsafe_allow_html=True)
st.markdown('<p class="sub-header">Paste reviews. Get sentiment analysis, complaint patterns, feature requests, and action items.</p>', unsafe_allow_html=True)

tab1, tab2, tab3 = st.tabs(["Analyze Reviews", "Reports Dashboard", "Past Reports"])

with tab1:
    col1, col2 = st.columns([2, 1])

    with col1:
        product_name = st.text_input("Product Name", placeholder="e.g., SmartBlend Pro 3000")

    with col2:
        use_sample = st.button("Load Sample Reviews")

    if use_sample:
        st.session_state["reviews_input"] = SAMPLE_REVIEWS
        if not product_name:
            product_name = "SmartBlend Pro 3000"

    reviews_text = st.text_area(
        "Paste Reviews (one per paragraph, include star ratings if available)",
        value=st.session_state.get("reviews_input", ""),
        height=300,
        placeholder="5 stars - Great product! Love the quality...\n\n2 stars - Disappointed with the battery life..."
    )

    if st.button("Analyze Reviews", type="primary", use_container_width=True):
        client = get_client()
        if not client:
            st.error("Enter your Anthropic API key in the sidebar.")
        elif not reviews_text.strip():
            st.error("Paste some reviews to analyze.")
        elif not product_name:
            st.error("Enter a product name.")
        else:
            with st.spinner("Analyzing reviews with AI..."):
                try:
                    analysis = analyze_reviews(client, reviews_text, product_name)
                    st.session_state.analysis_result = analysis
                    st.session_state.analyses_count += 1
                except Exception as e:
                    st.error(f"Analysis failed: {e}")
                    analysis = None

            if analysis:
                with st.spinner("Generating executive summary..."):
                    summary = generate_executive_summary(client, analysis, product_name)
                    st.session_state.exec_summary = summary
                    save_report(product_name, analysis, summary)

                st.success("Analysis complete!")

    # Display Results
    if st.session_state.analysis_result:
        analysis = st.session_state.analysis_result

        st.markdown("---")
        st.markdown("## Analysis Results")

        # Sentiment Overview
        sent = analysis["overall_sentiment"]
        breakdown = analysis["sentiment_breakdown"]

        c1, c2, c3, c4, c5 = st.columns(5)
        with c1:
            st.markdown(f"""<div class="insight-card">
                <div class="insight-value">{sent['score']}/10</div>
                <div class="insight-label">Sentiment Score</div>
            </div>""", unsafe_allow_html=True)
        with c2:
            st.markdown(f"""<div class="insight-card">
                <div class="insight-value">{sent['label']}</div>
                <div class="insight-label">Overall Sentiment</div>
            </div>""", unsafe_allow_html=True)
        with c3:
            st.markdown(f"""<div class="insight-card">
                <div class="insight-value">{breakdown['positive_pct']}%</div>
                <div class="insight-label">Positive</div>
            </div>""", unsafe_allow_html=True)
        with c4:
            st.markdown(f"""<div class="insight-card">
                <div class="insight-value">{breakdown['negative_pct']}%</div>
                <div class="insight-label">Negative</div>
            </div>""", unsafe_allow_html=True)
        with c5:
            st.markdown(f"""<div class="insight-card">
                <div class="insight-value">{breakdown['total_reviews']}</div>
                <div class="insight-label">Reviews Analyzed</div>
            </div>""", unsafe_allow_html=True)

        st.markdown(f"*{sent['summary']}*")

        # Sentiment Pie Chart
        col_chart1, col_chart2 = st.columns(2)

        with col_chart1:
            fig = go.Figure(data=[go.Pie(
                labels=["Positive", "Neutral", "Negative"],
                values=[breakdown["positive_pct"], breakdown["neutral_pct"], breakdown["negative_pct"]],
                marker_colors=["#28a745", "#ffc107", "#dc3545"],
                hole=0.4
            )])
            fig.update_layout(title="Sentiment Distribution", height=350)
            st.plotly_chart(fig, use_container_width=True)

        with col_chart2:
            if analysis.get("review_quality_score"):
                rq = analysis["review_quality_score"]
                fig2 = go.Figure(data=[go.Bar(
                    x=["Authenticity", "Detail Level", "Actionability"],
                    y=[rq["authenticity"], rq["detail_level"], rq["actionability"]],
                    marker_color=["#667eea", "#764ba2", "#f093fb"]
                )])
                fig2.update_layout(title="Review Quality Scores", yaxis_range=[0, 10], height=350)
                st.plotly_chart(fig2, use_container_width=True)

        # Complaints & Praises
        col_left, col_right = st.columns(2)

        with col_left:
            st.markdown("### Top Complaints")
            for complaint in analysis.get("top_complaints", []):
                severity_color = {"High": "🔴", "Medium": "🟡", "Low": "🟢"}.get(complaint["severity"], "⚪")
                st.markdown(f"""<div class="complaint-item">
                    <strong>{severity_color} {complaint['issue']}</strong> ({complaint['frequency']})<br>
                    <em>"{complaint['example_quote']}"</em><br>
                    <strong>Fix:</strong> {complaint['suggested_fix']}
                </div>""", unsafe_allow_html=True)

        with col_right:
            st.markdown("### Top Praises")
            for praise in analysis.get("top_praises", []):
                st.markdown(f"""<div class="feature-item">
                    <strong>{praise['feature']}</strong> ({praise['frequency']})<br>
                    <em>"{praise['example_quote']}"</em>
                </div>""", unsafe_allow_html=True)

        # Feature Requests
        st.markdown("### Feature Requests")
        if analysis.get("feature_requests"):
            fr_df = pd.DataFrame(analysis["feature_requests"])
            st.dataframe(fr_df, use_container_width=True)

        # Action Items
        st.markdown("### Prioritized Action Items")
        for item in analysis.get("action_items", []):
            priority_badge = {"P0": "🚨", "P1": "⚠️", "P2": "📋"}.get(item["priority"], "📋")
            effort_badge = {"Low": "🟢", "Medium": "🟡", "High": "🔴"}.get(item["effort"], "⚪")
            st.markdown(f"**{priority_badge} [{item['priority']}]** {item['action']} | Effort: {effort_badge} {item['effort']} | Impact: {item['expected_impact']}")

        # Competitive Insights
        st.markdown("### Competitive Insights")
        ci = analysis.get("competitive_insights", {})
        col_s, col_w = st.columns(2)
        with col_s:
            st.markdown("**Strengths vs Competitors:**")
            for s in ci.get("strengths_vs_competitors", []):
                st.markdown(f"- ✅ {s}")
        with col_w:
            st.markdown("**Weaknesses vs Competitors:**")
            for w in ci.get("weaknesses_vs_competitors", []):
                st.markdown(f"- ❌ {w}")

        st.markdown(f"**Market Positioning:** {ci.get('market_positioning', 'N/A')}")

        # Executive Summary
        if st.session_state.exec_summary:
            st.markdown("---")
            st.markdown("### Executive Summary")
            st.markdown(st.session_state.exec_summary)

# --- Tab 2: Reports Dashboard ---
with tab2:
    st.markdown("### Reports Dashboard")

    report_files = sorted(REPORTS_DIR.glob("report_*.json"), reverse=True)

    if not report_files:
        st.info("No reports yet. Analyze some reviews to generate reports!")
    else:
        reports = []
        for f in report_files[:20]:
            with open(f) as fh:
                reports.append(json.load(fh))

        # Summary stats across all reports
        if reports:
            avg_sentiment = sum(r["analysis"]["overall_sentiment"]["score"] for r in reports) / len(reports)
            st.metric("Average Sentiment Across Products", f"{avg_sentiment:.1f}/10")

            # Sentiment over time
            df = pd.DataFrame([{
                "product": r["product"],
                "timestamp": r["timestamp"][:16],
                "sentiment": r["analysis"]["overall_sentiment"]["score"],
                "label": r["analysis"]["overall_sentiment"]["label"]
            } for r in reports])

            fig = px.bar(df, x="product", y="sentiment", color="label",
                        title="Sentiment Scores by Product",
                        color_discrete_map={
                            "Very Positive": "#28a745", "Positive": "#6bcb77",
                            "Mixed": "#ffc107", "Negative": "#ff6b6b",
                            "Very Negative": "#dc3545"
                        })
            fig.update_layout(height=400)
            st.plotly_chart(fig, use_container_width=True)

# --- Tab 3: Past Reports ---
with tab3:
    st.markdown("### Past Reports")
    report_files = sorted(REPORTS_DIR.glob("report_*.json"), reverse=True)

    if not report_files:
        st.info("No reports yet.")
    else:
        for f in report_files[:10]:
            with open(f) as fh:
                report = json.load(fh)
            with st.expander(f"{report['product']} | {report['timestamp'][:16]} | Score: {report['analysis']['overall_sentiment']['score']}/10"):
                st.markdown(report.get("executive_summary", "No summary"))
                st.json(report["analysis"])
