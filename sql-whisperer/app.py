"""
SQL Whisperer - Translate between English and SQL using LLMs.
Built by Jaswanthi Boyapati.
"""

import os
import re
import streamlit as st
from openai import OpenAI
from dotenv import load_dotenv
from sample_schemas import SCHEMAS

load_dotenv()

# ---------------------------------------------------------------------------
# Page config & custom CSS
# ---------------------------------------------------------------------------

st.set_page_config(
    page_title="SQL Whisperer",
    page_icon="database",
    layout="wide",
)

CUSTOM_CSS = """
<style>
/* ---------- Google Fonts ---------- */
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&family=JetBrains+Mono:wght@400;500;600;700&family=Space+Grotesk:wght@400;500;600;700&display=swap');

/* ---------- Global dark overrides ---------- */
:root {
    --accent: #06B6D4;
    --accent-blue: #3B82F6;
    --accent-dim: #0891B2;
    --bg-dark: #080810;
    --surface: #0f1219;
    --surface-glass: rgba(15, 18, 25, 0.75);
    --border: #1e293b;
    --border-glow: rgba(6, 182, 212, 0.3);
    --text-primary: #E6EDF3;
    --text-secondary: #64748b;
    --amber: #F59E0B;
    --amber-dim: rgba(245, 158, 11, 0.1);
    --green: #10B981;
    --orange: #F97316;
}

/* ---------- App background with data-grid pattern ---------- */
.stApp, [data-testid="stAppViewContainer"] {
    background-color: var(--bg-dark) !important;
    background-image:
        repeating-linear-gradient(0deg, transparent, transparent 59px, rgba(59,130,246,0.04) 59px, rgba(59,130,246,0.04) 60px),
        repeating-linear-gradient(90deg, transparent, transparent 59px, rgba(59,130,246,0.04) 59px, rgba(59,130,246,0.04) 60px) !important;
}

[data-testid="stHeader"] {
    background: transparent !important;
}

/* ---------- Typography ---------- */
html, body, [class*="css"], .stMarkdown, p, span, label, .stTextInput label, .stTextArea label, .stSelectbox label {
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif !important;
    color: var(--text-primary);
}

h1, h2, h3, h4, h5, h6, .stMarkdown h1, .stMarkdown h2, .stMarkdown h3, .stMarkdown h4 {
    font-family: 'Space Grotesk', 'Inter', sans-serif !important;
    color: var(--text-primary) !important;
}

/* ---------- Sidebar ---------- */
section[data-testid="stSidebar"] {
    background-color: #0a0a18 !important;
    border-right: 1px solid var(--border) !important;
}

section[data-testid="stSidebar"] .stMarkdown h3,
section[data-testid="stSidebar"] .stMarkdown h4 {
    font-family: 'Space Grotesk', sans-serif !important;
    color: var(--accent) !important;
    font-size: 0.95rem;
    text-transform: uppercase;
    letter-spacing: 0.08em;
}

/* Sidebar history expander as cards */
section[data-testid="stSidebar"] [data-testid="stExpander"] {
    background: var(--surface) !important;
    border: 1px solid var(--border) !important;
    border-radius: 10px !important;
    margin-bottom: 0.5rem !important;
    transition: all 0.3s ease !important;
}

section[data-testid="stSidebar"] [data-testid="stExpander"]:hover {
    border-color: var(--border-glow) !important;
    box-shadow: 0 0 15px rgba(6,182,212,0.08) !important;
}

/* ---------- SQL code blocks (editor feel) ---------- */
code, pre, .stCodeBlock {
    font-family: 'JetBrains Mono', 'Fira Code', 'Cascadia Code', monospace !important;
}

.stCodeBlock, [data-testid="stCodeBlock"] {
    border-radius: 12px !important;
    overflow: hidden !important;
}

.stCodeBlock pre, [data-testid="stCodeBlock"] pre {
    background: #0d1117 !important;
    border: 1px solid #1e293b !important;
    border-radius: 12px !important;
    padding: 1.2rem 1rem 1.2rem 1rem !important;
    border-left: 3px solid var(--accent) !important;
    box-shadow: inset 0 0 30px rgba(0,0,0,0.3) !important;
}

.stCodeBlock code, [data-testid="stCodeBlock"] code {
    font-size: 0.88rem !important;
    line-height: 1.7 !important;
    letter-spacing: 0.02em !important;
}

/* ---------- Buttons: cyan gradient with glow ---------- */
div.stButton > button {
    background: linear-gradient(135deg, #06B6D4, #3B82F6) !important;
    color: white !important;
    border: none !important;
    border-radius: 12px !important;
    padding: 0.65rem 1.5rem !important;
    font-family: 'Inter', sans-serif !important;
    font-weight: 600 !important;
    font-size: 0.95rem !important;
    letter-spacing: 0.02em !important;
    transition: all 0.3s ease !important;
    box-shadow: 0 4px 15px rgba(6,182,212,0.2) !important;
}
div.stButton > button:hover {
    background: linear-gradient(135deg, #0891B2, #2563EB) !important;
    color: white !important;
    box-shadow: 0 6px 25px rgba(6,182,212,0.35) !important;
    transform: translateY(-1px) !important;
}

/* ---------- Tab styling: uppercase with cyan underline ---------- */
button[data-baseweb="tab"] {
    font-family: 'Space Grotesk', sans-serif !important;
    font-size: 0.9rem !important;
    font-weight: 600 !important;
    text-transform: uppercase !important;
    letter-spacing: 0.1em !important;
    color: var(--text-secondary) !important;
    transition: all 0.3s ease !important;
    padding-bottom: 0.8rem !important;
}

button[data-baseweb="tab"]:hover {
    color: var(--accent) !important;
}

button[data-baseweb="tab"][aria-selected="true"] {
    color: var(--accent) !important;
}

[data-baseweb="tab-highlight"] {
    background-color: var(--accent) !important;
    height: 3px !important;
    border-radius: 3px 3px 0 0 !important;
}

[data-baseweb="tab-border"] {
    background-color: var(--border) !important;
}

/* ---------- Input areas ---------- */
.stTextInput input, .stTextArea textarea {
    background-color: #111827 !important;
    border: 1.5px solid var(--border) !important;
    border-radius: 12px !important;
    color: var(--text-primary) !important;
    font-family: 'Inter', sans-serif !important;
    transition: all 0.3s ease !important;
    padding: 0.7rem 1rem !important;
}

.stTextInput input:focus, .stTextArea textarea:focus {
    border-color: var(--accent) !important;
    box-shadow: 0 0 0 3px rgba(6,182,212,0.15), 0 0 20px rgba(6,182,212,0.1) !important;
}

/* SQL input areas use mono font */
.stTextArea textarea {
    font-family: 'JetBrains Mono', monospace !important;
    font-size: 0.88rem !important;
    line-height: 1.6 !important;
}

/* ---------- Selectbox / dropdown ---------- */
.stSelectbox [data-baseweb="select"] {
    border-radius: 12px !important;
}

.stSelectbox [data-baseweb="select"] > div {
    background-color: #111827 !important;
    border: 1.5px solid var(--border) !important;
    border-radius: 12px !important;
    transition: all 0.3s ease !important;
}

.stSelectbox [data-baseweb="select"] > div:hover,
.stSelectbox [data-baseweb="select"] > div:focus-within {
    border-color: var(--accent) !important;
    box-shadow: 0 0 0 3px rgba(6,182,212,0.12) !important;
}

/* ---------- Schema visualisation cards: dark glass ---------- */
.schema-card {
    background: var(--surface-glass);
    backdrop-filter: blur(12px);
    -webkit-backdrop-filter: blur(12px);
    border: 1px solid var(--border);
    border-radius: 12px;
    padding: 0;
    margin-bottom: 0.85rem;
    overflow: hidden;
    transition: all 0.3s ease;
}
.schema-card:hover {
    border-color: rgba(6,182,212,0.3);
    box-shadow: 0 4px 20px rgba(6,182,212,0.08);
}
.schema-card h4 {
    background: linear-gradient(135deg, rgba(6,182,212,0.15), rgba(59,130,246,0.1));
    color: var(--accent);
    margin: 0;
    padding: 0.6rem 1rem;
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.92rem;
    font-weight: 600;
    letter-spacing: 0.02em;
    border-bottom: 1px solid var(--border);
}
.schema-card ul {
    margin: 0;
    padding: 0.6rem 1rem;
    list-style: none;
}
.schema-card li {
    color: var(--text-secondary);
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.82rem;
    padding: 0.25rem 0;
    display: flex;
    align-items: center;
    gap: 0.5rem;
}

/* ---------- Type badges for schema columns ---------- */
.type-badge {
    display: inline-block;
    padding: 0.1rem 0.5rem;
    border-radius: 20px;
    font-size: 0.68rem;
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: 0.05em;
}
.type-int { background: rgba(59,130,246,0.15); color: #60A5FA; }
.type-varchar, .type-text, .type-char { background: rgba(16,185,129,0.15); color: #34D399; }
.type-date, .type-timestamp, .type-datetime { background: rgba(168,85,247,0.15); color: #C084FC; }
.type-decimal, .type-float, .type-numeric, .type-real, .type-double { background: rgba(249,115,22,0.15); color: #FB923C; }
.type-boolean, .type-bool { background: rgba(236,72,153,0.15); color: #F472B6; }
.type-default { background: rgba(100,116,139,0.15); color: #94A3B8; }

/* ---------- Explanation section: glass card with gradient border ---------- */
.stMarkdown h4 {
    font-family: 'Space Grotesk', sans-serif !important;
    font-size: 1.1rem !important;
    font-weight: 600 !important;
    color: var(--text-primary) !important;
}

/* Numbered explanation steps - style ordered lists */
.stMarkdown ol {
    counter-reset: step-counter;
    list-style: none;
    padding-left: 0;
}

.stMarkdown ol li {
    background: var(--surface-glass);
    border: 1px solid var(--border);
    border-left: 3px solid transparent;
    border-image: linear-gradient(to bottom, #3B82F6, #06B6D4) 1;
    border-image-slice: 1;
    border-radius: 0 10px 10px 0;
    padding: 0.7rem 1rem;
    margin-bottom: 0.5rem;
    font-size: 0.9rem;
    line-height: 1.6;
    transition: all 0.3s ease;
}

.stMarkdown ol li:hover {
    background: rgba(6,182,212,0.04);
    border-color: rgba(6,182,212,0.2);
}

/* ---------- Performance tips: amber-bordered ---------- */
.perf-tip-card {
    background: var(--amber-dim);
    border: 1px solid rgba(245,158,11,0.25);
    border-left: 3px solid var(--amber);
    border-radius: 0 12px 12px 0;
    padding: 1rem 1.2rem;
    margin-bottom: 0.5rem;
}
.perf-tip-card p {
    margin: 0;
    font-size: 0.9rem;
    color: var(--text-primary);
    line-height: 1.6;
}

/* ---------- Expander styling ---------- */
[data-testid="stExpander"] {
    background: var(--surface) !important;
    border: 1px solid var(--border) !important;
    border-radius: 12px !important;
    transition: all 0.3s ease !important;
}

[data-testid="stExpander"]:hover {
    border-color: rgba(6,182,212,0.2) !important;
}

/* ---------- Divider ---------- */
hr {
    border-color: var(--border) !important;
    opacity: 0.5;
}

/* ---------- Info / Warning / Error boxes ---------- */
[data-testid="stAlert"] {
    border-radius: 12px !important;
    border: none !important;
}

/* ---------- Spinner ---------- */
.stSpinner > div {
    border-top-color: var(--accent) !important;
}

/* ---------- Scrollbar ---------- */
::-webkit-scrollbar { width: 6px; height: 6px; }
::-webkit-scrollbar-track { background: var(--bg-dark); }
::-webkit-scrollbar-thumb { background: var(--border); border-radius: 3px; }
::-webkit-scrollbar-thumb:hover { background: var(--accent-dim); }

/* ---------- Caption / Footer ---------- */
.stCaption, caption {
    color: var(--text-secondary) !important;
    font-size: 0.8rem !important;
}

/* ---------- Header banner ---------- */
.header-banner {
    text-align: center;
    padding: 2rem 0 1.5rem 0;
}
.header-title {
    font-family: 'Space Grotesk', sans-serif;
    font-size: 2.6rem;
    font-weight: 700;
    background: linear-gradient(135deg, #06B6D4, #3B82F6);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
    margin-bottom: 0.2rem;
    line-height: 1.2;
}
.header-icon {
    font-size: 2rem;
    margin-bottom: 0.3rem;
    display: block;
}
.header-sub {
    color: #64748b;
    font-family: 'Inter', sans-serif;
    font-size: 1.05rem;
    margin-top: 0;
    font-weight: 400;
    letter-spacing: 0.02em;
}
</style>
"""
st.markdown(CUSTOM_CSS, unsafe_allow_html=True)

