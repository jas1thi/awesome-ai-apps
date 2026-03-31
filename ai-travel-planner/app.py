"""
AI Travel Planner - Multi-Agent Streamlit App
Three specialized AI agents collaborate to create detailed travel itineraries.
Inspired by awesome-llm-apps.
"""

import streamlit as st
import json
import os
import sys
from datetime import datetime, date
from openai import OpenAI

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from shared_theme import inject_theme, app_header

# ---------------------------------------------------------------------------
# Page config
# ---------------------------------------------------------------------------
st.set_page_config(
    page_title="AI Travel Planner",
    page_icon="🗺️",
    layout="wide",
    initial_sidebar_state="expanded",
)

inject_theme()

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------
TRIP_PLANS_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "trip_plans")
os.makedirs(TRIP_PLANS_DIR, exist_ok=True)

BUDGET_LEVELS = ["Budget", "Mid-Range", "Luxury"]
TRAVEL_STYLES = [
    "Adventure",
    "Cultural",
    "Relaxation",
    "Foodie",
    "Family",
    "Solo",
    "Romantic",
]
INTERESTS = [
    "History",
    "Art",
    "Nature",
    "Food",
    "Nightlife",
    "Shopping",
    "Sports",
    "Photography",
    "Architecture",
    "Music",
]

# ---------------------------------------------------------------------------
# Session state defaults
# ---------------------------------------------------------------------------
for key, default in {
    "plan_result": None,
    "markdown_export": None,
}.items():
    if key not in st.session_state:
        st.session_state[key] = default


# ---------------------------------------------------------------------------
# Helper: call OpenAI chat
# ---------------------------------------------------------------------------
def _chat(client: OpenAI, model: str, system: str, user: str) -> str:
    """Send a single system+user message and return the assistant reply."""
    response = client.chat.completions.create(
        model=model,
        messages=[
            {"role": "system", "content": system},
            {"role": "user", "content": user},
        ],
        temperature=0.7,
    )
    return response.choices[0].message.content


# ---------------------------------------------------------------------------
# Agent prompts
# ---------------------------------------------------------------------------

DESTINATION_EXPERT_SYSTEM = """\
You are a world-class Destination Expert AI agent. Given travel details you MUST return a JSON object (no markdown fences) with EXACTLY these keys:
{
  "destination_overview": "2-3 sentence vivid description",
  "best_for": ["list", "of", "highlights"],
  "weather_forecast": "expected weather during the travel dates",
  "culture_tips": ["tip1", "tip2", ...],
  "safety_notes": "safety information",
  "visa_info": "visa requirements for most passports",
  "local_customs": ["custom1", "custom2"],
  "money_tips": "currency, tipping, payment info",
  "useful_phrases": [{"phrase": "Hello", "translation": "...", "pronunciation": "..."}],
  "pro_tips": ["insider tip 1", "insider tip 2", ...]
}
Return ONLY valid JSON. No extra text."""

ITINERARY_PLANNER_SYSTEM = """\
You are a detail-oriented Itinerary Planner AI agent. Using the destination research provided and the traveler's preferences, create a day-by-day itinerary.
Return a JSON object (no markdown fences) with EXACTLY these keys:
{
  "days": [
    {
      "day": 1,
      "title": "Catchy Day Title",
      "morning": {"activity": "...", "location": "...", "duration": "...", "tip": "..."},
      "lunch": {"restaurant": "...", "cuisine": "...", "price_range": "...", "tip": "..."},
      "afternoon": {"activity": "...", "location": "...", "duration": "...", "tip": "..."},
      "dinner": {"restaurant": "...", "cuisine": "...", "price_range": "...", "tip": "..."},
      "evening": {"activity": "...", "location": "...", "duration": "...", "tip": "..."},
      "transport_notes": "how to get between spots"
    }
  ],
  "packing_list": ["item1", "item2", ...]
}
Return ONLY valid JSON. No extra text."""

BUDGET_ANALYST_SYSTEM = """\
You are a precise Budget Analyst AI agent. Given the itinerary and trip details, estimate costs in USD.
Return a JSON object (no markdown fences) with EXACTLY these keys:
{
  "currency_note": "local currency and exchange rate note",
  "flights": {"estimate": 0, "notes": "..."},
  "accommodation": {"estimate": 0, "notes": "..."},
  "food": {"estimate": 0, "notes": "..."},
  "activities": {"estimate": 0, "notes": "..."},
  "transportation": {"estimate": 0, "notes": "..."},
  "shopping_misc": {"estimate": 0, "notes": "..."},
  "total_estimate": 0,
  "daily_average": 0,
  "per_person": 0,
  "saving_tips": ["tip1", "tip2", ...]
}
All monetary values must be numbers (not strings). Return ONLY valid JSON. No extra text."""


