"""
AI Finance & Investment Agent
Natural language stock analysis powered by real YFinance data + GPT-4o.
Inspired by awesome-llm-apps investment agent.
"""

import os
import sys
import streamlit as st
import yfinance as yf
import plotly.graph_objects as go
import plotly.express as px
import pandas as pd
import numpy as np
from openai import OpenAI
from datetime import datetime, timedelta
import json

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from shared_theme import inject_theme, app_header

# ---------------------------------------------------------------------------
# Page config & custom CSS
# ---------------------------------------------------------------------------

st.set_page_config(
    page_title="AI Finance Agent",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="expanded",
)

inject_theme()

# ---------------------------------------------------------------------------
# Session state defaults
# ---------------------------------------------------------------------------

if "chat_history" not in st.session_state:
    st.session_state.chat_history = []
if "watchlist" not in st.session_state:
    st.session_state.watchlist = ["AAPL", "GOOGL", "MSFT", "NVDA", "TSLA"]

# ---------------------------------------------------------------------------
# Sidebar
# ---------------------------------------------------------------------------

with st.sidebar:
    st.markdown("## AI Finance Agent")
    st.caption("Real market data + AI analysis")
    st.divider()

    api_key = st.text_input("OpenRouter API Key", type="password", help="Your OpenRouter API key (openrouter.ai)")
    if api_key:
        st.success("API key set")

    st.divider()
    st.markdown("### Watchlist")
    new_ticker = st.text_input("Add ticker", placeholder="e.g. AMZN")
    if new_ticker and st.button("Add"):
        ticker_upper = new_ticker.upper().strip()
        if ticker_upper not in st.session_state.watchlist:
            st.session_state.watchlist.append(ticker_upper)

    for t in st.session_state.watchlist:
        col_a, col_b = st.columns([3, 1])
        with col_a:
            st.write(t)
        with col_b:
            if st.button("x", key=f"rm_{t}"):
                st.session_state.watchlist.remove(t)
                st.rerun()

    st.divider()
    st.caption("Data: Yahoo Finance | AI: OpenRouter")

# ---------------------------------------------------------------------------
# Helper: OpenAI client
# ---------------------------------------------------------------------------

def get_openai_client():
    if not api_key:
        st.warning("Please enter your OpenRouter API key in the sidebar to use AI features.")
        return None
    return OpenAI(api_key=api_key, base_url="https://openrouter.ai/api/v1")


def ask_gpt(prompt: str, system: str = "You are a senior financial analyst. Be concise, data-driven, and insightful.") -> str:
    client = get_openai_client()
    if client is None:
        return ""
    try:
        resp = client.chat.completions.create(
            model="anthropic/claude-sonnet-4.6",
            messages=[
                {"role": "system", "content": system},
                {"role": "user", "content": prompt},
            ],
            temperature=0.4,
            max_tokens=2048,
        )
        return resp.choices[0].message.content
    except Exception as e:
        st.error(f"API error: {e}")
        return ""

# ---------------------------------------------------------------------------
# Helper: yfinance wrappers
# ---------------------------------------------------------------------------

@st.cache_data(ttl=300, show_spinner=False)
def fetch_stock_info(ticker: str) -> dict:
    try:
        stock = yf.Ticker(ticker)
        info = stock.info
        return info
    except Exception:
        return {}


@st.cache_data(ttl=300, show_spinner=False)
def fetch_history(ticker: str, period: str = "1y") -> pd.DataFrame:
    try:
        stock = yf.Ticker(ticker)
        return stock.history(period=period)
    except Exception:
        return pd.DataFrame()


@st.cache_data(ttl=300, show_spinner=False)
def fetch_financials(ticker: str):
    try:
        stock = yf.Ticker(ticker)
        return stock.financials, stock.balance_sheet, stock.cashflow
    except Exception:
        return None, None, None


def fmt_number(n, prefix="$", decimals=2):
    if n is None or (isinstance(n, float) and np.isnan(n)):
        return "N/A"
    abs_n = abs(n)
    sign = "-" if n < 0 else ""
    if abs_n >= 1e12:
        return f"{sign}{prefix}{abs_n/1e12:.{decimals}f}T"
    if abs_n >= 1e9:
        return f"{sign}{prefix}{abs_n/1e9:.{decimals}f}B"
    if abs_n >= 1e6:
        return f"{sign}{prefix}{abs_n/1e6:.{decimals}f}M"
    if abs_n >= 1e3:
        return f"{sign}{prefix}{abs_n/1e3:.{decimals}f}K"
    return f"{sign}{prefix}{abs_n:.{decimals}f}"

