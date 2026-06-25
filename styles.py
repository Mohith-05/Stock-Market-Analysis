"""
Theme constants and CSS injection for Lumen Markets.
"""

import streamlit as st

# --------------------------------------------------------------------------
# COLOR PALETTE
# --------------------------------------------------------------------------

BG = "#0B0E11"
CARD = "#0F1318"
BORDER = "#1A1F25"
TEXT = "#E8EAED"
MUTED = "#7C8591"
GREEN = "#3DDC84"
RED = "#FF5C5C"
AMBER = "#E8A23D"


def inject_css() -> None:
    """Injects global CSS for fonts, layout, and component overrides."""
    st.markdown(
        f"""
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=IBM+Plex+Mono:wght@400;500;600&family=Source+Serif+4:opsz,wght@8..60,600&display=swap');

        html, body, [class*="css"] {{
            font-family: 'Inter', sans-serif;
            background-color: {BG};
            color: {TEXT};
        }}
        .stApp {{ background-color: {BG}; }}

        .mono {{ font-family: 'IBM Plex Mono', monospace; }}
        .serif {{ font-family: 'Source Serif 4', serif; }}

        .card {{
            background: {CARD};
            border: 1px solid {BORDER};
            border-radius: 10px;
            padding: 14px 16px;
            margin-bottom: 8px;
        }}
        .stat-label {{
            font-size: 10px;
            text-transform: uppercase;
            letter-spacing: 0.05em;
            color: {MUTED};
            margin-bottom: 4px;
        }}
        .stat-value {{
            font-family: 'IBM Plex Mono', monospace;
            font-size: 16px;
            font-weight: 500;
            color: {TEXT};
        }}
        .ticker-tape {{
            background: #0F1318;
            border-bottom: 1px solid {BORDER};
            padding: 8px 16px;
            font-family: 'IBM Plex Mono', monospace;
            font-size: 11px;
            white-space: nowrap;
            overflow-x: auto;
            color: {MUTED};
        }}
        .price-up {{ color: {GREEN}; }}
        .price-down {{ color: {RED}; }}

        section[data-testid="stSidebar"] {{
            background-color: {BG};
            border-right: 1px solid {BORDER};
        }}
        div[data-testid="stMetricValue"] {{
            font-family: 'IBM Plex Mono', monospace;
        }}
        hr {{ border-color: {BORDER}; }}

        div.stButton > button {{
            background-color: transparent;
            border: 1px solid {BORDER};
            color: {TEXT};
            text-align: left;
            border-radius: 8px;
        }}
        div.stButton > button:hover {{
            border-color: {GREEN};
            color: {GREEN};
        }}
        </style>
        """,
        unsafe_allow_html=True,
    )