# ---------------------------------------------------------------------------
# Agent runner
# ---------------------------------------------------------------------------
def run_agents(client, model, trip):
    """Run the three agents sequentially and return combined results."""

    user_context = (
        f"Destination: {trip['destination']}\n"
        f"Dates: {trip['start_date']} to {trip['end_date']} ({trip['num_days']} days)\n"
        f"Travelers: {trip['travelers']}\n"
        f"Budget level: {trip['budget_level']}\n"
        f"Travel style: {trip['travel_style']}\n"
        f"Interests: {', '.join(trip['interests'])}\n"
        f"Special requirements: {trip['special_reqs'] or 'None'}\n"
    )

    results = {}

    # --- Agent 1: Destination Expert ---
    with st.status("Destination Expert is researching...", expanded=True) as s:
        st.write("Gathering intel on your destination: weather, culture, safety, local customs...")
        raw = _chat(client, model, DESTINATION_EXPERT_SYSTEM, user_context)
        try:
            results["destination"] = json.loads(raw)
        except json.JSONDecodeError:
            cleaned = raw.strip().removeprefix("```json").removeprefix("```").removesuffix("```").strip()
            results["destination"] = json.loads(cleaned)
        s.update(label="Destination Expert -- done!", state="complete")

    # --- Agent 2: Itinerary Planner ---
    with st.status("Itinerary Planner is designing your trip...", expanded=True) as s:
        st.write("Building a day-by-day plan with activities, restaurants, and transport...")
        planner_context = (
            user_context
            + "\n\nDestination Research:\n"
            + json.dumps(results["destination"], indent=2)
        )
        raw = _chat(client, model, ITINERARY_PLANNER_SYSTEM, planner_context)
        try:
            results["itinerary"] = json.loads(raw)
        except json.JSONDecodeError:
            cleaned = raw.strip().removeprefix("```json").removeprefix("```").removesuffix("```").strip()
            results["itinerary"] = json.loads(cleaned)
        s.update(label="Itinerary Planner -- done!", state="complete")

    # --- Agent 3: Budget Analyst ---
    with st.status("Budget Analyst is crunching numbers...", expanded=True) as s:
        st.write("Estimating costs for flights, hotels, food, activities, and more...")
        budget_context = (
            user_context
            + "\n\nPlanned Itinerary:\n"
            + json.dumps(results["itinerary"], indent=2)
        )
        raw = _chat(client, model, BUDGET_ANALYST_SYSTEM, budget_context)
        try:
            results["budget"] = json.loads(raw)
        except json.JSONDecodeError:
            cleaned = raw.strip().removeprefix("```json").removeprefix("```").removesuffix("```").strip()
            results["budget"] = json.loads(cleaned)
        s.update(label="Budget Analyst -- done!", state="complete")

    return results


# ---------------------------------------------------------------------------
# Rendering helpers
# ---------------------------------------------------------------------------

def render_overview(dest):
    st.markdown("## Destination Overview")
    st.markdown(f'<div class="travel-card">', unsafe_allow_html=True)
    st.markdown(f"**{dest.get('destination_overview', '')}**")

    if dest.get("best_for"):
        pills = "".join(f'<span class="pill">{b}</span>' for b in dest["best_for"])
        st.markdown(f"Best for: {pills}", unsafe_allow_html=True)

    cols = st.columns(3)
    with cols[0]:
        st.markdown("**Weather**")
        st.info(dest.get("weather_forecast", "N/A"))
    with cols[1]:
        st.markdown("**Visa Info**")
        st.info(dest.get("visa_info", "N/A"))
    with cols[2]:
        st.markdown("**Safety**")
        st.info(dest.get("safety_notes", "N/A"))
    st.markdown("</div>", unsafe_allow_html=True)

    # Culture & customs
    c1, c2 = st.columns(2)
    with c1:
        st.markdown("### Culture Tips")
        for tip in dest.get("culture_tips", []):
            st.markdown(f"- {tip}")
    with c2:
        st.markdown("### Local Customs")
        for custom in dest.get("local_customs", []):
            st.markdown(f"- {custom}")

    st.markdown("### Money & Tipping")
    st.info(dest.get("money_tips", "N/A"))


