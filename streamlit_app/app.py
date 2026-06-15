"""
Credit Risk Early Warning & Risk-Based Pricing Platform
=========================================================

Main entry point for the Streamlit application. This file renders the
landing/home page and relies on Streamlit's native multipage support
(the `pages/` folder) for sidebar navigation to the other 6 pages.

Run with:
    streamlit run app.py
"""

import streamlit as st
from utils.styling import apply_page_config, PRIMARY_COLOR
from utils.data_loader import load_customer_scores, load_portfolio_summary

apply_page_config("Home", page_icon="🏦")

# ---------------------------------------------------------------------------
# Header
# ---------------------------------------------------------------------------
st.title("🏦 Credit Risk Early Warning & Risk-Based Pricing Platform")
st.markdown(
    """
    A decision-support analytics platform for retail credit risk management,
    built on the **Home Credit Default Risk** dataset. This application turns
    a trained machine learning model into business-ready outputs: risk
    segmentation, early-warning alerts, risk-based pricing, and expected loss
    estimation.
    """
)

st.markdown("---")

# ---------------------------------------------------------------------------
# Headline portfolio KPIs (loaded with graceful error handling)
# ---------------------------------------------------------------------------
try:
    scores = load_customer_scores()
    portfolio = load_portfolio_summary()

    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Total Customers Scored", f"{int(float(portfolio.get('total_customers', len(scores)))):,}")
    with col2:
        st.metric("Average PD", f"{float(portfolio.get('avg_pd_percent', scores['PD'].mean())):.2f}%")
    with col3:
        high_risk = scores["RISK_TIER"].isin(["D", "E"]).sum()
        st.metric("High-Risk Customers (D/E)", f"{high_risk:,}")
    with col4:
        total_el = float(portfolio.get("total_expected_loss", scores["EXPECTED_LOSS"].sum()))
        st.metric("Portfolio Expected Loss", f"{total_el:,.0f}")

except FileNotFoundError:
    st.error(
        "Could not find the output files from Notebook 07. "
        "Please run notebooks 01-07 first to generate the `outputs/` folder "
        "(`customer_risk_scores.csv`, `portfolio_risk_summary.csv`, etc.)."
    )

st.markdown("---")

# ---------------------------------------------------------------------------
# Navigation guide
# ---------------------------------------------------------------------------
st.markdown("## 📂 Explore the Platform")
st.markdown(
    """
    Use the **sidebar** to navigate between pages:

    | Page | What it answers |
    |---|---|
    | **📊 Executive Dashboard** | What does the overall portfolio risk look like? |
    | **🔍 Customer Risk Explorer** | What is this specific customer's risk profile? |
    | **🚨 Early Warning Monitor** | Which customers need intervention right now? |
    | **💰 Risk-Based Pricing** | What interest rate should we offer this customer? |
    | **📈 Portfolio Analytics** | How is risk and exposure distributed across the book? |
    | **🧠 Explainability Center** | *Why* is a customer (or the model overall) flagged as risky? |
    | **ℹ️ About The Model** | How was this platform built, end-to-end? |
    """
)

st.markdown("---")
st.caption(
    "Built with Streamlit, Pandas, NumPy, Plotly, Scikit-Learn, XGBoost, and SHAP. "
    "Data source: Home Credit Default Risk (Kaggle)."
)
