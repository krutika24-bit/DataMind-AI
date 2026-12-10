"""
Page 6: AI-Powered Business Insights

Analyzes the uploaded dataset and generates:
1. Important data patterns
2. Positive and negative trends
3. Unusual observations
4. Important correlations
5. Business opportunities
6. Possible risks
7. Actionable recommendations

Statistical facts are computed locally and sent to the OpenRouter AI model.
AI-generated interpretations are clearly separated from computed facts.
"""

import streamlit as st
import pandas as pd
from typing import Any, Dict

from modules.eda import compute_business_stats_summary
from modules.ai_assistant import generate_business_insights
from ui.components import (
    render_empty_state,
    render_kpi_card,
    render_page_header,
    render_section_header,
)


def render():
    """Render the Business Insights page."""
    render_page_header(
        "Business insights",
        "Computed findings are shown separately from AI-generated interpretation.",
    )

    if st.session_state.df is None:
        render_empty_state(
            title="No dataset loaded",
            message="Upload a dataset from Home to calculate business insights.",
        )
        return

    df = st.session_state.df

    if "business_insights" not in st.session_state:
        st.session_state.business_insights = None
    if "business_stats" not in st.session_state:
        st.session_state.business_stats = None

    # Controls row
    col_ctrl1, col_ctrl2 = st.columns([4, 1])
    with col_ctrl1:
        render_section_header("Analysis controls")
    with col_ctrl2:
        regenerate = st.button(
            "Regenerate insights",
            help="Re-compute statistics and re-request AI insights.",
            width="stretch",
        )

    if st.session_state.business_stats is None or regenerate:
        with st.spinner("Computing statistical facts from your data..."):
            stats_summary = compute_business_stats_summary(df)
            st.session_state.business_stats = stats_summary
    else:
        stats_summary = st.session_state.business_stats

    if not stats_summary.get("sufficient_data", False):
        st.error("Insufficient data for business insights.")
        st.info(stats_summary.get("reason", "No reason provided."))
        st.markdown(
            "Please upload a dataset with at least 5 rows and 1 column."
        )
        return

    if st.session_state.business_insights is None or regenerate:
        with st.spinner("Sending statistical facts to OpenRouter AI model..."):
            ai_result = generate_business_insights(stats_summary, regenerate=regenerate)
            st.session_state.business_insights = ai_result
    else:
        ai_result = st.session_state.business_insights

    ai_insights = ai_result.get("ai_insights", "")

    if not ai_result.get("success", False):
        if not ai_result.get("sufficient_data", True):
            st.error(ai_result.get("reason", "Business insights are unavailable."))
            return
        st.warning(
            "AI interpretations are currently unavailable. "
            f"{ai_result.get('reason', 'Check the API configuration and connection.')}"
        )
        _render_stats_only_sections(stats_summary)
        return

    render_section_header("Dataset snapshot")
    _render_kpi_summary(df, stats_summary)

    render_section_header("Findings and interpretation")
    tab_labels = [
        "Data patterns",
        "Trends",
        "Unusual observations",
        "Correlations",
        "Opportunities",
        "Risks",
        "Recommendations",
    ]
    tabs = st.tabs(tab_labels)

    section_map = {
        tab_labels[0]: "Important Data Patterns",
        tab_labels[1]: "Positive and Negative Trends",
        tab_labels[2]: "Unusual Observations",
        tab_labels[3]: "Important Correlations",
        tab_labels[4]: "Business Opportunities",
        tab_labels[5]: "Possible Risks",
        tab_labels[6]: "Actionable Recommendations",
    }

    for tab, title in zip(tabs, section_map.values()):
        with tab:
            _render_single_section(title, ai_insights, stats_summary)

    st.divider()
    st.caption(
        "💡 Click 'Regenerate Insights' to re-compute statistics and request a fresh "
        "AI analysis. Statistical facts are recomputed from the current dataset; "
        "AI interpretations are regenerated from the OpenRouter model."
    )


