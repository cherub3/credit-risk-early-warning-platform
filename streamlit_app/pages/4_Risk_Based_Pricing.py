"""
Page 4: Risk-Based Pricing

Displays the risk-based pricing framework (base rate + risk premium per
tier) and provides an interactive "Pricing Simulator" where a user can
enter a hypothetical PD and immediately see the resulting risk tier and
recommended interest rate.
"""

import plotly.express as px
import streamlit as st

from utils.data_loader import load_risk_tier_summary, load_customer_scores
from utils.styling import apply_page_config, TIER_COLORS, business_insight

apply_page_config("Risk-Based Pricing", page_icon="💰")

st.title("💰 Risk-Based Pricing")
st.caption("Pricing framework: how PD translates into a recommended interest rate.")

# ---------------------------------------------------------------------------
# Pricing constants (must match Notebook 07, Section 7)
# ---------------------------------------------------------------------------
BASE_RATE = 8.0
RISK_PREMIUM = {"A": 0.0, "B": 1.0, "C": 2.5, "D": 4.0, "E": 6.0}
TIER_POPULATION_SHARE = {
    "A": "Bottom 40%",
    "B": "Next 25%",
    "C": "Next 20%",
    "D": "Next 10%",
    "E": "Top 5%",
}

# Tier cutoffs are portfolio-relative (quantiles of the scored population's PD),
# not fixed PD bands - see Notebook 07, Section 4 for the rationale.
_scores = load_customer_scores()
_tier_quantiles = _scores["PD"].quantile([0.40, 0.65, 0.85, 0.95]).values
TIER_THRESHOLDS = {
    "A": f"PD < {_tier_quantiles[0]:.1f}%",
    "B": f"{_tier_quantiles[0]:.1f}% <= PD < {_tier_quantiles[1]:.1f}%",
    "C": f"{_tier_quantiles[1]:.1f}% <= PD < {_tier_quantiles[2]:.1f}%",
    "D": f"{_tier_quantiles[2]:.1f}% <= PD < {_tier_quantiles[3]:.1f}%",
    "E": f"PD >= {_tier_quantiles[3]:.1f}%",
}


def pd_to_tier(pd_percent: float) -> str:
    """Map a PD percentage to a risk tier using the current portfolio's quantile cutoffs."""
    if pd_percent < _tier_quantiles[0]:
        return "A"
    elif pd_percent < _tier_quantiles[1]:
        return "B"
    elif pd_percent < _tier_quantiles[2]:
        return "C"
    elif pd_percent < _tier_quantiles[3]:
        return "D"
    else:
        return "E"


# ---------------------------------------------------------------------------
# Pricing Framework Table
# ---------------------------------------------------------------------------
st.markdown("## Pricing Framework")
st.markdown(
    """
    Recommended interest rates are calculated as:

    ```
    Recommended Rate = Base Rate (8%) + Risk Premium(Tier)
    ```

    Higher-risk tiers receive a higher risk premium so that interest income
    on a segment is roughly proportional to the losses that segment is
    expected to generate.
    """
)

framework_df = []
for tier in ["A", "B", "C", "D", "E"]:
    framework_df.append({
        "Risk Tier": tier,
        "Portfolio Share": TIER_POPULATION_SHARE[tier],
        "PD Range (this portfolio)": TIER_THRESHOLDS[tier],
        "Risk Premium": f"+{RISK_PREMIUM[tier]:.1f}%",
        "Recommended Rate": f"{BASE_RATE + RISK_PREMIUM[tier]:.1f}%",
    })

import pandas as pd
framework_df = pd.DataFrame(framework_df)
st.dataframe(framework_df, use_container_width=True, hide_index=True)

fig = px.bar(
    framework_df,
    x="Risk Tier",
    y=[BASE_RATE + RISK_PREMIUM[t] for t in framework_df["Risk Tier"]],
    title="Recommended Interest Rate by Risk Tier",
    labels={"y": "Recommended Interest Rate (%)", "x": "Risk Tier"},
    color="Risk Tier",
    color_discrete_map=TIER_COLORS,
    text=[f"{BASE_RATE + RISK_PREMIUM[t]:.1f}%" for t in framework_df["Risk Tier"]],
)
fig.update_traces(textposition="outside")
fig.update_layout(showlegend=False, yaxis_title="Recommended Interest Rate (%)", yaxis_range=[0, 16])
st.plotly_chart(fig, use_container_width=True)

st.markdown("---")

# ---------------------------------------------------------------------------
# Customer Pricing Simulator
# ---------------------------------------------------------------------------
st.markdown("## 🧮 Customer Pricing Simulator")
st.markdown("Enter a hypothetical Probability of Default to see the resulting risk tier and recommended rate.")

pd_input = st.slider("Probability of Default (PD %)", min_value=0.0, max_value=100.0, value=35.0, step=0.1)

tier = pd_to_tier(pd_input)
rate = BASE_RATE + RISK_PREMIUM[tier]
tier_color = TIER_COLORS[tier]

s1, s2, s3 = st.columns(3)
with s1:
    st.metric("Input PD", f"{pd_input:.2f}%")
with s2:
    st.markdown(
        f"<div style='padding:0.8rem;border-radius:0.5rem;background-color:{tier_color}22;"
        f"border:2px solid {tier_color};text-align:center;'>"
        f"<b>Risk Tier</b><h2 style='margin:0;color:{tier_color};'>{tier}</h2></div>",
        unsafe_allow_html=True,
    )
with s3:
    st.metric("Recommended Interest Rate", f"{rate:.2f}%", help=f"Base 8% + {RISK_PREMIUM[tier]:.1f}% premium for Tier {tier}")

st.markdown("---")

# ---------------------------------------------------------------------------
# Tier summary from the actual scored portfolio
# ---------------------------------------------------------------------------
st.markdown("## Portfolio Pricing Breakdown")

try:
    tier_summary = load_risk_tier_summary()
    display_cols = [c for c in ["RISK_TIER", "customer_count", "avg_pd_percent", "recommended_rate"] if c in tier_summary.columns]
    st.dataframe(tier_summary[display_cols], use_container_width=True, hide_index=True)
except FileNotFoundError:
    st.info("risk_tier_summary.csv not found — run Notebooks 01-07 to generate portfolio pricing data.")

business_insight(
    "Risk-based pricing ensures interest income is aligned with expected losses across the risk "
    "spectrum: Tier A customers (the bottom 40% of the portfolio by relative risk) receive the most "
    "competitive rate of 8%, while Tier E customers (the riskiest 5%) are priced at 14% to reflect "
    "their substantially higher expected loss contribution. Tier cutoffs are defined relative to this "
    "scored portfolio (see About the Model) rather than fixed PD bands, since the model's raw PD score "
    "is not yet calibrated to an absolute probability scale. Every recommended rate is still fully "
    "traceable: PD -> Risk Tier -> Rate, giving a pricing committee a transparent, auditable decision "
    "trail. This is a simplified, illustrative model — real-world pricing also incorporates funding "
    "costs, competitive positioning, and regulatory constraints."
)
