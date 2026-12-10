"""Reusable Streamlit components for the DataMind AI interface."""

from typing import Any, List, Optional, Tuple

import streamlit as st

from ui.styles import inject_custom_css


def init_ui(theme: str = "dark") -> None:
    """Apply the shared application stylesheet."""
    inject_custom_css(theme)


def render_page_header(
    title: str,
    subtitle: Optional[str] = None,
    eyebrow: Optional[str] = None,
) -> None:
    """Render a compact, consistent heading for an application page."""
    if eyebrow:
        st.caption(eyebrow)
    st.title(title)
    if subtitle:
        st.caption(subtitle)


def render_section_header(title: str, subtitle: Optional[str] = None) -> None:
    """Render a section heading and optional supporting text."""
    st.subheader(title)
    if subtitle:
        st.caption(subtitle)


def render_kpi_card(
    label: str,
    value: Any,
    icon: str = "",
    subtext: Optional[str] = None,
    variant: str = "blue",
    key: Optional[str] = None,
) -> None:
    """Render a native Streamlit metric in the shared card style."""
    del variant, key
    metric_label = f"{icon} {label}".strip()
    st.metric(label=metric_label, value=value)
    if subtext:
        st.caption(subtext)


def render_kpi_row(
    metrics: List[Tuple[str, Any, str, Optional[str], str]],
    cols_per_row: int = 4,
) -> None:
    """Render KPI metrics in responsive rows."""
    for start in range(0, len(metrics), cols_per_row):
        batch = metrics[start : start + cols_per_row]
        columns = st.columns(len(batch))
        for column, (label, value, icon, subtext, variant) in zip(columns, batch):
            with column:
                render_kpi_card(label, value, icon, subtext, variant)


def render_empty_state(
    title: str = "No dataset loaded",
    message: str = "Upload a CSV or Excel file to get started.",
    icon: str = "",
) -> None:
    """Render a calm empty state without fabricating dataset information."""
    with st.container(border=True):
        heading = f"{icon} {title}".strip()
        st.markdown(f"**{heading}**")
        st.caption(message)


def render_file_upload_help() -> None:
    """Explain supported files and what happens after an upload."""
    with st.expander("Supported formats and what you can do"):
        st.markdown(
            """
            - Upload CSV or Excel files, up to 200 MB.
            - Review data quality, missing values, and duplicates.
            - Clean data, explore visualizations, and generate reports.
            - AI features require a configured OpenRouter API key.
            """
        )