def _render_stats_only_sections(stats_summary: Dict[str, Any]) -> None:
    """Show computed facts when no AI interpretation is available."""
    render_section_header(
        "Computed findings",
        "Statistical facts are available even when AI interpretation is offline.",
    )
    section_titles = [
        "Important Data Patterns",
        "Positive and Negative Trends",
        "Unusual Observations",
        "Important Correlations",
        "Business Opportunities",
        "Possible Risks",
        "Actionable Recommendations",
    ]
    tabs = st.tabs(
        [
            "Data patterns",
            "Trends",
            "Unusual",
            "Correlations",
            "Opportunities",
            "Risks",
            "Recommendations",
        ]
    )
    for tab, title in zip(tabs, section_titles):
        with tab:
            _render_single_section(title, "", stats_summary)


def _render_kpi_summary(df: pd.DataFrame, stats_summary: Dict[str, Any]) -> None:
    """Render top-line KPI cards summarizing the dataset."""
    info = stats_summary.get("dataset_info", {})
    patterns = stats_summary.get("patterns", {})
    unusual = stats_summary.get("unusual", {})
    correlations = stats_summary.get("correlations", {})

    n_rows = info.get("rows", df.shape[0])
    n_cols = info.get("columns", df.shape[1])
    n_numeric = info.get("column_type_summary", {}).get("numeric", 0)
    n_categorical = info.get("column_type_summary", {}).get("categorical", 0)
    n_missing = sum(p["missing_count"] for p in patterns.get("missing_patterns", []))
    n_outliers = unusual.get("total_outliers", 0)
    n_strong_corr = len(correlations.get("strong_positive", [])) + len(
        correlations.get("strong_negative", [])
    )

    metrics = [
        ("Total rows", n_rows, "", "blue"),
        ("Total columns", n_cols, "", "blue"),
        ("Numeric columns", n_numeric, "", "green"),
        ("Categorical columns", n_categorical, "", "green"),
        ("Missing values", n_missing, "", "orange" if n_missing > 0 else "green"),
        ("Outliers detected", n_outliers, "", "orange" if n_outliers > 0 else "green"),
        ("Strong correlations", n_strong_corr, "", "blue"),
    ]

    cols = st.columns(4)
    for i, (label, value, icon, variant) in enumerate(metrics):
        with cols[i % 4]:
            render_kpi_card(label, value, icon=icon, variant=variant)




def _render_single_section(title: str, ai_insights: str, stats_summary: Dict[str, Any]) -> None:
    """Render a single insight section with facts and AI interpretation side by side."""
    import re

    st.markdown(f"#### {title}")
    facts = _extract_facts_for_section(stats_summary, title)
    section_titles = [
        "Important Data Patterns",
        "Positive and Negative Trends",
        "Unusual Observations",
        "Important Correlations",
        "Business Opportunities",
        "Possible Risks",
        "Actionable Recommendations",
    ]
    sections = {}
    current_title = None
    current_lines = []
    for line in ai_insights.split("\n"):
        stripped = line.strip()
        matched_title = next(
            (
                section
                for section in section_titles
                if re.match(rf"^\d+\.\s*{re.escape(section)}", stripped, re.IGNORECASE)
            ),
            None,
        )
        if matched_title:
            if current_title is not None:
                sections[current_title] = "\n".join(current_lines).strip()
            current_title = matched_title
            current_lines = [stripped]
        elif current_title is not None:
            current_lines.append(line)
    if current_title is not None:
        sections[current_title] = "\n".join(current_lines).strip()

    ai_content = sections.get(title, "")
    clean_content = re.sub(
        rf"^\d+\.\s*{re.escape(title)}\s*", "", ai_content, flags=re.IGNORECASE
    ).strip()
    col_fact, col_ai = st.columns(2)

    with col_fact:
        with st.container(border=True):
            st.markdown("**Computed from data**")
            if facts:
                st.markdown("\n".join(f"- {fact}" for fact in facts))
            else:
                st.caption("No specific statistical facts for this section.")

    with col_ai:
        with st.container(border=True):
            st.markdown("**AI interpretation**")
            if clean_content:
                st.markdown(clean_content)
            else:
                st.caption("No AI interpretation was provided for this section.")