# ---------------------------------------------------------------------------
# Session state helpers
# ---------------------------------------------------------------------------

if "history" not in st.session_state:
    st.session_state.history = []


def add_to_history(mode: str, input_text: str, output_text: str):
    st.session_state.history.insert(
        0,
        {"mode": mode, "input": input_text[:120], "output": output_text[:200]},
    )
    # Keep last 20
    st.session_state.history = st.session_state.history[:20]


# ---------------------------------------------------------------------------
# OpenAI helper
# ---------------------------------------------------------------------------

def get_client() -> OpenAI | None:
    api_key = os.getenv("OPENAI_API_KEY") or st.session_state.get("api_key")
    if not api_key:
        return None
    return OpenAI(api_key=api_key)


def call_llm(system_prompt: str, user_prompt: str) -> str:
    client = get_client()
    if client is None:
        return "ERROR: No OpenAI API key configured. Add it in the sidebar."
    try:
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            temperature=0.2,
            max_tokens=2048,
        )
        return response.choices[0].message.content
    except Exception as e:
        return f"ERROR: {e}"


# ---------------------------------------------------------------------------
# Prompt builders
# ---------------------------------------------------------------------------

def english_to_sql_prompt(schema: str, dialect: str) -> str:
    return f"""You are an expert SQL engineer. Given a database schema and a natural language question, generate a correct SQL query in the {dialect} dialect.

Rules:
- Output ONLY the following three sections, using the exact headers shown.
- Do NOT include any other text, greetings, or commentary.

### SQL
<the query, nothing else>

### Explanation
<a numbered step-by-step explanation of what each part of the query does>

### Performance Tips
<2-3 concrete indexing or rewrite suggestions>

Database schema:
{schema}"""


