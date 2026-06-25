"""
Lumen Markets — Stock Market Analysis Terminal
Entry point. Run with: streamlit run app.py

Structure:
    styles.py      theme colors + CSS injection
    data.py        mock data generators, fundamentals, news, formatting
    charts.py      Plotly figure builders
    components.py  page section renderers (sidebar, header, tabs, cards)
    app.py         this file — wires it all together, owns session state
"""

import streamlit as st

from charts import build_candlestick_chart, build_volume_chart
from components import (
    render_financials_tab,
    render_footer,
    render_header,
    render_news_tab,
    render_overview_tab,
    render_price_header,
    render_range_selector,
    render_sidebar,
    render_stat_cards,
    render_ticker_tape,
)
from data import RANGES, TICKER_LOOKUP, WATCHLIST, fmt_compact, fmt_money, generate_series, get_fundamentals, get_news
from styles import inject_css

st.set_page_config(page_title="Lumen Markets", page_icon="📈", layout="wide", initial_sidebar_state="expanded")
inject_css()

# --------------------------------------------------------------------------
# SESSION STATE
# --------------------------------------------------------------------------

if "active_symbol" not in st.session_state:
    st.session_state.active_symbol = WATCHLIST[0]["symbol"]
if "watched" not in st.session_state:
    st.session_state.watched = {"AAPL", "TCS", "RELIANCE"}
if "range" not in st.session_state:
    st.session_state.range = "1D"

# --------------------------------------------------------------------------
# TOP-OF-PAGE
# --------------------------------------------------------------------------

render_ticker_tape()
render_header()

# --------------------------------------------------------------------------
# SIDEBAR (may update active symbol)
# --------------------------------------------------------------------------

clicked_symbol = render_sidebar()
if clicked_symbol:
    st.session_state.active_symbol = clicked_symbol

active = TICKER_LOOKUP[st.session_state.active_symbol]

# --------------------------------------------------------------------------
# RANGE SELECTOR (may update active range)
# --------------------------------------------------------------------------

clicked_range = render_range_selector()
if clicked_range:
    st.session_state.range = clicked_range

cfg = RANGES[st.session_state.range]

# --------------------------------------------------------------------------
# DATA FOR ACTIVE TICKER / RANGE
# --------------------------------------------------------------------------

df = generate_series(active["symbol"], active["base"], active["vol"], cfg["points"], cfg["step_minutes"])

first_price = df.iloc[0]["open"]
current_price = df.iloc[-1]["close"]
change = current_price - first_price
change_pct = (change / first_price) * 100

day_high = df["high"].max()
day_low = df["low"].min()
avg_vol = df["volume"].mean()

fundamentals = get_fundamentals(active["symbol"], current_price, day_high, day_low)
news = get_news(active["symbol"], active["name"])

# --------------------------------------------------------------------------
# PRICE HEADER + CHART
# --------------------------------------------------------------------------

render_price_header(
    active["symbol"], active["name"], current_price, change, change_pct,
    st.session_state.range, currency=active["currency"], exchange=active["exchange"],
)

st.markdown("<div class='card'>", unsafe_allow_html=True)
st.plotly_chart(build_candlestick_chart(df), use_container_width=True, config={"displayModeBar": False})
st.plotly_chart(build_volume_chart(df), use_container_width=True, config={"displayModeBar": False})
st.markdown("</div>", unsafe_allow_html=True)

# --------------------------------------------------------------------------
# STAT CARDS
# --------------------------------------------------------------------------

cur = active["currency"]
stats = [
    ("Day High", fmt_money(day_high, cur)),
    ("Day Low", fmt_money(day_low, cur)),
    ("Market Cap", fmt_compact(fundamentals['market_cap'], cur)),
    ("P/E Ratio", f"{fundamentals['pe_ratio']:.1f}"),
    ("EPS (TTM)", f"{cur}{fundamentals['eps']:.2f}"),
    ("Beta", f"{fundamentals['beta']}"),
    ("52W High", fmt_money(fundamentals['week52_high'], cur)),
    ("52W Low", fmt_money(fundamentals['week52_low'], cur)),
]
render_stat_cards(stats)

# --------------------------------------------------------------------------
# TABS
# --------------------------------------------------------------------------

tab_overview, tab_financials, tab_news = st.tabs(["Overview", "Financials", "News"])

with tab_overview:
    render_overview_tab(active["symbol"], current_price, fundamentals, currency=cur)

with tab_financials:
    render_financials_tab(fundamentals, avg_vol, currency=cur)

with tab_news:
    render_news_tab(news)

render_footer()