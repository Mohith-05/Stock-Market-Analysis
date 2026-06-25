"""
Data layer for Lumen Markets.
All functions here are pure / cached and produce deterministic mock
market data. Swap generate_series() for a real API call (e.g. yfinance,
Alpha Vantage, Polygon) to go live — nothing downstream needs to change
as long as the returned DataFrame keeps the same columns.
"""

import math
import random
from datetime import datetime, timedelta

import pandas as pd
import streamlit as st

# --------------------------------------------------------------------------
# STATIC CONFIG
# --------------------------------------------------------------------------

WATCHLIST = [
    # --- International (US-listed) ---
    {"symbol": "AAPL", "name": "Apple Inc.", "base": 212.40, "vol": 0.016,
     "market": "US", "currency": "$", "exchange": "NASDAQ"},
    {"symbol": "MSFT", "name": "Microsoft Corp.", "base": 441.80, "vol": 0.014,
     "market": "US", "currency": "$", "exchange": "NASDAQ"},
    {"symbol": "NVDA", "name": "NVIDIA Corp.", "base": 138.20, "vol": 0.028,
     "market": "US", "currency": "$", "exchange": "NASDAQ"},
    {"symbol": "AMZN", "name": "Amazon.com Inc.", "base": 196.50, "vol": 0.020,
     "market": "US", "currency": "$", "exchange": "NASDAQ"},
    {"symbol": "GOOGL", "name": "Alphabet Inc.", "base": 178.30, "vol": 0.017,
     "market": "US", "currency": "$", "exchange": "NASDAQ"},
    {"symbol": "TSLA", "name": "Tesla Inc.", "base": 248.90, "vol": 0.035,
     "market": "US", "currency": "$", "exchange": "NASDAQ"},

    # --- Indian companies (NSE-listed) ---
    {"symbol": "RELIANCE", "name": "Reliance Industries Ltd.", "base": 2945.60, "vol": 0.015,
     "market": "India", "currency": "₹", "exchange": "NSE"},
    {"symbol": "TCS", "name": "Tata Consultancy Services Ltd.", "base": 4082.25, "vol": 0.013,
     "market": "India", "currency": "₹", "exchange": "NSE"},
    {"symbol": "INFY", "name": "Infosys Ltd.", "base": 1542.70, "vol": 0.020,
     "market": "India", "currency": "₹", "exchange": "NSE"},
    {"symbol": "HDFCBANK", "name": "HDFC Bank Ltd.", "base": 1735.45, "vol": 0.012,
     "market": "India", "currency": "₹", "exchange": "NSE"},
    {"symbol": "ICICIBANK", "name": "ICICI Bank Ltd.", "base": 1268.90, "vol": 0.014,
     "market": "India", "currency": "₹", "exchange": "NSE"},
    {"symbol": "TATAMOTORS", "name": "Tata Motors Ltd.", "base": 798.35, "vol": 0.024,
     "market": "India", "currency": "₹", "exchange": "NSE"},
]

RANGES = {
    "1D": {"points": 78, "step_minutes": 5},
    "1W": {"points": 70, "step_minutes": 60},
    "1M": {"points": 60, "step_minutes": 360},
    "6M": {"points": 130, "step_minutes": 2160},
    "1Y": {"points": 180, "step_minutes": 2880},
}

TICKER_LOOKUP = {t["symbol"]: t for t in WATCHLIST}


def symbol_seed(symbol: str) -> int:
    """Turns a ticker string into a stable numeric seed."""
    return sum(ord(c) for c in symbol) * 7919


# --------------------------------------------------------------------------
# SERIES / FUNDAMENTALS / NEWS GENERATORS
# --------------------------------------------------------------------------

@st.cache_data(show_spinner=False)
def generate_series(symbol: str, base: float, vol: float, points: int, step_minutes: int) -> pd.DataFrame:
    """Generate a deterministic OHLCV candle series for a given ticker."""
    rng = random.Random(symbol_seed(symbol) + points)
    price = base * (0.82 + rng.random() * 0.1)

    rows = []
    now = datetime.now()
    for i in range(points):
        drift = (rng.random() - 0.47) * vol * price
        open_p = price
        close_p = max(0.5, open_p + drift)
        high_p = max(open_p, close_p) + rng.random() * vol * price * 0.6
        low_p = max(0.2, min(open_p, close_p) - rng.random() * vol * price * 0.6)
        volume = int(400_000 + rng.random() * 2_200_000)
        t = now - timedelta(minutes=(points - i) * step_minutes)
        rows.append(
            {"time": t, "open": open_p, "high": high_p, "low": low_p, "close": close_p, "volume": volume}
        )
        price = close_p

    return pd.DataFrame(rows)


@st.cache_data(show_spinner=False)
def get_fundamentals(symbol: str, current_price: float, day_high: float, day_low: float) -> dict:
    rng = random.Random(symbol_seed(symbol) + 99)
    has_dividend = rng.random() > 0.4
    return {
        "market_cap": current_price * (8e6 + rng.random() * 4e7),
        "pe_ratio": 12 + rng.random() * 38,
        "eps": 1.2 + rng.random() * 9,
        "dividend": round(rng.random() * 2.4, 2) if has_dividend else None,
        "week52_high": day_high * (1.08 + rng.random() * 0.25),
        "week52_low": day_low * (0.65 + rng.random() * 0.2),
        "beta": round(0.6 + rng.random() * 1.4, 2),
    }


@st.cache_data(show_spinner=False)
def get_news(symbol: str, name: str) -> list[dict]:
    rng = random.Random(symbol_seed(symbol) + 55)
    templates = [
        f"{name} beats consensus estimates on quarterly revenue",
        f"Analysts raise price target on {symbol} ahead of product cycle",
        f"{name} announces expanded share buyback program",
        f"Sector rotation lifts {symbol} as rates outlook shifts",
        f"{name} names new CFO ahead of fiscal year close",
        f"Supply chain update: {symbol} guidance unchanged for the quarter",
    ]
    sources = ["Market Wire", "Equity Desk", "Sector Beat", "Capital Notes"]
    items = [
        {
            "headline": h,
            "hours_ago": round(1 + rng.random() * 36 + i * 4),
            "source": sources[math.floor(rng.random() * 4)],
        }
        for i, h in enumerate(templates)
    ]
    return sorted(items, key=lambda x: x["hours_ago"])


@st.cache_data(show_spinner=False)
def get_tape_change(symbol: str) -> float:
    """Deterministic mock percent change for the scrolling ticker tape."""
    rng = random.Random(symbol_seed(symbol) + 1)
    return (rng.random() - 0.45) * 3.2


# --------------------------------------------------------------------------
# FORMATTING HELPERS
# --------------------------------------------------------------------------

def fmt_money(n: float, currency: str = "$") -> str:
    return f"{currency}{n:,.2f}"


def fmt_compact(n: float, currency: str = "$") -> str:
    if n >= 1e9:
        return f"{currency}{n / 1e9:.2f}B"
    if n >= 1e6:
        return f"{currency}{n / 1e6:.2f}M"
    if n >= 1e3:
        return f"{currency}{n / 1e3:.1f}K"
    return f"{currency}{int(n)}"