"""
Chart builders for Lumen Markets.
Each function takes a DataFrame (and theme colors) and returns a ready
Plotly Figure, with no Streamlit calls inside — keeps these testable
and reusable outside the app if needed.
"""

import pandas as pd
import plotly.graph_objects as go

from styles import CARD, GREEN, MUTED, RED


def build_candlestick_chart(df: pd.DataFrame) -> go.Figure:
    """Main OHLC candlestick chart."""
    fig = go.Figure()

    fig.add_trace(
        go.Candlestick(
            x=df["time"],
            open=df["open"],
            high=df["high"],
            low=df["low"],
            close=df["close"],
            increasing_line_color=GREEN,
            decreasing_line_color=RED,
            increasing_fillcolor=GREEN,
            decreasing_fillcolor=RED,
            name="price",
        )
    )

    fig.update_layout(
        height=380,
        margin=dict(l=0, r=10, t=10, b=0),
        plot_bgcolor=CARD,
        paper_bgcolor=CARD,
        font=dict(family="IBM Plex Mono", color=MUTED, size=11),
        xaxis=dict(showgrid=False, rangeslider_visible=False, color=MUTED),
        yaxis=dict(showgrid=False, side="right", color=MUTED),
        hovermode="x unified",
        showlegend=False,
    )
    return fig


def build_volume_chart(df: pd.DataFrame) -> go.Figure:
    """Volume bar chart, color-matched to up/down candles."""
    colors = [GREEN if c >= o else RED for o, c in zip(df["open"], df["close"])]

    fig = go.Figure(
        go.Bar(x=df["time"], y=df["volume"], marker_color=colors, marker_opacity=0.3, name="volume")
    )
    fig.update_layout(
        height=100,
        margin=dict(l=0, r=10, t=0, b=20),
        plot_bgcolor=CARD,
        paper_bgcolor=CARD,
        font=dict(family="IBM Plex Mono", color=MUTED, size=10),
        xaxis=dict(showgrid=False, color=MUTED),
        yaxis=dict(showgrid=False, side="right", color=MUTED, title="Volume"),
        showlegend=False,
    )
    return fig