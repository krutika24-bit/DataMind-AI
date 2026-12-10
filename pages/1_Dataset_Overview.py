"""Dataset quality summary, column profile, and preview."""

import pandas as pd
import streamlit as st

from modules.data_loader import load_dataset, validate_file
from modules.data_profiler import (
    get_basic_info,
    get_column_profiles,
    get_duplicates,
    get_missing_values,
)
from ui.components import (
    render_empty_state,
    render_kpi_row,
    render_page_header,
    render_section_header,
)


def _load_uploaded_dataset(uploaded_file) -> None:
    is_valid, error_message = validate_file(uploaded_file)
    if not is_valid:
        st.error(error_message)
        return

    if (
        st.session_state.uploaded_file_name == uploaded_file.name
        and st.session_state.df is not None
    ):
        return

    with st.spinner("Loading and profiling dataset..."):
        try:
            dataframe, _ = load_dataset(uploaded_file)
        except Exception as exc:
            st.error(f"Could not load the dataset: {exc}")
            return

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


def render() -> None:
    """Render the Dataset Overview page."""
    render_page_header(
        "Dataset overview",
        "Review the structure and quality of your uploaded data.",
    )

    uploaded_file = st.file_uploader(
        "Upload or replace a dataset",
        type=["csv", "xlsx", "xls"],
        help="CSV and Excel files are supported. Maximum size: 200 MB.",
        key="overview_file_uploader",
    )
    if uploaded_file is not None:
        _load_uploaded_dataset(uploaded_file)

    dataframe = st.session_state.df
    if dataframe is None:
        render_empty_state(
            title="No dataset loaded",
            message="Upload a CSV or Excel file above, or start from the Home page.",
        )
        return

    info = get_basic_info(dataframe)
    missing = get_missing_values(dataframe)
    duplicates = get_duplicates(dataframe)
    missing_total = int(dataframe.isna().sum().sum())

    st.caption(f"Current dataset · {st.session_state.uploaded_file_name}")
    render_kpi_row(
        [
            ("Rows", f"{info['rows']:,}", "", None, "blue"),
            ("Columns", f"{info['columns']:,}", "", None, "blue"),
            ("Memory", info["memory_usage"], "", None, "blue"),
            ("Missing values", f"{missing_total:,}", "", None, "orange"),
        ]
    )

    render_section_header("Column profile")
    profiles = get_column_profiles(dataframe)
    column_summary = pd.DataFrame(
        [
            {
                "Column": profile["column"],
                "Type": profile["dtype"],
                "Non-null": profile["non_null"],
                "Missing": profile["null_count"],
                "Missing %": profile["null_percentage"],
                "Unique": profile["unique_count"],
            }
            for profile in profiles
        ]
    )
    st.dataframe(column_summary, width="stretch", hide_index=True)

    render_section_header("Data quality", "Missing values and duplicate rows")
    quality_left, quality_right = st.columns(2)
    with quality_left:
        st.markdown("**Missing values by column**")
        if missing.empty:
            st.success("No missing values detected.")
        else:
            st.bar_chart(
                missing.set_index("Column")["Missing %"],
                width="stretch",
                y_label="Missing values (%)",
            )
            st.dataframe(missing, width="stretch", hide_index=True)
    with quality_right:
        st.markdown("**Duplicate rows**")
        if duplicates["count"]:
            st.warning(
                f"{duplicates['count']:,} duplicate rows "
                f"({duplicates['percentage']}% of records)"
            )
            with st.expander("View duplicate examples"):
                st.dataframe(
                    pd.DataFrame(duplicates["examples"]),
                    width="stretch",
                    hide_index=True,
                )
        else:
            st.success("No duplicate rows detected.")

    render_section_header("Data preview", "First 10 rows")
    st.dataframe(dataframe.head(10), width="stretch", hide_index=True)
