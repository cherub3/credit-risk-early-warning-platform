"""
Shared styling constants and small UI helper functions used across all pages
of the Credit Risk Early Warning & Risk-Based Pricing Platform dashboard.
"""

import streamlit as st

# ---------------------------------------------------------------------------
# Color palettes — kept consistent with the notebooks (01-07) for continuity
# ---------------------------------------------------------------------------
TIER_COLORS = {
    "A": "#2A9D8F",
    "B": "#8AB17D",
    "C": "#E9C46A",
    "D": "#F4A261",
    "E": "#E63946",
}

ALERT_COLORS = {
    "Green": "#2A9D8F",
    "Yellow": "#E9C46A",
    "Red": "#E63946",
}

ALERT_EMOJI = {
    "Green": "🟢",
    "Yellow": "🟡",
    "Red": "🔴",
}

PRIMARY_COLOR = "#264653"


def apply_page_config(page_title: str, page_icon: str = "💳"):
    """Apply a consistent wide-layout page configuration. Call once per page."""
    st.set_page_config(
        page_title=f"{page_title} | Credit Risk Platform",
        page_icon=page_icon,
        layout="wide",
        initial_sidebar_state="expanded",
    )


def render_kpi_row(kpis: list[dict]):
    """
    Render a row of KPI metric cards.

    Each item in `kpis` should be a dict with keys: label, value, and
    optionally help (a tooltip string).
    """
    cols = st.columns(len(kpis))
    for col, kpi in zip(cols, kpis):
        with col:
            st.metric(label=kpi["label"], value=kpi["value"], help=kpi.get("help"))


def alert_badge(alert_status: str) -> str:
    """Return a small emoji + text badge for an alert status, used in tables/text."""
    emoji = ALERT_EMOJI.get(alert_status, "⚪")
    return f"{emoji} {alert_status}"


def tier_badge(tier: str) -> str:
    """Return a colored-square + tier letter badge for display in markdown."""
    color = TIER_COLORS.get(tier, "#999999")
    return f"<span style='color:{color}; font-weight:700; font-size:1.1rem;'>● Tier {tier}</span>"


def section_header(title: str, subtitle: str = ""):
    """Render a consistent section header with optional subtitle."""
    st.markdown(f"### {title}")
    if subtitle:
        st.caption(subtitle)


def business_insight(text: str):
    """Render a styled 'Business Interpretation' callout box."""
    st.info(f"**Business Interpretation:** {text}")