# ---------------------------------------------------------------------------
# Chart builders
# ---------------------------------------------------------------------------

CHART_LAYOUT = dict(
    template="plotly_white",
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(0,0,0,0)",
    font=dict(color="#334155", family="DM Sans"),
    margin=dict(l=40, r=40, t=40, b=40),
    xaxis=dict(gridcolor="#e2e8f0", showgrid=True),
    yaxis=dict(gridcolor="#e2e8f0", showgrid=True),
)


def build_candlestick(df: pd.DataFrame, ticker: str):
    fig = go.Figure()
    fig.add_trace(go.Candlestick(
        x=df.index, open=df["Open"], high=df["High"],
        low=df["Low"], close=df["Close"],
        increasing_line_color="#00d672", decreasing_line_color="#ff4757",
        name=ticker,
    ))
    fig.update_layout(
        **CHART_LAYOUT,
        title=f"{ticker} Price",
        xaxis_rangeslider_visible=False,
        height=420,
    )
    return fig


def build_volume(df: pd.DataFrame, ticker: str):
    colors = ["#00d672" if c >= o else "#ff4757" for c, o in zip(df["Close"], df["Open"])]
    fig = go.Figure(go.Bar(x=df.index, y=df["Volume"], marker_color=colors, name="Volume"))
    fig.update_layout(**CHART_LAYOUT, title=f"{ticker} Volume", height=220)
    return fig


def build_pie(labels, values, title=""):
    fig = go.Figure(go.Pie(
        labels=labels, values=values,
        hole=0.45,
        marker=dict(colors=px.colors.qualitative.Set2),
        textinfo="label+percent",
    ))
    fig.update_layout(**CHART_LAYOUT, title=title, height=400)
    return fig


def build_heatmap(corr: pd.DataFrame, title="Correlation Matrix"):
    fig = go.Figure(go.Heatmap(
        z=corr.values, x=corr.columns, y=corr.index,
        colorscale="RdYlGn", zmin=-1, zmax=1,
        text=np.round(corr.values, 2), texttemplate="%{text}",
    ))
    fig.update_layout(**CHART_LAYOUT, title=title, height=400)
    return fig

# ---------------------------------------------------------------------------
# Tab 1 -- Stock Analysis
# ---------------------------------------------------------------------------

def tab_stock_analysis():
    st.markdown("### Stock Analysis")
    col1, col2 = st.columns([2, 1])
    with col1:
        ticker = st.text_input("Enter ticker symbol", value="AAPL", key="sa_ticker").upper().strip()
    with col2:
        period = st.selectbox("Timeframe", ["1mo", "3mo", "6mo", "1y", "5y"], index=3, key="sa_period")

    if not ticker:
        return

    with st.spinner("Fetching data..."):
        info = fetch_stock_info(ticker)
        hist = fetch_history(ticker, period)

    if not info or hist.empty:
        st.error(f"Could not retrieve data for {ticker}. Check the ticker symbol.")
        return

    # --- Metric cards ---
    current_price = info.get("currentPrice") or info.get("regularMarketPrice")
    prev_close = info.get("previousClose") or info.get("regularMarketPreviousClose")
    change = (current_price - prev_close) if current_price and prev_close else None
    change_pct = (change / prev_close * 100) if change and prev_close else None

    m1, m2, m3, m4, m5 = st.columns(5)
    with m1:
        delta_str = f"{change:+.2f} ({change_pct:+.2f}%)" if change is not None else None
        st.metric("Price", f"${current_price:,.2f}" if current_price else "N/A", delta_str)
    with m2:
        low52 = info.get("fiftyTwoWeekLow")
        high52 = info.get("fiftyTwoWeekHigh")
        st.metric("52-Wk Range", f"${low52:,.2f} - ${high52:,.2f}" if low52 and high52 else "N/A")
    with m3:
        mcap = info.get("marketCap")
        st.metric("Market Cap", fmt_number(mcap) if mcap else "N/A")
    with m4:
        pe = info.get("trailingPE")
        st.metric("P/E Ratio", f"{pe:.2f}" if pe else "N/A")
    with m5:
        div_yield = info.get("dividendYield")
        st.metric("Dividend Yield", f"{div_yield*100:.2f}%" if div_yield else "N/A")

    # --- Charts ---
    st.plotly_chart(build_candlestick(hist, ticker), use_container_width=True)
    st.plotly_chart(build_volume(hist, ticker), use_container_width=True)

    # --- AI analysis ---
    st.markdown("---")
    st.markdown("### AI Analysis")
    if st.button("Generate AI Analysis", key="sa_analyze"):
        with st.spinner("Analyzing..."):
            financials, balance, cashflow = fetch_financials(ticker)
            fin_summary = ""
            if financials is not None and not financials.empty:
                recent = financials.iloc[:, 0]
                rev = recent.get("Total Revenue")
                ni = recent.get("Net Income")
                fin_summary = f"Revenue: {fmt_number(rev)}, Net Income: {fmt_number(ni)}. "

            prompt = (
                f"Analyze {ticker} ({info.get('shortName','')}).\n"
                f"Current price: ${current_price}, 52-wk range: {low52}-{high52}, "
                f"Market cap: {fmt_number(mcap)}, P/E: {pe}, Div yield: {div_yield}.\n"
                f"{fin_summary}\n"
                f"Sector: {info.get('sector','N/A')}, Industry: {info.get('industry','N/A')}.\n\n"
                "Provide:\n1. Bull case (3 points)\n2. Bear case (3 points)\n"
                "3. Key risks\n4. Overall recommendation (Buy / Hold / Sell) with confidence level."
            )
            analysis = ask_gpt(prompt)
            if analysis:
                st.markdown(analysis)

