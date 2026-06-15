# Credit Risk Early Warning & Risk-Based Pricing Platform — Dashboard

A Streamlit application presenting the outputs of Notebooks 01-07 as a
business-facing credit risk dashboard.

## Project Structure

```
streamlit_app/
├── app.py                          # Entry point / Home page
├── pages/
│   ├── 1_Executive_Dashboard.py    # Portfolio KPIs & charts
│   ├── 2_Customer_Risk_Explorer.py # Single-customer lookup
│   ├── 3_Early_Warning_Monitor.py  # Alert filtering & Top 50 high-risk
│   ├── 4_Risk_Based_Pricing.py     # Pricing framework & simulator
│   ├── 5_Portfolio_Analytics.py    # Exposure, EL, distributions
│   ├── 6_Explainability_Center.py  # SHAP global & per-customer
│   └── 7_About_The_Model.py        # Project docs & architecture
├── utils/
│   ├── data_loader.py              # Cached CSV loaders
│   └── styling.py                  # Colors, KPI helpers, page config
├── assets/                          # (reserved for static images, if added)
└── requirements.txt
```

## Prerequisites

Run Notebooks 01-07 first so that the following files exist in `../outputs/`:

- `customer_risk_scores.csv`
- `risk_tier_summary.csv`
- `portfolio_risk_summary.csv`
- `expected_loss_summary.csv`
- `shap_summary.csv`

## Setup & Run

```bash
cd streamlit_app
pip install -r requirements.txt
streamlit run app.py
```

The app will open at `http://localhost:8501`. Use the sidebar to navigate
between the 7 pages.
