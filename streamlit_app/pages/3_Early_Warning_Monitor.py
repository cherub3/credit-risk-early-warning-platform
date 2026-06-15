"""
Page 3: Early Warning Monitor

Operational monitoring page for the risk/collections team — filter the
portfolio by Risk Tier, Alert Status, and PD range, view alert-level
breakdowns, and drill into the Top 50 highest-risk customers.
"""

import plotly.express as px
import streamlit as st

from utils.data_loader import load_customer_scores
from utils.styling import apply_page_config, ALERT_COLORS, TIER_COLORS, business_insight

apply_page_config("Early Warning Monitor", page_icon="🚨")

st.title("🚨 Early Warning Monitor")
st.caption("Operational view of customers requiring monitoring or intervention.")

try:
    scores = load_customer_scores()
except FileNotFoundError:
    st.error("customer_risk_scores.csv not found. Please run Notebooks 01-07 first.")
    st.stop()

if scores.empty:
    st.warning("The customer risk scores table is empty.")
    st.stop()

# ---------------------------------------------------------------------------
# Alert-level summary cards
# ---------------------------------------------------------------------------
st.markdown("## Alert Summary")

alert_counts = scores["ALERT_STATUS"].value_counts().reindex(["Green", "Yellow", "Red"]).fillna(0).astype(int)

c1, c2, c3 = st.columns(3)
c1.metric("🟢 Green (Healthy)", f"{alert_counts['Green']:,}")
c2.metric("🟡 Yellow (Enhanced Monitoring)", f"{alert_counts['Yellow']:,}")
c3.metric("🔴 Red (Manual Review)", f"{alert_counts['Red']:,}")

st.markdown("---")

# ---------------------------------------------------------------------------
# Filters
# ---------------------------------------------------------------------------
st.markdown("## Filter Customers")

f1, f2, f3 = st.columns(3)

with f1:
    tier_options = sorted(scores["RISK_TIER"].dropna().unique().astype(str))
    selected_tiers = st.multiselect("Risk Tier", options=tier_options, default=tier_options)

with f2:
    alert_options = ["Green", "Yellow", "Red"]
    selected_alerts = st.multiselect("Alert Status", options=alert_options, default=alert_options)

with f3:
    pd_min, pd_max = float(scores["PD"].min()), float(scores["PD"].max())
    selected_pd_range = st.slider(
        "PD Range (%)",
        min_value=0.0,
        max_value=float(round(pd_max, 1)),
        value=(0.0, float(round(pd_max, 1))),
        step=0.5,
    )

# Apply filters
filtered = scores.copy()

if selected_tiers:
    filtered = filtered[filtered["RISK_TIER"].astype(str).isin(selected_tiers)]
else:
    filtered = filtered.iloc[0:0]  # empty selection -> empty result

if selected_alerts:
    filtered = filtered[filtered["ALERT_STATUS"].astype(str).isin(selected_alerts)]
else:
    filtered = filtered.iloc[0:0]

filtered = filtered[(filtered["PD"] >= selected_pd_range[0]) & (filtered["PD"] <= selected_pd_range[1])]

st.markdown(f"**{len(filtered):,} customers** match the current filters (out of {len(scores):,} total).")

if filtered.empty:
    st.warning("No customers match the selected filters. Try widening your selection.")
else:
    display_cols = [
        "SK_ID_CURR", "PD", "RISK_TIER", "ALERT_STATUS",
        "ACTION_RECOMMENDATION", "RECOMMENDED_INTEREST_RATE", "EXPECTED_LOSS", "TOP_SHAP_DRIVER",
    ]
    st.dataframe(
        filtered[display_cols].sort_values("PD", ascending=False).reset_index(drop=True),
        use_container_width=True,
        height=350,
    )

st.markdown("---")

# ---------------------------------------------------------------------------
# Top 50 Highest Risk Customers
# ---------------------------------------------------------------------------
st.markdown("## 🔴 Top 50 Highest-Risk Customers")
st.caption("Highest-PD customers in the portfolio — the priority worklist for the risk team.")

top_50 = scores.sort_values("PD", ascending=False).head(50)
display_cols = [
    "SK_ID_CURR", "PD", "RISK_TIER", "ALERT_STATUS",
    "ACTION_RECOMMENDATION", "RECOMMENDED_INTEREST_RATE", "EXPECTED_LOSS", "TOP_SHAP_DRIVER",
]
st.dataframe(top_50[display_cols].reset_index(drop=True), use_container_width=True, height=400)

t1, t2, t3 = st.columns(3)
t1.metric("Avg PD (Top 50)", f"{top_50['PD'].mean():.2f}%")
t2.metric("Total Expected Loss (Top 50)", f"{top_50['EXPECTED_LOSS'].sum():,.0f}")
t3.metric("All in Tier E?", "Yes" if (top_50["RISK_TIER"] == "E").all() else "No")

business_insight(
    "The Top 50 table is a direct, ready-to-use worklist for the risk operations team — each "
    "`SK_ID_CURR` can be routed to a manual review queue with its PD, tier, recommended action, "
    "pricing, and expected loss already attached. Customers flagged **🔴 Red** require the most "
    "urgent attention: typical recommended actions include credit limit reduction, restructuring "
    "offers, or proactive collections outreach, while **🟡 Yellow** customers warrant enhanced "
    "monitoring before they escalate to Red."
)
