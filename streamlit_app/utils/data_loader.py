"""
Data loading utilities for the Credit Risk Early Warning & Risk-Based Pricing Platform.

All CSV outputs produced by Notebook 07 are loaded here with caching so that
navigating between pages does not re-read the files from disk every time.
"""

import os
import pandas as pd
import streamlit as st

# All output CSVs were generated in ../outputs/ relative to this streamlit_app/ folder
OUTPUTS_DIR = os.path.join(os.path.dirname(__file__), "..", "..", "outputs")

CUSTOMER_SCORES_PATH = os.path.join(OUTPUTS_DIR, "customer_risk_scores.csv")
RISK_TIER_SUMMARY_PATH = os.path.join(OUTPUTS_DIR, "risk_tier_summary.csv")
PORTFOLIO_SUMMARY_PATH = os.path.join(OUTPUTS_DIR, "portfolio_risk_summary.csv")
EXPECTED_LOSS_SUMMARY_PATH = os.path.join(OUTPUTS_DIR, "expected_loss_summary.csv")
SHAP_SUMMARY_PATH = os.path.join(OUTPUTS_DIR, "shap_summary.csv")


@st.cache_data
def load_customer_scores() -> pd.DataFrame:
    """Load the final per-customer risk scoring table (Notebook 07, Section 12)."""
    df = pd.read_csv(CUSTOMER_SCORES_PATH)

    # Defensive cleanup: enforce expected ordering for categorical columns so that
    # charts and filters always display tiers/alerts in a sensible order.
    tier_order = ["A", "B", "C", "D", "E"]
    alert_order = ["Green", "Yellow", "Red"]

    if "RISK_TIER" in df.columns:
        df["RISK_TIER"] = pd.Categorical(df["RISK_TIER"], categories=tier_order, ordered=True)
    if "ALERT_STATUS" in df.columns:
        df["ALERT_STATUS"] = pd.Categorical(df["ALERT_STATUS"], categories=alert_order, ordered=True)

    return df


@st.cache_data
def load_risk_tier_summary() -> pd.DataFrame:
    """Load tier-level summary: customer counts, exposure, EL, and recommended rates."""
    df = pd.read_csv(RISK_TIER_SUMMARY_PATH)
    tier_order = ["A", "B", "C", "D", "E"]
    df["RISK_TIER"] = pd.Categorical(df["RISK_TIER"], categories=tier_order, ordered=True)
    return df.sort_values("RISK_TIER").reset_index(drop=True)


@st.cache_data
def load_portfolio_summary() -> dict:
    """Load portfolio-level KPIs as a simple metric -> value dictionary."""
    df = pd.read_csv(PORTFOLIO_SUMMARY_PATH)
    return dict(zip(df["metric"], df["value"]))


@st.cache_data
def load_expected_loss_summary() -> pd.DataFrame:
    """Load tier-level Expected Loss breakdown."""
    df = pd.read_csv(EXPECTED_LOSS_SUMMARY_PATH)
    tier_order = ["A", "B", "C", "D", "E"]
    df["RISK_TIER"] = pd.Categorical(df["RISK_TIER"], categories=tier_order, ordered=True)
    return df.sort_values("RISK_TIER").reset_index(drop=True)


@st.cache_data
def load_shap_summary() -> pd.DataFrame:
    """Load global SHAP feature importance (mean absolute SHAP value per feature)."""
    df = pd.read_csv(SHAP_SUMMARY_PATH)
    return df.sort_values("mean_abs_shap", ascending=False).reset_index(drop=True)


def get_customer_record(df: pd.DataFrame, customer_id) -> pd.DataFrame:
    """
    Look up a single customer by SK_ID_CURR.

    Returns an empty DataFrame if the customer ID is not found, so calling
    pages can handle the "not found" case gracefully without raising.
    """
    return df[df["SK_ID_CURR"] == customer_id]
