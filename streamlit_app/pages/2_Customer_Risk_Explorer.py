"""
Page 2: Customer Risk Explorer

Allows a user to search for an individual customer by SK_ID_CURR and view
their full risk profile: PD, risk tier, alert status, recommended rate,
expected loss, and top SHAP driver — with color-coded indicators.
"""

import plotly.graph_objects as go
import streamlit as st

from utils.data_loader import load_customer_scores, get_customer_record
from utils.styling import apply_page_config, TIER_COLORS, ALERT_COLORS, ALERT_EMOJI, business_insight

apply_page_config("Customer Risk Explorer", page_icon="🔍")

st.title("🔍 Customer Risk Explorer")
st.caption("Look up an individual customer's full risk profile.")

try:
    scores = load_customer_scores()
except FileNotFoundError:
    st.error("customer_risk_scores.csv not found. Please run Notebooks 01-07 first.")
    st.stop()

if scores.empty:
    st.warning("The customer risk scores table is empty.")
    st.stop()

# ---------------------------------------------------------------------------
# Customer ID search
# ---------------------------------------------------------------------------
st.markdown("## Search Customer")

available_ids = scores["SK_ID_CURR"].tolist()

col_search, col_random = st.columns([3, 1])
with col_search:
    customer_id_input = st.number_input(
        "Enter Customer ID (SK_ID_CURR)",
        min_value=int(scores["SK_ID_CURR"].min()),
        max_value=int(scores["SK_ID_CURR"].max()),
        value=int(scores["SK_ID_CURR"].iloc[0]),
        step=1,
        format="%d",
    )
with col_random:
    st.write("")  # vertical spacer
    st.write("")
    if st.button("🎲 Random Customer"):
        customer_id_input = int(scores["SK_ID_CURR"].sample(1).iloc[0])
        st.session_state["random_id"] = customer_id_input

if "random_id" in st.session_state:
    customer_id_input = st.session_state["random_id"]

record = get_customer_record(scores, customer_id_input)

if record.empty:
    st.error(
        f"Customer ID `{customer_id_input}` was not found in the scored test set. "
        "Try a different ID (e.g. one of the IDs visible in the Early Warning Monitor table)."
    )
    st.stop()

row = record.iloc[0]

st.markdown("---")

# ---------------------------------------------------------------------------
# Customer profile section
# ---------------------------------------------------------------------------
st.markdown(f"## Customer Profile — `{int(row['SK_ID_CURR'])}`")

tier = row["RISK_TIER"]
alert = row["ALERT_STATUS"]
tier_color = TIER_COLORS.get(tier, "#999999")
alert_color = ALERT_COLORS.get(alert, "#999999")
alert_emoji = ALERT_EMOJI.get(alert, "⚪")

c1, c2, c3, c4 = st.columns(4)

with c1:
    st.markdown(
        f"<div style='padding:1rem;border-radius:0.5rem;background-color:{tier_color}22;"
        f"border:2px solid {tier_color};text-align:center;'>"
        f"<h4 style='margin:0;color:{tier_color};'>Risk Tier</h4>"
        f"<h2 style='margin:0;color:{tier_color};'>{tier}</h2></div>",
        unsafe_allow_html=True,
    )

with c2:
    st.markdown(
        f"<div style='padding:1rem;border-radius:0.5rem;background-color:{alert_color}22;"
        f"border:2px solid {alert_color};text-align:center;'>"
        f"<h4 style='margin:0;color:{alert_color};'>Alert Status</h4>"
        f"<h2 style='margin:0;color:{alert_color};'>{alert_emoji} {alert}</h2></div>",
        unsafe_allow_html=True,
    )

with c3:
    st.metric("Probability of Default", f"{row['PD']:.2f}%")

with c4:
    st.metric("Recommended Interest Rate", f"{row['RECOMMENDED_INTEREST_RATE']:.2f}%")

st.markdown("")

c5, c6 = st.columns(2)
with c5:
    st.metric("Expected Loss", f"{row['EXPECTED_LOSS']:,.2f}")
with c6:
    st.markdown("**Recommended Action**")
    st.markdown(f"#### {row['ACTION_RECOMMENDATION']}")

st.markdown("---")

# ---------------------------------------------------------------------------
# PD Gauge
# ---------------------------------------------------------------------------
st.markdown("## Risk Gauge")

fig = go.Figure(
    go.Indicator(
        mode="gauge+number",
        value=row["PD"],
        title={"text": "Probability of Default (%)"},
        gauge={
            "axis": {"range": [0, 100]},
            "bar": {"color": tier_color},
            "steps": [
                {"range": [0, 20], "color": "lightgreen"},
                {"range": [20, 40], "color": "palegreen"},
                {"range": [40, 60], "color": "khaki"},
                {"range": [60, 80], "color": "lightsalmon"},
                {"range": [80, 100], "color": "lightcoral"},
            ],
        },
    )
)
fig.update_layout(height=300, margin=dict(t=50, b=10))
st.plotly_chart(fig, use_container_width=True)

st.markdown("---")

# ---------------------------------------------------------------------------
# Top SHAP Driver
# ---------------------------------------------------------------------------
st.markdown("## Why This Customer?")
st.markdown(
    f"The single largest factor pushing this customer's risk score is: "
    f"**`{row['TOP_SHAP_DRIVER']}`**"
)
st.caption(
    "This is the feature with the highest individual SHAP contribution for this customer, "
    "computed from the trained XGBoost model. For a full breakdown of global risk drivers, "
    "visit the Explainability Center page."
)

business_insight(
    f"Customer {int(row['SK_ID_CURR'])} falls into **Risk Tier {tier}** with a PD of "
    f"{row['PD']:.2f}%, triggering a **{alert_emoji} {alert}** alert and a recommended action of "
    f"**'{row['ACTION_RECOMMENDATION']}'**. Based on this tier, the recommended interest rate is "
    f"**{row['RECOMMENDED_INTEREST_RATE']:.2f}%**, and the bank's expected monetary loss on this "
    f"customer's loan is approximately **{row['EXPECTED_LOSS']:,.0f}**. The primary driver of this "
    f"customer's risk score is **{row['TOP_SHAP_DRIVER']}**."
)