# ---------------------------------------------------------------------------
# Tab 2 -- Portfolio Analyzer
# ---------------------------------------------------------------------------

def tab_portfolio():
    st.markdown("### Portfolio Analyzer")
    st.caption("Enter your holdings below (one per line: TICKER QUANTITY)")

    default_portfolio = "AAPL 10\nGOOGL 5\nMSFT 8\nNVDA 3\nTSLA 4"
    raw = st.text_area("Holdings", value=default_portfolio, height=160, key="pa_holdings")

    if st.button("Analyze Portfolio", key="pa_go"):
        holdings = {}
        for line in raw.strip().splitlines():
            parts = line.strip().split()
            if len(parts) >= 2:
                try:
                    holdings[parts[0].upper()] = float(parts[1])
                except ValueError:
                    pass

        if not holdings:
            st.warning("Enter at least one valid holding.")
            return

        with st.spinner("Fetching portfolio data..."):
            rows = []
            close_data = {}
            for tkr, qty in holdings.items():
                info = fetch_stock_info(tkr)
                price = info.get("currentPrice") or info.get("regularMarketPrice") or 0
                prev = info.get("previousClose") or info.get("regularMarketPreviousClose") or price
                value = price * qty
                day_change = (price - prev) * qty
                rows.append({
                    "Ticker": tkr,
                    "Qty": qty,
                    "Price": price,
                    "Value": value,
                    "Day Change ($)": day_change,
                    "Day Change (%)": ((price - prev) / prev * 100) if prev else 0,
                })
                h = fetch_history(tkr, "6mo")
                if not h.empty:
                    close_data[tkr] = h["Close"]

            df = pd.DataFrame(rows)
            total_val = df["Value"].sum()
            df["Allocation %"] = (df["Value"] / total_val * 100).round(2)
            total_change = df["Day Change ($)"].sum()

        # --- Metrics ---
        c1, c2, c3 = st.columns(3)
        with c1:
            st.metric("Total Value", fmt_number(total_val))
        with c2:
            st.metric("Daily P&L", fmt_number(total_change), f"{total_change:+,.2f}")
        with c3:
            st.metric("Holdings", str(len(holdings)))

        st.dataframe(
            df.style.format({
                "Price": "${:,.2f}",
                "Value": "${:,.2f}",
                "Day Change ($)": "${:+,.2f}",
                "Day Change (%)": "{:+.2f}%",
                "Allocation %": "{:.2f}%",
            }),
            use_container_width=True,
        )

        # --- Charts ---
        col_l, col_r = st.columns(2)
        with col_l:
            st.plotly_chart(build_pie(df["Ticker"], df["Value"], "Portfolio Allocation"), use_container_width=True)
        with col_r:
            if len(close_data) >= 2:
                combined = pd.DataFrame(close_data).dropna()
                corr = combined.corr()
                st.plotly_chart(build_heatmap(corr), use_container_width=True)
            else:
                st.info("Need at least 2 tickers with history for correlation matrix.")

        # --- AI assessment ---
        st.markdown("---")
        st.markdown("### AI Portfolio Assessment")
        with st.spinner("Generating assessment..."):
            summary = df[["Ticker", "Value", "Allocation %"]].to_string(index=False)
            prompt = (
                f"Assess this portfolio (total value {fmt_number(total_val)}):\n{summary}\n\n"
                "Provide:\n1. Diversification score (1-10) and rationale\n"
                "2. Risk level (Low/Medium/High)\n3. Sector concentration concerns\n"
                "4. Specific rebalancing suggestions\n5. Missing asset classes to consider"
            )
            assessment = ask_gpt(prompt)
            if assessment:
                st.markdown(assessment)

