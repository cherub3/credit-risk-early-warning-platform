"""
Page 1: Executive Dashboard

Portfolio-level overview for senior stakeholders — KPI cards plus four
charts summarizing risk tier mix, early-warning alerts, expected loss,
and overall portfolio risk composition.
"""

import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import streamlit as st

from utils.data_loader import (
    load_customer_scores,
    load_risk_tier_summary,
    load_portfolio_summary,
    load_expected_loss_summary,
)
from utils.styling import apply_page_config, TIER_COLORS, ALERT_COLORS, business_insight

apply_page_config("Executive Dashboard", page_icon="📊")

st.title("📊 Executive Dashboard")
st.caption("Portfolio-level snapshot of credit risk, early-warning alerts, and expected loss.")

# ---------------------------------------------------------------------------
# Load data (with graceful handling if outputs are missing)
# ---------------------------------------------------------------------------
try:
    scores = load_customer_scores()
    tier_summary = load_risk_tier_summary()
    portfolio = load_portfolio_summary()
    el_summary = load_expected_loss_summary()
except FileNotFoundError:
    st.error("Required output files not found. Please run Notebooks 01-07 first.")
    st.stop()

if scores.empty:
    st.warning("The customer risk scores table is empty — nothing to display.")
    st.stop()

# ---------------------------------------------------------------------------
# KPI Cards
# ---------------------------------------------------------------------------
st.markdown("## Key Portfolio Indicators")

total_customers = len(scores)
avg_pd = scores["PD"].mean()
high_risk_count = scores["RISK_TIER"].isin(["D", "E"]).sum()
total_el = scores["EXPECTED_LOSS"].sum()
avg_rate = scores["RECOMMENDED_INTEREST_RATE"].mean()

c1, c2, c3, c4, c5 = st.columns(5)
c1.metric("Total Customers", f"{total_customers:,}")
c2.metric("Average PD", f"{avg_pd:.2f}%")
c3.metric("High Risk Customers (D/E)", f"{high_risk_count:,}", help="Customers in the top 15% of the portfolio by PD (Risk Tier D or E) — see About the Model for how tiers are defined")
c4.metric("Portfolio Expected Loss", f"{total_el:,.0f}", help="Sum of PD x EAD x LGD across all customers")
c5.metric("Avg. Recommended Rate", f"{avg_rate:.2f}%")

st.markdown("---")

# ---------------------------------------------------------------------------
# Row 1: Risk Tier Distribution & Alert Distribution
# ---------------------------------------------------------------------------
st.markdown("## Risk Segmentation & Early Warning Overview")

col1, col2 = st.columns(2)

with col1:
    tier_counts = scores["RISK_TIER"].value_counts().sort_index()
    fig_tier = px.bar(
        x=tier_counts.index.astype(str),
        y=tier_counts.values,
        title="Customer Distribution by Risk Tier",
        labels={"x": "Risk Tier", "y": "Number of Customers"},
        color=tier_counts.index.astype(str),
        color_discrete_map=TIER_COLORS,
        text=tier_counts.values,
    )
    fig_tier.update_traces(textposition="outside")
    fig_tier.update_layout(showlegend=False)
    st.plotly_chart(fig_tier, use_container_width=True)

with col2:
    alert_counts = scores["ALERT_STATUS"].value_counts().reindex(["Green", "Yellow", "Red"]).fillna(0)
    fig_alert = px.pie(
        names=alert_counts.index,
        values=alert_counts.values,
        title="Early Warning Alert Distribution",
        color=alert_counts.index,
        color_discrete_map=ALERT_COLORS,
        hole=0.4,
    )
    st.plotly_chart(fig_alert, use_container_width=True)

business_insight(
    "The portfolio is concentrated in Tiers A-C, consistent with the dataset's overall ~8% default "
    "rate — most customers represent standard-to-good credit risk. The Alert distribution shows the "
    "share of customers requiring enhanced monitoring (Yellow) or manual review (Red); this directly "
    "drives the operational workload reviewed in the Early Warning Monitor page."
)

st.markdown("---")

# ---------------------------------------------------------------------------
# Row 2: Expected Loss by Tier & Portfolio Risk Mix
# ---------------------------------------------------------------------------
st.markdown("## Expected Loss & Portfolio Risk Mix")

col3, col4 = st.columns(2)

with col3:
    fig_el = px.bar(
        el_summary,
        x="RISK_TIER",
        y="total_expected_loss",
        title="Expected Loss by Risk Tier",
        labels={"RISK_TIER": "Risk Tier", "total_expected_loss": "Total Expected Loss"},
        color="RISK_TIER",
        color_discrete_map=TIER_COLORS,
        text=el_summary["total_expected_loss"].round(0),
    )
    fig_el.update_traces(textposition="outside")
    fig_el.update_layout(showlegend=False)
    st.plotly_chart(fig_el, use_container_width=True)

with col4:
    # Risk mix: cross-tab of Risk Tier vs Alert Status as a heatmap
    risk_mix = (
        scores.groupby(["RISK_TIER", "ALERT_STATUS"], observed=False)
        .size()
        .reset_index(name="count")
        .pivot(index="RISK_TIER", columns="ALERT_STATUS", values="count")
        .fillna(0)
    )
    fig_mix = px.imshow(
        risk_mix,
        text_auto=True,
        aspect="auto",
        color_continuous_scale="Blues",
        title="Portfolio Risk Mix: Tier vs Alert Status",
        labels={"x": "Alert Status", "y": "Risk Tier", "color": "Customers"},
    )
    st.plotly_chart(fig_mix, use_container_width=True)

business_insight(
    f"Tiers D and E make up roughly 15% of the portfolio but contribute "
    f"{el_summary[el_summary['RISK_TIER'].isin(['D','E'])]['total_expected_loss'].sum() / el_summary['total_expected_loss'].sum() * 100:.1f}% "
    "of total portfolio Expected Loss, and the per-loan EL rate rises monotonically from Tier A to Tier E — "
    "confirming the tiers correctly rank-order risk, even though the EL share is more evenly spread across "
    "tiers than a fully calibrated model would produce (see Limitations). The risk-mix heatmap shows strong "
    "consistency between the 5-tier segmentation and the 3-level alert system: Tiers A-B align with Green "
    "alerts, while Tiers D-E concentrate in Yellow/Red."
)
