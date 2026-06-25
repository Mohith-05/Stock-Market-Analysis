"""
UI section builders for Lumen Markets.
Each function renders one section of the page. They take plain data
in and call st.* to render — no business logic lives here, it's all
in data.py.
"""

import pandas as pd
import streamlit as st

from data import RANGES, WATCHLIST, fmt_money, get_tape_change
from styles import AMBER, BORDER, GREEN, MUTED, RED, TEXT


def render_ticker_tape() -> None:
    """Scrolling strip of all watchlist symbols across the top of the page."""
    parts = []
    for t in WATCHLIST:
        pct = get_tape_change(t["symbol"])
        color = GREEN if pct >= 0 else RED
        arrow = "▲" if pct >= 0 else "▼"
        parts.append(
            f"<span style='color:{MUTED}'>{t['symbol']}</span> "
            f"<span style='color:#C7CCD3'>{fmt_money(t['base'], t['currency'])}</span> "
            f"<span style='color:{color}'>{arrow} {abs(pct):.2f}%</span>"
        )
    st.markdown(
        f"<div class='ticker-tape'>{'&nbsp;&nbsp;&nbsp;&nbsp;'.join(parts)}</div>",
        unsafe_allow_html=True,
    )


def render_header() -> None:
    """Logo / brand row at the top of the main content."""
    st.markdown(
        f"<div style='padding-top:12px;'>"
        f"<span class='serif' style='font-size:20px;font-weight:600;'>📈 Lumen Markets</span> "
        f"<span class='mono' style='font-size:10px;background:#181C22;color:{MUTED};"
        f"padding:2px 6px;border-radius:4px;'>TERMINAL</span></div>",
        unsafe_allow_html=True,
    )
    st.markdown("<hr style='margin-top:6px;margin-bottom:6px;'>", unsafe_allow_html=True)


def render_sidebar() -> str | None:
    """
    Renders the watchlist sidebar.
    Returns the symbol the user clicked, or None if no click happened
    this run (caller should keep the previous active symbol in that case).
    """
    clicked_symbol = None

    with st.sidebar:
        st.markdown(
            f"<span style='font-size:12px;font-weight:500;color:{MUTED};"
            f"text-transform:uppercase;letter-spacing:0.05em;'>Watchlist</span>",
            unsafe_allow_html=True,
        )

        market_filter = st.radio(
            "Market",
            options=["All", "US", "India"],
            horizontal=True,
            label_visibility="collapsed",
            key="market_filter",
        )

        query = st.text_input(
            "Search", placeholder="Search ticker or company...", label_visibility="collapsed"
        )

        filtered = [
            t for t in WATCHLIST
            if (market_filter == "All" or t["market"] == market_filter)
            and (query.lower() in t["symbol"].lower() or query.lower() in t["name"].lower())
        ]

        for t in filtered:
            pct = get_tape_change(t["symbol"])
            color = GREEN if pct >= 0 else RED
            star = "★" if t["symbol"] in st.session_state.watched else "☆"

            label_html = (
                f"{star} **{t['symbol']}** "
                f"<span class='mono' style='font-size:9px;color:{MUTED};background:#181C22;"
                f"padding:1px 4px;border-radius:3px;'>{t['exchange']}</span>  \n"
                f"<span style='font-size:11px;color:{MUTED}'>{t['name']}</span>  \n"
                f"<span class='mono' style='font-size:12px'>{fmt_money(t['base'], t['currency'])}</span> "
                f"<span class='mono' style='font-size:11px;color:{color}'>"
                f"{'+' if pct >= 0 else ''}{pct:.2f}%</span>"
            )

            if st.button(t["symbol"], key=f"btn_{t['symbol']}", use_container_width=True):
                clicked_symbol = t["symbol"]

            st.markdown(
                f"<div style='margin-top:-40px;margin-left:8px;pointer-events:none;font-size:12px;'>"
                f"{label_html}</div>",
                unsafe_allow_html=True,
            )
            st.markdown("<div style='height:14px'></div>", unsafe_allow_html=True)

        if not filtered:
            st.markdown(
                f"<p style='font-size:12px;color:{MUTED};'>No tickers match.</p>",
                unsafe_allow_html=True,
            )

    return clicked_symbol


def render_range_selector() -> str | None:
    """
    Renders the 1D/1W/1M/6M/1Y button row.
    Returns the clicked range, or None if no click happened this run.
    """
    clicked_range = None
    cols = st.columns([2, 1, 1, 1, 1, 1, 3])

    for i, r in enumerate(RANGES.keys()):
        with cols[i + 1]:
            is_active = st.session_state.range == r
            if st.button(r, key=f"range_{r}", use_container_width=True,
                         type="primary" if is_active else "secondary"):
                clicked_range = r

    return clicked_range


