"""
Page 7: About The Model

Static documentation page explaining the project's data sources,
modeling approach, and the business frameworks (risk segmentation,
early warning, pricing, expected loss) implemented in Notebook 07.
"""

import streamlit as st
from utils.styling import apply_page_config

apply_page_config("About The Model", page_icon="ℹ️")

st.title("ℹ️ About The Model")
st.caption("Project overview, data sources, modeling approach, and business frameworks.")

# ---------------------------------------------------------------------------
# Project Overview
# ---------------------------------------------------------------------------
st.markdown("## Project Overview")
st.markdown(
    """
    The **Credit Risk Early Warning & Risk-Based Pricing Platform** is an end-to-end credit risk
    analytics project built on the **Home Credit Default Risk** dataset (Kaggle). It demonstrates
    a realistic, bank-style workflow: from raw application/bureau/previous-application data, through
    feature engineering and model training, to a business-facing decision layer (risk segmentation,
    early warning alerts, risk-based pricing, and expected loss estimation) presented in this
    Streamlit dashboard.
    """
)

st.markdown("---")

# ---------------------------------------------------------------------------
# Data Sources
# ---------------------------------------------------------------------------
st.markdown("## Data Sources")
st.markdown(
    """
    | Source | Description |
    |---|---|
    | **application_train** | Core loan application data — demographics, income, loan amount, employment history, and the `TARGET` (default) label. |
    | **bureau** | Each customer's credit history from other financial institutions (Credit Bureau), aggregated into 13 features (e.g., active loan count, total debt, overdue amounts). |
    | **previous_application** | The customer's previous loan applications with this lender, aggregated into 12 features (e.g., approval/refusal ratios, average credit amount). |
    """
)

st.markdown("---")

# ---------------------------------------------------------------------------
# Models
# ---------------------------------------------------------------------------
st.markdown("## Models")
st.markdown(
    """
    | Model | Role |
    |---|---|
    | **Logistic Regression** | Interpretable baseline model — coefficients directly indicate the direction and relative strength of each feature's effect on default risk. |
    | **XGBoost** | Production model — gradient-boosted trees, tuned via `RandomizedSearchCV`, providing higher predictive performance (AUC) and the basis for SHAP-based explanations used throughout this dashboard. |

    Both models were trained on an identical 80/20 stratified train/test split
    (`random_state=42`) to ensure a fair comparison. The XGBoost model's predicted
    probabilities (`PD_SCORE`) power every page in this dashboard.
    """
)

st.markdown("---")

# ---------------------------------------------------------------------------
# Business Frameworks
# ---------------------------------------------------------------------------
st.markdown("## Business Frameworks")

with st.expander("📊 Risk Segmentation (Tiers A-E)", expanded=True):
    st.markdown(
        """
        Each customer is assigned to one of five risk tiers based on their **rank within the
        scored portfolio** (a quantile/portfolio-relative approach), not a fixed PD band. This is
        because the XGBoost model's raw PD score is uncalibrated — `scale_pos_weight` was used to
        handle class imbalance during training, which shifts the raw probability distribution
        upward (median raw PD ≈ 37% vs. a true population default rate of ≈ 8%). Fixed PD bands
        (e.g. "PD < 2% = Tier A") would put roughly 80% of customers in Tier E. Instead, tier
        cutoffs are recomputed from the current scored portfolio's PD distribution:

        | Tier | Portfolio Share | Interpretation |
        |---|---|---|
        | A | Bottom 40% | Lowest relative risk — eligible for the best terms |
        | B | Next 25% | Below-average risk — standard approval |
        | C | Next 20% | Average risk — standard monitoring |
        | D | Next 10% | Above-average risk — closer monitoring |
        | E | Top 5% | Highest relative risk — manual underwriting review |

        See Notebook 07, Section 4 for the full rationale and the resulting PD cutoffs.
        """
    )

with st.expander("🚨 Early Warning Logic (Green / Yellow / Red)"):
    st.markdown(
        """
        A simpler 3-level alert system for **operational monitoring**, also defined using
        portfolio-relative PD quantiles for the same reason as the risk tiers above:

        | Alert | Portfolio Share | Action |
        |---|---|---|
        | 🟢 Green | Bottom 50% | Standard monitoring |
        | 🟡 Yellow | Next 35% | Enhanced monitoring |
        | 🔴 Red | Top 15% | Manual review required |
        """
    )

with st.expander("💰 Risk-Based Pricing"):
    st.markdown(
        """
        ```
        Recommended Rate = Base Rate (8%) + Risk Premium(Tier)
        ```

        | Tier | Risk Premium | Recommended Rate |
        |---|---|---|
        | A | +0.0% | 8.0% |
        | B | +1.0% | 9.0% |
        | C | +2.5% | 10.5% |
        | D | +4.0% | 12.0% |
        | E | +6.0% | 14.0% |

        This ensures interest income scales with the expected loss of each segment, rather than
        applying a single rate across all customers regardless of risk.
        """
    )

with st.expander("📉 Expected Loss Framework"):
    st.markdown(
        """
        ```
        Expected Loss (EL) = PD x EAD x LGD
        ```

        - **PD (Probability of Default):** the model's predicted probability of default.
        - **EAD (Exposure at Default):** approximated as the loan amount (`AMT_CREDIT`).
        - **LGD (Loss Given Default):** fixed at **45%**, a common industry assumption for
          unsecured retail credit.

        EL converts an abstract probability into a **monetary** risk figure — the basis for
        the Portfolio Analytics and Executive Dashboard pages.
        """
    )

st.markdown("---")

# ---------------------------------------------------------------------------
# Project Architecture Diagram
# ---------------------------------------------------------------------------
st.markdown("## Project Architecture")

st.markdown(
    """
    ```
    Raw Data (application_train, bureau, previous_application)
            │
            ▼
    Notebook 01: EDA  ──────────────────────────────────────────►  Data understanding
            │
            ▼
    Notebooks 02-03: Bureau & Previous Application Aggregation
            │
            ▼
    Notebook 04: Master Dataset Creation & Feature Engineering
            │
            ▼
    Notebook 05: Logistic Regression Baseline  ─────┐
            │                                         │
            ▼                                         ▼
    Notebook 06: XGBoost + SHAP Explainability ◄──────┘
            │
            ▼
    Notebook 07: Risk Intelligence Layer
      (Risk Tiers, Early Warning, Pricing, Expected Loss, SHAP Drivers)
            │
            ▼
    Streamlit Dashboard (this app)
      ├─ Executive Dashboard
      ├─ Customer Risk Explorer
      ├─ Early Warning Monitor
      ├─ Risk-Based Pricing
      ├─ Portfolio Analytics
      ├─ Explainability Center
      └─ About The Model
    ```
    """
)

st.markdown("---")
st.caption(
    "This project is for educational/portfolio purposes. Pricing and risk thresholds are "
    "simplified, illustrative business rules and do not reflect any specific institution's "
    "actual policies."
)