# ---------------------------------------------------------------------------
# Tab 3 -- Market News & Sentiment
# ---------------------------------------------------------------------------

def tab_sentiment():
    st.markdown("### Market News & Sentiment")
    query = st.text_input("Enter ticker or topic", value="NVDA", key="ms_query").strip()

    if not query:
        return

    ticker_upper = query.upper()
    info = fetch_stock_info(ticker_upper)
    has_stock = bool(info and info.get("shortName"))

    if has_stock:
        current_price = info.get("currentPrice") or info.get("regularMarketPrice")
        prev_close = info.get("previousClose") or info.get("regularMarketPreviousClose")
        change = (current_price - prev_close) if current_price and prev_close else None
        change_pct = (change / prev_close * 100) if change and prev_close else None
        volume = info.get("volume") or info.get("regularMarketVolume")
        avg_vol = info.get("averageVolume")

        mc1, mc2, mc3, mc4 = st.columns(4)
        with mc1:
            st.metric("Price", f"${current_price:,.2f}" if current_price else "N/A",
                       f"{change_pct:+.2f}%" if change_pct else None)
        with mc2:
            st.metric("Volume", fmt_number(volume, prefix="") if volume else "N/A")
        with mc3:
            st.metric("Avg Volume", fmt_number(avg_vol, prefix="") if avg_vol else "N/A")
        with mc4:
            beta = info.get("beta")
            st.metric("Beta", f"{beta:.2f}" if beta else "N/A")

    if st.button("Generate Sentiment Analysis", key="ms_go"):
        with st.spinner("Analyzing sentiment..."):
            context = ""
            if has_stock:
                context = (
                    f"Ticker: {ticker_upper} ({info.get('shortName','')}), "
                    f"Sector: {info.get('sector','N/A')}, "
                    f"Price: ${info.get('currentPrice','N/A')}, "
                    f"Market Cap: {fmt_number(info.get('marketCap'))}, "
                    f"P/E: {info.get('trailingPE','N/A')}.\n"
                )
            prompt = (
                f"{context}"
                f"Provide a comprehensive current market sentiment analysis for '{query}'.\n"
                "Include:\n"
                "1. Overall sentiment (Bullish / Neutral / Bearish) with confidence %\n"
                "2. Key recent catalysts and developments\n"
                "3. Technical outlook (support/resistance levels if applicable)\n"
                "4. Institutional sentiment indicators\n"
                "5. Short-term and long-term outlook\n"
                "Use specific numbers and data points where possible."
            )
            result = ask_gpt(prompt)
            if result:
                st.markdown(result)

# ---------------------------------------------------------------------------
# Tab 4 -- Stock Screener
# ---------------------------------------------------------------------------