def render_price_header(symbol: str, name: str, current_price: float, change: float,
                         change_pct: float, range_label: str, currency: str = "$",
                         exchange: str = "") -> None:
    """Big ticker symbol + price + change line."""
    positive = change >= 0
    line_color = GREEN if positive else RED
    exchange_tag = (
        f"<span class='mono' style='font-size:10px;color:{MUTED};background:#181C22;"
        f"padding:2px 6px;border-radius:4px;margin-left:6px;'>{exchange}</span>"
        if exchange else ""
    )

    st.markdown(
        f"""
        <div style="display:flex;align-items:baseline;gap:14px;margin-top:4px;">
            <span class="serif" style="font-size:28px;font-weight:600;">{symbol}</span>{exchange_tag}
            <span style="font-size:13px;color:{MUTED};">{name}</span>
        </div>
        <div style="display:flex;align-items:baseline;gap:12px;margin-top:4px;">
            <span class="mono" style="font-size:34px;font-weight:500;">{fmt_money(current_price, currency)}</span>
            <span class="mono" style="font-size:15px;font-weight:500;color:{line_color};">
                {'▲' if positive else '▼'} {fmt_money(abs(change), currency)} ({abs(change_pct):.2f}%)
            </span>
            <span class="mono" style="font-size:11px;color:{MUTED};">{range_label} change</span>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.markdown("<div style='height:10px'></div>", unsafe_allow_html=True)


def render_stat_cards(stats: list[tuple[str, str]]) -> None:
    """Grid of small metric cards, 4 per row."""
    cols = st.columns(4)
    for i, (label, value) in enumerate(stats):
        with cols[i % 4]:
            st.markdown(
                f"<div class='card'><div class='stat-label'>{label}</div>"
                f"<div class='stat-value'>{value}</div></div>",
                unsafe_allow_html=True,
            )


def render_overview_tab(symbol: str, current_price: float, fundamentals: dict, currency: str = "$") -> None:
    c1, c2 = st.columns(2)

    with c1:
        position_pct = (
            (current_price - fundamentals["week52_low"])
            / (fundamentals["week52_high"] - fundamentals["week52_low"])
            * 100
        )
        st.markdown(
            f"""
            <div class="card">
                <div style="font-size:12px;font-weight:500;color:#C7CCD3;text-transform:uppercase;
                    letter-spacing:0.05em;margin-bottom:10px;">📊 Performance Range</div>
                <div class="mono" style="font-size:12px;color:{MUTED};">
                    {fmt_money(fundamentals['week52_low'], currency)} — {fmt_money(fundamentals['week52_high'], currency)}
                </div>
                <div style="height:6px;background:{BORDER};border-radius:3px;margin:8px 0;position:relative;">
                    <div style="position:absolute;left:{min(98, max(2, position_pct))}%;top:-3px;
                        width:12px;height:12px;border-radius:50%;background:{AMBER};"></div>
                </div>
                <p style="font-size:12px;color:{MUTED};line-height:1.5;">
                    Currently trading {position_pct:.0f}% of the way through its 52-week range.
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with c2:
        if fundamentals["dividend"]:
            body = (
                f"<div class='mono' style='font-size:20px;font-weight:500;'>{currency}{fundamentals['dividend']}</div>"
                f"<p style='font-size:12px;color:{MUTED};margin-top:4px;'>"
                f"Annualized per-share distribution, paid quarterly.</p>"
            )
        else:
            body = (
                f"<p style='font-size:12px;color:{MUTED};'>{symbol} does not currently pay a "
                f"dividend, reinvesting earnings into growth instead.</p>"
            )
        st.markdown(
            f"""
            <div class="card">
                <div style="font-size:12px;font-weight:500;color:#C7CCD3;text-transform:uppercase;
                    letter-spacing:0.05em;margin-bottom:10px;">💰 Dividend</div>
                {body}
            </div>
            """,
            unsafe_allow_html=True,
        )


def render_financials_tab(fundamentals: dict, avg_vol: float, currency: str = "$") -> None:
    rows = [
        ("Market Capitalization", f"{currency}{fundamentals['market_cap']:,.0f}"),
        ("P/E Ratio (TTM)", f"{fundamentals['pe_ratio']:.2f}"),
        ("EPS (TTM)", f"{currency}{fundamentals['eps']:.2f}"),
        ("Beta (5Y Monthly)", f"{fundamentals['beta']}"),
        ("52-Week High", fmt_money(fundamentals['week52_high'], currency)),
        ("52-Week Low", fmt_money(fundamentals['week52_low'], currency)),
        ("Dividend", f"{currency}{fundamentals['dividend']}" if fundamentals["dividend"] else "—"),
        ("Average Volume", f"{avg_vol:,.0f}"),
    ]
    df = pd.DataFrame(rows, columns=["Metric", "Value"])
    st.dataframe(df, hide_index=True, use_container_width=True)


def render_news_tab(news: list[dict]) -> None:
    for item in news:
        st.markdown(
            f"""
            <div class="card">
                <div style="font-size:13px;color:{TEXT};line-height:1.4;">{item['headline']}</div>
                <div class="mono" style="font-size:11px;color:#525A66;margin-top:6px;">
                    {item['source']} · {item['hours_ago']}h ago
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )


def render_footer() -> None:
    st.markdown(
        "<p style='text-align:center;font-size:11px;color:#3A4047;margin-top:24px;'>"
        "Simulated data for demonstration purposes only. Not investment advice.</p>",
        unsafe_allow_html=True,
    )