def render_itinerary(itin):
    st.markdown("## Day-by-Day Itinerary")

    for day_data in itin.get("days", []):
        day_num = day_data.get("day", "?")
        day_title = day_data.get("title", "")
        with st.expander(f"Day {day_num}: {day_title}", expanded=(day_num == 1)):
            mc, ac, ec = st.columns(3)

            with mc:
                st.markdown("**Morning**")
                m = day_data.get("morning", {})
                if m:
                    st.markdown(f"*{m.get('activity', '')}*")
                    st.caption(f"{m.get('location', '')} -- {m.get('duration', '')}")
                    if m.get("tip"):
                        st.info(f"Tip: {m['tip']}")

                st.markdown("**Lunch**")
                l = day_data.get("lunch", {})
                if l:
                    st.markdown(f"*{l.get('restaurant', '')}* ({l.get('cuisine', '')})")
                    st.caption(f"Price: {l.get('price_range', '')}")
                    if l.get("tip"):
                        st.info(f"Tip: {l['tip']}")

            with ac:
                st.markdown("**Afternoon**")
                a = day_data.get("afternoon", {})
                if a:
                    st.markdown(f"*{a.get('activity', '')}*")
                    st.caption(f"{a.get('location', '')} -- {a.get('duration', '')}")
                    if a.get("tip"):
                        st.info(f"Tip: {a['tip']}")

                st.markdown("**Dinner**")
                d = day_data.get("dinner", {})
                if d:
                    st.markdown(f"*{d.get('restaurant', '')}* ({d.get('cuisine', '')})")
                    st.caption(f"Price: {d.get('price_range', '')}")
                    if d.get("tip"):
                        st.info(f"Tip: {d['tip']}")

            with ec:
                st.markdown("**Evening**")
                e = day_data.get("evening", {})
                if e:
                    st.markdown(f"*{e.get('activity', '')}*")
                    st.caption(f"{e.get('location', '')} -- {e.get('duration', '')}")
                    if e.get("tip"):
                        st.info(f"Tip: {e['tip']}")

                st.markdown("**Transport**")
                st.caption(day_data.get("transport_notes", ""))


def render_budget(budget, travelers):
    st.markdown("## Budget Breakdown")
    st.caption(budget.get("currency_note", ""))

    categories = [
        ("Flights", "flights"),
        ("Accommodation", "accommodation"),
        ("Food & Drink", "food"),
        ("Activities & Tours", "activities"),
        ("Local Transport", "transportation"),
        ("Shopping & Misc", "shopping_misc"),
    ]

    cols = st.columns(3)
    for idx, (label, key) in enumerate(categories):
        cat = budget.get(key, {})
        with cols[idx % 3]:
            st.metric(label, f"${cat.get('estimate', 0):,.0f}")
            st.caption(cat.get("notes", ""))

    st.divider()
    t1, t2, t3 = st.columns(3)
    with t1:
        st.metric("Total Estimate", f"${budget.get('total_estimate', 0):,.0f}")
    with t2:
        st.metric("Daily Average", f"${budget.get('daily_average', 0):,.0f}")
    with t3:
        st.metric("Per Person", f"${budget.get('per_person', 0):,.0f}")

    if budget.get("saving_tips"):
        st.markdown("### Money-Saving Tips")
        for tip in budget["saving_tips"]:
            st.markdown(f"- {tip}")


def render_extras(dest, itin):
    c1, c2 = st.columns(2)

    with c1:
        st.markdown("## Packing List")
        packing = itin.get("packing_list", [])
        if packing:
            mid = len(packing) // 2 or 1
            p1, p2 = st.columns(2)
            with p1:
                for item in packing[:mid]:
                    st.checkbox(item, key=f"pack_{item}", value=False)
            with p2:
                for item in packing[mid:]:
                    st.checkbox(item, key=f"pack_{item}", value=False)

    with c2:
        st.markdown("## Useful Phrases")
        phrases = dest.get("useful_phrases", [])
        if phrases:
            for p in phrases:
                st.markdown(
                    f"**{p.get('phrase', '')}** -- *{p.get('translation', '')}* "
                    f"({p.get('pronunciation', '')})"
                )

    st.markdown("## Pro Tips")
    tips = dest.get("pro_tips", [])
    if tips:
        for tip in tips:
            st.success(tip)


# ---------------------------------------------------------------------------
# Build markdown export
# ---------------------------------------------------------------------------