def _extract_facts_for_section(
    stats_summary: Dict[str, Any], section_title: str
) -> list:
    """Extract relevant computed statistical facts for a given insight section."""
    facts = []
    patterns = stats_summary.get("patterns", {})
    trends = stats_summary.get("trends", {})
    unusual = stats_summary.get("unusual", {})
    correlations = stats_summary.get("correlations", {})

    title_lower = section_title.lower()

    if "pattern" in title_lower:
        for d in patterns.get("numeric_distributions", [])[:5]:
            facts.append(
                f"{d['column']}: mean={d['mean']}, median={d['median']}, "
                f"min={d['min']}, max={d['max']}, std={d['std']}"
            )
        for c in patterns.get("categorical_frequencies", [])[:5]:
            facts.append(
                f"{c['column']}: {c['unique_count']} unique values, "
                f"top='{c['top_value']}' ({c['top_percentage']}%)"
            )
        for m in patterns.get("missing_patterns", [])[:5]:
            facts.append(
                f"{m['column']}: {m['missing_count']} missing ({m['missing_percentage']}%)"
            )
        for col in patterns.get("constant_columns", []):
            facts.append(f"{col}: constant (single unique value)")
        for h in patterns.get("high_cardinality_columns", [])[:3]:
            facts.append(
                f"{h['column']}: {h['unique_count']} unique values "
                f"({h['percentage_of_rows']}% of rows)"
            )

    elif "trend" in title_lower:
        for t in trends.get("time_trends", [])[:5]:
            facts.append(
                f"{t['column']}: {t['first_period_mean']} → {t['second_period_mean']} "
                f"({t['change_percentage']}% change, {t['direction']})"
            )
        for t in trends.get("correlation_trends", [])[:5]:
            facts.append(
                f"{t['column_1']} ↔ {t['column_2']}: Spearman r={t['spearman']} "
                f"({t['direction']}, {t['strength']})"
            )
        for m in trends.get("monotonic_columns", [])[:5]:
            facts.append(
                f"{m['column']}: {m['direction']} over row order (r={m['trend_correlation']})"
            )
        if trends.get("has_datetime"):
            facts.append(
                f"Datetime column detected: {trends.get('datetime_column')}"
            )

    elif "unusual" in title_lower:
        facts.append(f"Total outliers: {unusual.get('total_outliers', 0)}")
        for col, result in list(unusual.get("outliers", {}).items())[:5]:
            facts.append(
                f"{col}: {result['count']} outliers "
                f"(bounds: [{result['lower_bound']}, {result['upper_bound']}])"
            )
        for h in unusual.get("high_missing_columns", [])[:5]:
            facts.append(f"{h['column']}: {h['missing_percentage']}% missing (>50%)")
        for l in unusual.get("low_variance_columns", [])[:5]:
            facts.append(
                f"{l['column']}: low variance (CV={l['coefficient_of_variation']})"
            )
        for e in unusual.get("extreme_values", [])[:5]:
            extremes = ", ".join(f"{k}={v}" for k, v in e["extremes"])
            facts.append(f"{e['column']}: extreme values ({extremes})")

    elif "correlation" in title_lower:
        for c in correlations.get("strong_positive", [])[:5]:
            facts.append(
                f"{c['column_1']} ↔ {c['column_2']}: r={c['correlation']} (strong positive)"
            )
        for c in correlations.get("strong_negative", [])[:5]:
            facts.append(
                f"{c['column_1']} ↔ {c['column_2']}: r={c['correlation']} (strong negative)"
            )
        for c in correlations.get("moderate", [])[:5]:
            facts.append(
                f"{c['column_1']} ↔ {c['column_2']}: r={c['correlation']} (moderate)"
            )

    return facts
