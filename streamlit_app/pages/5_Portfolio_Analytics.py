"""
Page 5: Portfolio Analytics

Deeper portfolio-level analytics: exposure by tier, expected loss by tier,
customer distribution, and PD distribution across the entire scored
population.
"""

import plotly.express as px
from plotly.subplots import make_subplots
import plotly.graph_objects as go
import streamlit as st

from utils.data_loader import load_customer_scores, load_expected_loss_summary
from utils.styling import apply_page_config, TIER_COLORS, business_insight

apply_page_config("Portfolio Analytics", page_icon="📈")

st.title("📈 Portfolio Analytics")
st.caption("Exposure, loss, and risk distribution analysis across the full portfolio.")

try:
    scores = load_customer_scores()
    el_summary = load_expected_loss_summary()
except FileNotFoundError:
    st.error("Required output files not found. Please run Notebooks 01-07 first.")
    st.stop()

if scores.empty:
    st.warning("The customer risk scores table is empty.")
    st.stop()

# ---------------------------------------------------------------------------
# Portfolio-level metrics
# ---------------------------------------------------------------------------
st.markdown("## Portfolio-Level Metrics")

m1, m2, m3, m4 = st.columns(4)
m1.metric("Total Customers", f"{len(scores):,}")
m2.metric("Total Expected Loss", f"{scores['EXPECTED_LOSS'].sum():,.0f}")
m3.metric("Avg PD", f"{scores['PD'].mean():.2f}%")
m4.metric("Median PD", f"{scores['PD'].median():.2f}%")

st.markdown("---")

# ---------------------------------------------------------------------------
# Row 1: Exposure & Expected Loss by Tier (using EL summary, which carries exposure)
# ---------------------------------------------------------------------------
st.markdown("## Exposure & Expected Loss by Risk Tier")

col1, col2 = st.columns(2)

if "total_exposure" in el_summary.columns:
    with col1:
        fig_exp = px.bar(
            el_summary,
            x="RISK_TIER",
            y="total_exposure",
            title="Total Credit Exposure by Risk Tier",
            labels={"RISK_TIER": "Risk Tier", "total_exposure": "Total Exposure"},
            color="RISK_TIER",
            color_discrete_map=TIER_COLORS,
        )
        fig_exp.update_layout(showlegend=False)
        st.plotly_chart(fig_exp, use_container_width=True)
else:
    col1.info("Exposure data not available in expected_loss_summary.csv.")

with col2:
    fig_el = px.bar(
        el_summary,
        x="RISK_TIER",
        y="total_expected_loss",
        title="Total Expected Loss by Risk Tier",
        labels={"RISK_TIER": "Risk Tier", "total_expected_loss": "Total Expected Loss"},
        color="RISK_TIER",
        color_discrete_map=TIER_COLORS,
    )
    fig_el.update_layout(showlegend=False)
    st.plotly_chart(fig_el, use_container_width=True)

st.markdown("---")

# ---------------------------------------------------------------------------
# Row 2: Customer Distribution & PD Distribution
# ---------------------------------------------------------------------------
st.markdown("## Customer & PD Distributions")

col3, col4 = st.columns(2)

with col3:
    tier_counts = scores["RISK_TIER"].value_counts().sort_index()
    fig_cust = px.pie(
        names=tier_counts.index.astype(str),
        values=tier_counts.values,
        title="Customer Distribution by Risk Tier",
        color=tier_counts.index.astype(str),
        color_discrete_map=TIER_COLORS,
        hole=0.4,
    )
    st.plotly_chart(fig_cust, use_container_width=True)

with col4:
    fig_pd = px.histogram(
        scores,
        x="PD",
        nbins=60,
        title="Probability of Default (PD %) Distribution",
        labels={"PD": "Probability of Default (%)"},
        color_discrete_sequence=["#2A9D8F"],
    )
    fig_pd.add_vline(
        x=scores["PD"].mean(), line_dash="dash", line_color="red",
        annotation_text=f"Mean: {scores['PD'].mean():.2f}%",
    )
    fig_pd.add_vline(
        x=scores["PD"].median(), line_dash="dot", line_color="blue",
        annotation_text=f"Median: {scores['PD'].median():.2f}%",
    )
    st.plotly_chart(fig_pd, use_container_width=True)

business_insight(
    "The PD distribution is heavily right-skewed — most customers cluster at low PD values, with a "
    "smaller tail of high-PD customers driving most of the portfolio's expected loss. Comparing "
    "exposure and expected-loss charts side by side highlights whether high-risk tiers are also "
    "carrying disproportionately large loans: if Tier D/E's share of Expected Loss exceeds their "
    "share of exposure, it confirms that PD (not just loan size) is the dominant driver of "
    "portfolio risk concentration."
)