def build_markdown(trip, results):
    dest = results["destination"]
    itin = results["itinerary"]
    budget = results["budget"]

    lines = [
        f"# Trip Plan: {trip['destination']}",
        f"**Dates:** {trip['start_date']} to {trip['end_date']} ({trip['num_days']} days)  ",
        f"**Travelers:** {trip['travelers']}  ",
        f"**Style:** {trip['travel_style']} | **Budget:** {trip['budget_level']}  ",
        f"**Interests:** {', '.join(trip['interests'])}  ",
        "",
        "---",
        "",
        "## Destination Overview",
        dest.get("destination_overview", ""),
        "",
        f"**Weather:** {dest.get('weather_forecast', '')}  ",
        f"**Visa:** {dest.get('visa_info', '')}  ",
        f"**Safety:** {dest.get('safety_notes', '')}  ",
        f"**Money:** {dest.get('money_tips', '')}  ",
        "",
        "### Culture Tips",
    ]
    for tip in dest.get("culture_tips", []):
        lines.append(f"- {tip}")
    lines += ["", "### Local Customs"]
    for c in dest.get("local_customs", []):
        lines.append(f"- {c}")

    lines += ["", "---", "", "## Day-by-Day Itinerary", ""]
    for day in itin.get("days", []):
        lines.append(f"### Day {day.get('day', '?')}: {day.get('title', '')}")
        for period, label in [
            ("morning", "Morning"),
            ("lunch", "Lunch"),
            ("afternoon", "Afternoon"),
            ("dinner", "Dinner"),
            ("evening", "Evening"),
        ]:
            block = day.get(period, {})
            if not block:
                continue
            if "activity" in block:
                lines.append(
                    f"- **{label}:** {block.get('activity', '')} "
                    f"@ {block.get('location', '')} ({block.get('duration', '')})"
                )
            elif "restaurant" in block:
                lines.append(
                    f"- **{label}:** {block.get('restaurant', '')} "
                    f"-- {block.get('cuisine', '')} ({block.get('price_range', '')})"
                )
            if block.get("tip"):
                lines.append(f"  - *Tip: {block['tip']}*")
        lines.append(f"- **Transport:** {day.get('transport_notes', '')}")
        lines.append("")

    lines += ["---", "", "## Budget Breakdown", ""]
    lines.append(f"*{budget.get('currency_note', '')}*")
    lines.append("")
    lines.append("| Category | Estimate |")
    lines.append("|----------|----------|")
    for label, key in [
        ("Flights", "flights"),
        ("Accommodation", "accommodation"),
        ("Food", "food"),
        ("Activities", "activities"),
        ("Transport", "transportation"),
        ("Shopping/Misc", "shopping_misc"),
    ]:
        cat = budget.get(key, {})
        lines.append(f"| {label} | ${cat.get('estimate', 0):,.0f} |")
    lines.append(f"| **TOTAL** | **${budget.get('total_estimate', 0):,.0f}** |")
    lines.append("")
    lines.append(f"Daily average: ${budget.get('daily_average', 0):,.0f} | Per person: ${budget.get('per_person', 0):,.0f}")

    if budget.get("saving_tips"):
        lines += ["", "### Saving Tips"]
        for t in budget["saving_tips"]:
            lines.append(f"- {t}")

    lines += ["", "---", "", "## Packing List"]
    for item in itin.get("packing_list", []):
        lines.append(f"- [ ] {item}")

    phrases = dest.get("useful_phrases", [])
    if phrases:
        lines += ["", "## Useful Phrases"]
        for p in phrases:
            lines.append(
                f"- **{p.get('phrase', '')}** -- {p.get('translation', '')} "
                f"({p.get('pronunciation', '')})"
            )

    tips = dest.get("pro_tips", [])
    if tips:
        lines += ["", "## Pro Tips"]
        for t in tips:
            lines.append(f"- {t}")

    lines += [
        "",
        "---",
        f"*Generated by AI Travel Planner on {datetime.now().strftime('%Y-%m-%d %H:%M')}*",
    ]
    return "\n".join(lines)


# ---------------------------------------------------------------------------
# Save trip plan to disk
# ---------------------------------------------------------------------------

def save_trip(trip, results, markdown):
    filename = (
        f"{trip['destination'].replace(' ', '_')}_{trip['start_date']}.json"
    )
    filepath = os.path.join(TRIP_PLANS_DIR, filename)
    payload = {
        "trip": trip,
        "results": results,
        "markdown": markdown,
        "created_at": datetime.now().isoformat(),
    }
    with open(filepath, "w") as f:
        json.dump(payload, f, indent=2)
    return filepath


# ---------------------------------------------------------------------------
# Sidebar
# ---------------------------------------------------------------------------