def tab_screener():
    st.markdown("### Natural Language Stock Screener")
    st.caption("Describe what you're looking for in plain English.")

    query = st.text_input(
        "Search criteria",
        placeholder='e.g. "Undervalued tech stocks with strong cash flow" or "High dividend blue chips"',
        key="sc_query",
    )

    if query and st.button("Screen Stocks", key="sc_go"):
        with st.spinner("AI is finding matching stocks..."):
            prompt = (
                f"User wants to find stocks matching: \"{query}\"\n\n"
                "Return ONLY a JSON array of 5-8 ticker symbols that best match this criteria. "
                "Example: [\"AAPL\",\"MSFT\",\"GOOGL\"]\n"
                "No explanation, just the JSON array."
            )
            raw = ask_gpt(prompt, system="You are a stock screening assistant. Return only valid JSON.")
            if not raw:
                return

            try:
                tickers = json.loads(raw.strip().strip("`").replace("json", "").strip())
            except json.JSONDecodeError:
                st.error("Could not parse AI response. Try again.")
                return

        st.markdown(f"**Found {len(tickers)} matches for:** *{query}*")

        with st.spinner("Fetching data for matches..."):
            rows = []
            for tkr in tickers:
                info = fetch_stock_info(tkr)
                if not info or not info.get("shortName"):
                    continue
                price = info.get("currentPrice") or info.get("regularMarketPrice")
                rows.append({
                    "Ticker": tkr,
                    "Name": info.get("shortName", ""),
                    "Price": price,
                    "Market Cap": info.get("marketCap"),
                    "P/E": info.get("trailingPE"),
                    "Div Yield": info.get("dividendYield"),
                    "52W High": info.get("fiftyTwoWeekHigh"),
                    "52W Low": info.get("fiftyTwoWeekLow"),
                    "Sector": info.get("sector", ""),
                })

            if rows:
                sdf = pd.DataFrame(rows)
                st.dataframe(
                    sdf.style.format({
                        "Price": "${:,.2f}",
                        "Market Cap": lambda x: fmt_number(x) if x else "N/A",
                        "P/E": lambda x: f"{x:.2f}" if x else "N/A",
                        "Div Yield": lambda x: f"{x*100:.2f}%" if x else "N/A",
                        "52W High": "${:,.2f}",
                        "52W Low": "${:,.2f}",
                    }),
                    use_container_width=True,
                )

                # AI comparison
                st.markdown("---")
                st.markdown("### AI Comparison")
                with st.spinner("Generating comparison..."):
                    table_str = sdf.to_string(index=False)
                    comp_prompt = (
                        f"User searched for: \"{query}\"\n"
                        f"Results:\n{table_str}\n\n"
                        "Compare these stocks. Rank them by how well they match the criteria. "
                        "Give a brief rationale for top 3 picks."
                    )
                    comparison = ask_gpt(comp_prompt)
                    if comparison:
                        st.markdown(comparison)
            else:
                st.warning("No valid data found for suggested tickers.")

# ---------------------------------------------------------------------------
# Tab 5 -- Ask Anything
# ---------------------------------------------------------------------------

def tab_chat():
    st.markdown("### Ask Anything About Finance")

    # Display history
    for msg in st.session_state.chat_history:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])

    user_input = st.chat_input("Ask about any stock, market trend, or investment topic...")
    if user_input:
        st.session_state.chat_history.append({"role": "user", "content": user_input})
        with st.chat_message("user"):
            st.markdown(user_input)

        # Check if a ticker is mentioned - try to enrich with data
        words = user_input.upper().split()
        context_parts = []
        for w in words:
            clean = w.strip("?,!.()\"'")
            if clean.isalpha() and 1 <= len(clean) <= 5:
                info = fetch_stock_info(clean)
                if info and info.get("shortName"):
                    price = info.get("currentPrice") or info.get("regularMarketPrice")
                    context_parts.append(
                        f"{clean} ({info.get('shortName')}): Price ${price}, "
                        f"MCap {fmt_number(info.get('marketCap'))}, "
                        f"P/E {info.get('trailingPE', 'N/A')}"
                    )

        data_context = ""
        if context_parts:
            data_context = "Live market data:\n" + "\n".join(context_parts) + "\n\n"

        client = get_openai_client()
        if client:
            messages = [
                {"role": "system", "content": (
                    "You are a knowledgeable financial advisor and analyst. "
                    "Provide clear, actionable insights. Use data when available. "
                    "Always note that this is not professional financial advice."
                )},
            ]
            if data_context:
                messages.append({"role": "system", "content": data_context})

            # Include recent history (last 10 messages)
            for msg in st.session_state.chat_history[-10:]:
                messages.append({"role": msg["role"], "content": msg["content"]})

            with st.chat_message("assistant"):
                with st.spinner("Thinking..."):
                    try:
                        resp = client.chat.completions.create(
                            model="anthropic/claude-sonnet-4.6",
                            messages=messages,
                            temperature=0.5,
                            max_tokens=2048,
                        )
                        reply = resp.choices[0].message.content
                        st.markdown(reply)
                        st.session_state.chat_history.append({"role": "assistant", "content": reply})
                    except Exception as e:
                        st.error(f"Error: {e}")

    if st.session_state.chat_history and st.button("Clear chat", key="chat_clear"):
        st.session_state.chat_history = []
        st.rerun()

# ---------------------------------------------------------------------------
# Main layout
# ---------------------------------------------------------------------------

app_header("AI Finance Agent", "Real-time stock analysis powered by AI and live market data", "finance")

tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "Stock Analysis",
    "Portfolio Analyzer",
    "Market Sentiment",
    "Stock Screener",
    "Ask Anything",
])

with tab1:
    tab_stock_analysis()
with tab2:
    tab_portfolio()
with tab3:
    tab_sentiment()
with tab4:
    tab_screener()
with tab5:
    tab_chat()