def sql_to_english_prompt() -> str:
    return """You are an expert SQL engineer. Given an SQL query, explain what it does in clear, plain English that a non-technical stakeholder could understand.

Rules:
- Output ONLY the following two sections, using the exact headers shown.
- Do NOT include any other text, greetings, or commentary.

### Plain English Explanation
<a clear paragraph explaining the query>

### Step-by-Step Breakdown
<a numbered list breaking the query into logical steps>"""


# ---------------------------------------------------------------------------
# Schema parser for visualisation
# ---------------------------------------------------------------------------

def parse_schema(schema_text: str) -> list[dict]:
    """Very small regex parser to extract table and column names."""
    tables = []
    # Split on CREATE TABLE
    parts = re.split(r"CREATE\s+TABLE\s+", schema_text, flags=re.IGNORECASE)
    for part in parts[1:]:
        match = re.match(r"(\w+)\s*\(", part)
        if not match:
            continue
        table_name = match.group(1)
        # Grab column names (first word of each line inside parens)
        body = part[part.index("(") + 1:]
        cols = []
        for line in body.split("\n"):
            line = line.strip().rstrip(",")
            if not line or line.startswith(")") or line.startswith("--"):
                continue
            # Skip constraints
            first_word = line.split()[0].upper() if line.split() else ""
            if first_word in (
                "PRIMARY", "UNIQUE", "CHECK", "FOREIGN", "CONSTRAINT", "INDEX",
            ):
                continue
            col_name = line.split()[0]
            col_type = line.split()[1] if len(line.split()) > 1 else ""
            cols.append(f"{col_name} {col_type}")
        tables.append({"name": table_name, "columns": cols})
    return tables


