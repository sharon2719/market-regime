import streamlit as st
import duckdb
import pandas as pd
import plotly.graph_objects as go
from pathlib import Path

# Page config
st.set_page_config(
    page_title="Market Regime Dashboard",
    page_icon="📈",
    layout="wide"
)

# Connect to DuckDB
con = duckdb.connect("db/market.duckdb")

# Load data
prices = con.execute("""
    SELECT p.date, p.close, r.regime_id, r.regime_label, r.confidence
    FROM prices p
    JOIN regimes r ON p.date = r.date AND r.ticker = 'SPY'
    WHERE p.ticker = 'SPY'
    ORDER BY p.date
""").fetchdf()

features = con.execute("""
    SELECT * FROM v_features ORDER BY date DESC LIMIT 30
""").fetchdf()

current_regime = con.execute("""
    SELECT regime_label, confidence, date
    FROM regimes WHERE ticker = 'SPY'
    ORDER BY date DESC LIMIT 1
""").fetchdf().iloc[0]

regime_counts = con.execute("""
    SELECT regime_label, COUNT(*) as days
    FROM regimes WHERE ticker = 'SPY'
    GROUP BY regime_label
""").fetchdf()

con.close()

# Load latest digest
digest_path = Path("db/latest_digest.txt")
digest_text = digest_path.read_text() if digest_path.exists() else "No digest found. Run agent.py first."

# Colors
COLORS = {
    "Bull": "#2ecc71",
    "Choppy": "#f39c12",
    "Bear/Recovery": "#e74c3c",
    "Crisis": "#8e44ad"
}

# Header
st.title("📈 Market Regime Dashboard")
st.caption("SPY · Hidden Markov Model · Powered by DuckDB + Groq")

# Top metrics
col1, col2, col3, col4 = st.columns(4)
color = COLORS.get(current_regime["regime_label"], "#888")
col1.metric("Current Regime", current_regime["regime_label"])
col2.metric("Confidence", f"{current_regime['confidence']:.1%}")
col3.metric("As of", str(current_regime["date"]))
col4.metric("Vol 20d", f"{features['vol_20d'].iloc[0]:.1%}")

st.divider()

# Regime chart
st.subheader("SPY Price with Regime Overlay")

fig = go.Figure()

# Add colored background per regime
for regime_label, color in COLORS.items():
    mask = prices["regime_label"] == regime_label
    if mask.any():
        fig.add_trace(go.Scatter(
            x=prices["date"][mask],
            y=prices["close"][mask],
            mode="markers",
            marker=dict(color=color, size=3),
            name=regime_label,
            legendgroup=regime_label
        ))

# Add price line
fig.add_trace(go.Scatter(
    x=prices["date"],
    y=prices["close"],
    mode="lines",
    line=dict(color="white", width=1),
    name="SPY Close",
    showlegend=False
))

fig.update_layout(
    template="plotly_dark",
    height=400,
    xaxis_title="Date",
    yaxis_title="Price",
    legend=dict(orientation="h", yanchor="bottom", y=1.02)
)

st.plotly_chart(fig, use_container_width=True)

st.divider()

# Two columns — features + regime breakdown
col1, col2 = st.columns([2, 1])

with col1:
    st.subheader("Recent Feature Matrix (last 30 days)")
    st.dataframe(
        features.style.format({
            "daily_return": "{:.3%}",
            "return_5d": "{:.3%}",
            "return_20d": "{:.3%}",
            "return_60d": "{:.3%}",
            "vol_20d": "{:.3%}",
            "vol_60d": "{:.3%}",
            "momentum_50d": "{:.3%}",
            "momentum_200d": "{:.3%}",
        }),
        use_container_width=True,
        height=300
    )

with col2:
    st.subheader("Regime Distribution")
    fig2 = go.Figure(go.Pie(
        labels=regime_counts["regime_label"],
        values=regime_counts["days"],
        marker=dict(colors=[COLORS.get(l, "#888") for l in regime_counts["regime_label"]]),
        hole=0.4
    ))
    fig2.update_layout(template="plotly_dark", height=300, showlegend=True)
    st.plotly_chart(fig2, use_container_width=True)

st.divider()

# AI Digest
st.subheader("🤖 Latest AI Market Digest")
st.markdown(digest_text)