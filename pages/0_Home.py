"""Home dashboard and dataset upload."""

import streamlit as st

from modules.data_loader import load_dataset, validate_file
from modules.data_profiler import get_basic_info, get_duplicates, get_missing_values
from ui.components import (
    render_empty_state,
    render_file_upload_help,
    render_kpi_row,
    render_page_header,
    render_section_header,
)


def _load_uploaded_dataset(uploaded_file) -> bool:
    is_valid, error_message = validate_file(uploaded_file)
    if not is_valid:
        st.error(error_message)
        return False

    if (
        st.session_state.uploaded_file_name == uploaded_file.name
        and st.session_state.df is not None
    ):
        return True

    with st.spinner("Loading and profiling dataset..."):
        try:
            dataframe, _ = load_dataset(uploaded_file)
        except Exception as exc:
            st.error(f"Could not load the dataset: {exc}")
            return False

    st.session_state.df = dataframe
    st.session_state.df_cleaned = dataframe.copy()
    st.session_state.cleaning_undo_stack = []
    st.session_state.cleaning_undo_unavailable = False
    for key in (
        "quality_preview",
        "quality_preview_base",
        "quality_report_cache",
        "quality_report_source",
    ):
        st.session_state.pop(key, None)
    st.session_state.uploaded_file_name = uploaded_file.name
    st.session_state.dataset_info = get_basic_info(dataframe)
    st.session_state.chat_history = []
    st.session_state.ai_chat_history = []
    for key in ("generated_report", "business_insights", "business_stats"):
        st.session_state.pop(key, None)

    st.success(f"Loaded {uploaded_file.name}")
    return True


def _render_module_overview() -> None:
    render_section_header(
        "Analysis workspace",
        "Choose a tool from the sidebar when you are ready to continue.",
    )
    modules = [
        ("Dataset overview", "Inspect column types, data quality, and sample rows."),
        ("Data cleaning", "Handle missing values, duplicates, and outliers."),
        ("Exploratory analysis", "Explore distributions, relationships, and summary statistics."),
        ("AI data assistant", "Ask natural-language questions about dataset summaries."),
        ("Insights report", "Build and download a report with selected sections."),
        ("Business insights", "Review measured patterns, risks, and recommendations."),
    ]
    for start in range(0, len(modules), 3):
        columns = st.columns(3)
        for column, (title, description) in zip(columns, modules[start : start + 3]):
            with column:
                with st.container(border=True):
                    st.markdown(f"**{title}**")
                    st.caption(description)


def render() -> None:
    """Render the DataMind AI home dashboard."""
    render_page_header(
        "DataMind AI",
        "Turn Data into Intelligence.",
        eyebrow="AI DATA ANALYTICS WORKSPACE",
    )

    with st.container(border=True):
        st.markdown("### Start with your data")
        st.caption(
            "Bring in a CSV or Excel file to profile quality, explore patterns, and unlock your analysis workspace."
        )
        uploaded_file = st.file_uploader(
            "Upload a dataset",
            type=["csv", "xlsx", "xls"],
            help="CSV and Excel files are supported. Maximum size: 200 MB.",
            key="home_file_uploader",
        )

    if uploaded_file is not None:
        _load_uploaded_dataset(uploaded_file)

    dataframe = st.session_state.df
    st.caption(
        "●  Dataset ready"
        if dataframe is not None
        else "○  Waiting for a dataset"
    )
    if dataframe is None:
        render_kpi_row(
            [
                ("Total rows", "—", "", None, "blue"),
                ("Total columns", "—", "", None, "blue"),
                ("Missing values", "—", "", None, "blue"),
                ("Duplicate rows", "—", "", None, "blue"),
            ]
        )
        render_empty_state(
            title="Your dashboard is ready",
            message="Upload a dataset above to see real metrics, a data preview, and quality checks.",
        )
        render_file_upload_help()
        _render_module_overview()
    else:
        info = get_basic_info(dataframe)
        duplicates = get_duplicates(dataframe)
        missing_total = int(dataframe.isna().sum().sum())
        render_kpi_row(
            [
                ("Total rows", f"{info['rows']:,}", "", None, "blue"),
                ("Total columns", f"{info['columns']:,}", "", None, "blue"),
                ("Missing values", f"{missing_total:,}", "", None, "orange"),
                ("Duplicate rows", f"{duplicates['count']:,}", "", None, "red"),
            ]
        )

        st.caption(f"Dataset loaded: {st.session_state.uploaded_file_name}")
        render_section_header("Data preview", "First 10 rows")
        st.dataframe(dataframe.head(10), width="stretch", hide_index=True)

        missing = get_missing_values(dataframe)
        if missing.empty:
            st.success("No missing values detected.")
        else:
            render_section_header("Missing values", "Columns with incomplete data")
            left, right = st.columns([1, 1.4])
            with left:
                st.dataframe(missing, width="stretch", hide_index=True)
            with right:
                st.bar_chart(
                    missing.set_index("Column")["Missing %"],
                    width="stretch",
                    y_label="Missing values (%)",
                )

        _render_module_overview()

    st.divider()
    st.caption("DataMind AI · Turn Data into Intelligence.")