# ---------------------------------------------------------------------------
# Sidebar
# ---------------------------------------------------------------------------

with st.sidebar:
    st.markdown("### Settings")

    # API key input
    stored_key = os.getenv("OPENAI_API_KEY", "")
    api_key_input = st.text_input(
        "OpenAI API Key",
        value=stored_key,
        type="password",
        help="Stored only in session memory.",
    )
    if api_key_input:
        st.session_state["api_key"] = api_key_input

    st.divider()
    st.markdown("### Query History")
    if not st.session_state.history:
        st.caption("No queries yet.")
    for idx, item in enumerate(st.session_state.history):
        direction = "EN -> SQL" if item["mode"] == "english_to_sql" else "SQL -> EN"
        with st.expander(f"{direction}: {item['input'][:50]}...", expanded=False):
            st.markdown(f"**Input:** {item['input']}")
            st.markdown(f"**Output:** {item['output']}")

    if st.session_state.history:
        if st.button("Clear History"):
            st.session_state.history = []
            st.rerun()

# ---------------------------------------------------------------------------
# Header
# ---------------------------------------------------------------------------

st.markdown(
    '<div class="header-banner">'
    '<span class="header-icon">&#128450;</span>'
    '<p class="header-title">SQL Whisperer</p>'
    '<p class="header-sub">Talk to your database in English</p>'
    '</div>',
    unsafe_allow_html=True,
)

