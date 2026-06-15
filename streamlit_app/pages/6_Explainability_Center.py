"""
Page 6: Explainability Center

Surfaces SHAP-based model explanations: global feature importance, the
most common top-risk-drivers among high-risk customers, and a per-customer
explanation lookup.
"""

import plotly.express as px
import streamlit as st

from utils.data_loader import load_customer_scores, load_shap_summary, get_customer_record
from utils.styling import apply_page_config, TIER_COLORS, business_insight

apply_page_config("Explainability Center", page_icon="🧠")

st.title("🧠 Explainability Center")
st.caption("Understand *why* the model assigns a given risk score — globally and per customer.")

try:
    scores = load_customer_scores()
except FileNotFoundError:
    st.error("customer_risk_scores.csv not found. Please run Notebooks 01-07 first.")
    st.stop()

try:
    shap_summary = load_shap_summary()
except FileNotFoundError:
    shap_summary = None

# ---------------------------------------------------------------------------
# Global Feature Importance
# ---------------------------------------------------------------------------
st.markdown("## Global Feature Importance")

if shap_summary is not None and not shap_summary.empty:
    top_n = st.slider("Number of top features to display", min_value=5, max_value=30, value=15)
    top_features = shap_summary.head(top_n)

    fig = px.bar(
        top_features.sort_values("mean_abs_shap"),
        x="mean_abs_shap",
        y="feature",
        orientation="h",
        title=f"Top {top_n} Features by Mean |SHAP Value|",
        labels={"mean_abs_shap": "Mean |SHAP Value|", "feature": "Feature"},
        color="mean_abs_shap",
        color_continuous_scale="Blues",
    )
    fig.update_layout(height=max(400, 25 * top_n), coloraxis_showscale=False)
    st.plotly_chart(fig, use_container_width=True)

    business_insight(
        "These are the features that, on average, have the largest impact (positive or negative) "
        "on the model's predicted Probability of Default across the entire test population. "
        "Features like external bureau scores (`EXT_SOURCE_*`), debt-burden ratios "
        "(`ANNUITY_TO_INCOME_RATIO`, `CREDIT_TO_INCOME_RATIO`), and bureau delinquency signals "
        "typically dominate — consistent with standard credit risk underwriting practice."
    )
else:
    st.info("shap_summary.csv not found — run Notebooks 01-07 to generate global SHAP importance.")

st.markdown("---")

# ---------------------------------------------------------------------------
# Top Risk Drivers among high-risk customers
# ---------------------------------------------------------------------------
st.markdown("## Top Risk Drivers — High-Risk Customers (Tier D & E)")

high_risk = scores[scores["RISK_TIER"].isin(["D", "E"])]

if high_risk.empty:
    st.info("No Tier D/E customers found in the scored portfolio.")
else:
    driver_counts = high_risk["TOP_SHAP_DRIVER"].value_counts().head(10)
    fig = px.bar(
        x=driver_counts.values,
        y=driver_counts.index,
        orientation="h",
        title="Most Common 'Top Individual Risk Driver' — Tier D & E Customers",
        labels={"x": "Number of Customers", "y": "Top SHAP Driver"},
        color=driver_counts.values,
        color_continuous_scale="Reds",
    )
    fig.update_layout(yaxis=dict(autorange="reversed"), height=450, coloraxis_showscale=False)
    st.plotly_chart(fig, use_container_width=True)

    business_insight(
        "Each high-risk customer has an individual feature that contributes most to their elevated "
        "PD score. Aggregating these 'top drivers' across Tier D/E customers reveals which factors "
        "most frequently push individuals into the high-risk segment — giving the risk team a "
        "prioritized list of factors to consider when designing intervention or restructuring offers."
    )

st.markdown("---")

# ---------------------------------------------------------------------------
# Customer-Level Explanation
# ---------------------------------------------------------------------------
st.markdown("## Customer-Level Explanation")

customer_id_input = st.number_input(
    "Enter Customer ID (SK_ID_CURR)",
    min_value=int(scores["SK_ID_CURR"].min()),
    max_value=int(scores["SK_ID_CURR"].max()),
    value=int(scores["SK_ID_CURR"].iloc[0]),
    step=1,
    format="%d",
    key="explain_customer_id",
)

record = get_customer_record(scores, customer_id_input)

if record.empty:
    st.error(f"Customer ID `{customer_id_input}` was not found in the scored test set.")
else:
    row = record.iloc[0]
    tier_color = TIER_COLORS.get(row["RISK_TIER"], "#999999")

    e1, e2, e3 = st.columns(3)
    e1.metric("Risk Tier", row["RISK_TIER"])
    e2.metric("Probability of Default", f"{row['PD']:.2f}%")
    e3.metric("Top Risk Driver", row["TOP_SHAP_DRIVER"])

    st.markdown(
        f"""
        For customer **`{int(row['SK_ID_CURR'])}`**, the single largest contributor to their
        predicted Probability of Default of **{row['PD']:.2f}%** is **`{row['TOP_SHAP_DRIVER']}`**.
        This customer falls into **Risk Tier {row['RISK_TIER']}**, triggering a
        **{row['ALERT_STATUS']}** alert with a recommended action of
        **'{row['ACTION_RECOMMENDATION']}'**.
        """
    )

    business_insight(
        "Per-customer SHAP explanations turn an opaque model score into a plain-language "
        "justification — essential for both internal risk review and (in many jurisdictions) "
        "regulatory requirements around explaining adverse credit decisions to customers."
    )