with st.sidebar:
    st.image(
        "https://em-content.zobj.net/source/twitter/376/globe-showing-americas_1f30e.png",
        width=80,
    )
    st.title("AI Travel Planner")
    st.caption("Multi-agent trip planning powered by AI")

    st.divider()
    api_key = st.text_input("OpenRouter API Key", type="password", help="Your OpenRouter API key (openrouter.ai)")
    model = st.selectbox("Model", ["anthropic/claude-sonnet-4.6", "anthropic/claude-opus-4.6", "openai/gpt-5.4", "openai/gpt-5.4-mini", "google/gemini-3-flash-preview"], index=0)

    st.divider()
    st.markdown("### Trip History")
    history_files = sorted(
        [f for f in os.listdir(TRIP_PLANS_DIR) if f.endswith(".json")],
        reverse=True,
    )
    if history_files:
        for hf in history_files[:10]:
            name = hf.replace("_", " ").replace(".json", "")
            if st.button(f"Load: {name}", key=f"hist_{hf}", use_container_width=True):
                with open(os.path.join(TRIP_PLANS_DIR, hf)) as fp:
                    loaded = json.load(fp)
                st.session_state.plan_result = loaded["results"]
                st.session_state.markdown_export = loaded.get("markdown", "")
                st.session_state["_loaded_trip"] = loaded["trip"]
                st.rerun()
    else:
        st.caption("No saved trips yet. Plan one!")

# ---------------------------------------------------------------------------
# Main content
# ---------------------------------------------------------------------------

app_header("AI Travel Planner", "Three AI agents collaborate to create your perfect trip itinerary", "creative")

# Trip input form
with st.form("trip_form"):
    st.markdown("### Trip Details")

    col1, col2 = st.columns(2)
    with col1:
        destination = st.text_input(
            "Destination",
            placeholder="e.g. Tokyo, Japan",
            help="City, country, or region",
        )
        start_date = st.date_input("Start date", value=date(2026, 5, 1))
        travelers = st.number_input("Number of travelers", 1, 20, 2)
        budget_level = st.selectbox("Budget level", BUDGET_LEVELS, index=1)
    with col2:
        travel_style = st.selectbox("Travel style", TRAVEL_STYLES, index=1)
        end_date = st.date_input("End date", value=date(2026, 5, 7))
        interests = st.multiselect("Interests", INTERESTS, default=["Food", "History", "Architecture"])
        special_reqs = st.text_input(
            "Special requirements",
            placeholder="Dietary needs, accessibility, etc.",
        )

    submitted = st.form_submit_button("Plan My Trip", type="primary", use_container_width=True)

# ---------------------------------------------------------------------------
# Run agents on submit
# ---------------------------------------------------------------------------

if submitted:
    if not api_key:
        st.error("Please enter your OpenRouter API key in the sidebar.")
        st.stop()
    if not destination:
        st.error("Please enter a destination.")
        st.stop()
    if end_date <= start_date:
        st.error("End date must be after start date.")
        st.stop()

    num_days = (end_date - start_date).days
    trip = {
        "destination": destination,
        "start_date": str(start_date),
        "end_date": str(end_date),
        "num_days": num_days,
        "travelers": travelers,
        "budget_level": budget_level,
        "travel_style": travel_style,
        "interests": interests,
        "special_reqs": special_reqs,
    }

    client = OpenAI(api_key=api_key, base_url="https://openrouter.ai/api/v1")

    try:
        results = run_agents(client, model, trip)
        st.session_state.plan_result = results
        md = build_markdown(trip, results)
        st.session_state.markdown_export = md
        save_trip(trip, results, md)
        st.balloons()
    except Exception as e:
        st.error(f"Something went wrong: {e}")
        st.stop()

# ---------------------------------------------------------------------------
# Render results
# ---------------------------------------------------------------------------

if st.session_state.plan_result:
    results = st.session_state.plan_result
    dest = results.get("destination", {})
    itin = results.get("itinerary", {})
    budget = results.get("budget", {})

    # Try to get travelers count from loaded trip or form
    loaded_trip = st.session_state.get("_loaded_trip")
    trav_count = loaded_trip["travelers"] if loaded_trip else travelers if "travelers" in dir() else 2

    st.divider()

    render_overview(dest)
    st.divider()
    render_itinerary(itin)
    st.divider()
    render_budget(budget, trav_count)
    st.divider()
    render_extras(dest, itin)

    # Export
    if st.session_state.markdown_export:
        st.divider()
        st.download_button(
            label="Download Trip Plan (Markdown)",
            data=st.session_state.markdown_export,
            file_name="trip_plan.md",
            mime="text/markdown",
            use_container_width=True,
        )