# ---------------------------------------------------------------------------
# Tabs
# ---------------------------------------------------------------------------

tab_en_sql, tab_sql_en = st.tabs(["English -> SQL", "SQL -> English"])

# ========================  English -> SQL  =================================
with tab_en_sql:
    col_input, col_output = st.columns([1, 1], gap="large")

    with col_input:
        st.markdown("#### 1. Provide your schema")

        sample_choice = st.selectbox(
            "Load a sample schema",
            ["-- Custom --"] + list(SCHEMAS.keys()),
            key="sample_choice_en",
        )

        default_schema = ""
        if sample_choice != "-- Custom --":
            default_schema = SCHEMAS[sample_choice]["schema"]

        schema_text = st.text_area(
            "CREATE TABLE statements or description",
            value=default_schema,
            height=220,
            key="schema_en",
        )

        # Schema visualisation
        if schema_text.strip():
            tables = parse_schema(schema_text)
            if tables:
                with st.expander("Schema visualisation", expanded=True):
                    vis_cols = st.columns(min(len(tables), 3))
                    for i, tbl in enumerate(tables):
                        with vis_cols[i % 3]:
                            cols_html = ""
                            for c in tbl["columns"]:
                                parts = c.split()
                                col_name = parts[0] if parts else c
                                col_type_raw = parts[1] if len(parts) > 1 else ""
                                col_type_clean = re.sub(r"[^a-zA-Z]", "", col_type_raw).upper()
                                type_class_map = {
                                    "INT": "type-int", "INTEGER": "type-int", "BIGINT": "type-int",
                                    "SMALLINT": "type-int", "SERIAL": "type-int",
                                    "VARCHAR": "type-varchar", "TEXT": "type-text", "CHAR": "type-char",
                                    "DATE": "type-date", "TIMESTAMP": "type-timestamp", "DATETIME": "type-datetime",
                                    "DECIMAL": "type-decimal", "FLOAT": "type-float", "NUMERIC": "type-numeric",
                                    "REAL": "type-real", "DOUBLE": "type-double",
                                    "BOOLEAN": "type-boolean", "BOOL": "type-bool",
                                }
                                badge_cls = type_class_map.get(col_type_clean, "type-default")
                                type_badge = f'<span class="type-badge {badge_cls}">{col_type_raw}</span>' if col_type_raw else ""
                                cols_html += f"<li>{col_name} {type_badge}</li>"
                            st.markdown(
                                f'<div class="schema-card">'
                                f'<h4>&#9649; {tbl["name"]}</h4>'
                                f"<ul>{cols_html}</ul></div>",
                                unsafe_allow_html=True,
                            )

        st.markdown("#### 2. Ask your question")

        # Sample queries
        sample_queries = []
        if sample_choice != "-- Custom --":
            sample_queries = SCHEMAS[sample_choice]["queries"]

        sample_q = st.selectbox(
            "Try a sample question",
            ["-- Type your own --"] + sample_queries,
            key="sample_q",
        )

        default_q = "" if sample_q == "-- Type your own --" else sample_q
        question = st.text_area(
            "Natural language query",
            value=default_q,
            height=80,
            key="question_en",
        )

        dialect = st.selectbox(
            "SQL Dialect",
            ["PostgreSQL", "MySQL", "SQLite", "BigQuery", "Snowflake"],
            key="dialect_en",
        )

        generate_btn = st.button("Generate SQL", key="gen_sql", use_container_width=True)

    with col_output:
        st.markdown("#### Generated SQL")

        if generate_btn:
            if not schema_text.strip():
                st.warning("Please provide a database schema first.")
            elif not question.strip():
                st.warning("Please enter a question.")
            else:
                with st.spinner("Thinking..."):
                    sys_prompt = english_to_sql_prompt(schema_text, dialect)
                    result = call_llm(sys_prompt, question)

                if result.startswith("ERROR"):
                    st.error(result)
                else:
                    add_to_history("english_to_sql", question, result)

                    # Parse sections
                    sql_match = re.search(
                        r"###\s*SQL\s*\n+```(?:sql)?\n?(.*?)```",
                        result,
                        re.DOTALL,
                    )
                    if not sql_match:
                        sql_match = re.search(
                            r"###\s*SQL\s*\n+(.*?)(?=###|$)",
                            result,
                            re.DOTALL,
                        )

                    explanation_match = re.search(
                        r"###\s*Explanation\s*\n+(.*?)(?=###|$)",
                        result,
                        re.DOTALL,
                    )
                    tips_match = re.search(
                        r"###\s*Performance Tips\s*\n+(.*?)(?=###|$)",
                        result,
                        re.DOTALL,
                    )

                    sql_code = sql_match.group(1).strip() if sql_match else result
                    explanation = (
                        explanation_match.group(1).strip() if explanation_match else ""
                    )
                    tips = tips_match.group(1).strip() if tips_match else ""

                    st.code(sql_code, language="sql")

                    # Copy helper (Streamlit doesn't have a native copy button for code)
                    st.text_input(
                        "Copy the SQL above",
                        value=sql_code,
                        key="copy_sql",
                        label_visibility="collapsed",
                    )

                    if explanation:
                        st.markdown("#### Step-by-Step Explanation")
                        st.markdown(explanation)

                    if tips:
                        st.markdown("#### &#128161; Performance Tips")
                        st.markdown(
                            f'<div class="perf-tip-card"><p>{tips}</p></div>',
                            unsafe_allow_html=True,
                        )
        else:
            st.info("Configure your schema and ask a question, then click **Generate SQL**.")


# ========================  SQL -> English  =================================
with tab_sql_en:
    col_in2, col_out2 = st.columns([1, 1], gap="large")

    with col_in2:
        st.markdown("#### Paste your SQL query")

        sql_input = st.text_area(
            "SQL query",
            height=260,
            placeholder="SELECT u.name, COUNT(o.order_id) ...",
            key="sql_input",
        )

        explain_btn = st.button(
            "Explain SQL", key="explain_sql", use_container_width=True
        )

    with col_out2:
        st.markdown("#### Plain English Explanation")

        if explain_btn:
            if not sql_input.strip():
                st.warning("Please paste an SQL query.")
            else:
                with st.spinner("Translating..."):
                    sys_prompt = sql_to_english_prompt()
                    result = call_llm(sys_prompt, sql_input)

                if result.startswith("ERROR"):
                    st.error(result)
                else:
                    add_to_history("sql_to_english", sql_input, result)

                    explanation_match = re.search(
                        r"###\s*Plain English Explanation\s*\n+(.*?)(?=###|$)",
                        result,
                        re.DOTALL,
                    )
                    breakdown_match = re.search(
                        r"###\s*Step-by-Step Breakdown\s*\n+(.*?)(?=###|$)",
                        result,
                        re.DOTALL,
                    )

                    explanation = (
                        explanation_match.group(1).strip()
                        if explanation_match
                        else result
                    )
                    breakdown = (
                        breakdown_match.group(1).strip() if breakdown_match else ""
                    )

                    st.markdown(explanation)

                    if breakdown:
                        st.markdown("#### Step-by-Step Breakdown")
                        st.markdown(breakdown)
        else:
            st.info("Paste any SQL query and click **Explain SQL** to get a plain English translation.")

# ---------------------------------------------------------------------------
# Footer
# ---------------------------------------------------------------------------
st.divider()
st.caption("Built by Jaswanthi Boyapati | Powered by OpenAI")
