"""
Page 2: Data Cleaning

Provides interactive tools to clean and preprocess the uploaded dataset:
- Display missing values column-wise
- Remove missing records (drop rows)
- Fill missing numerical values (mean/median)
- Fill missing categorical values (mode/custom)
- Remove duplicate rows
- Detect and remove outliers using IQR method
- Before-and-after dataset statistics
- Download cleaned dataset as CSV
"""

import streamlit as st
import pandas as pd
import io

from modules.data_cleaner import (
    remove_duplicates,
    fill_missing_column_wise,
    drop_high_missing_columns,
    remove_outliers_all_numeric,
    get_cleaning_summary,
    convert_column_types,
    detect_outliers_iqr,
)
from modules.data_profiler import get_missing_values, get_duplicates
from modules.data_quality import analyze_data_quality, preview_quality_actions
from ui.components import render_kpi_row, render_page_header, render_section_header


_UNDO_MEMORY_LIMIT_BYTES = 128 * 1024 * 1024


def _commit_cleaned_dataframe(dataframe: pd.DataFrame) -> bool:
    """Save a cleaning change and retain a bounded undo snapshot."""
    current = st.session_state.df_cleaned
    if current.equals(dataframe):
        return False

    snapshot_bytes = int(current.memory_usage(deep=True).sum())
    if snapshot_bytes <= _UNDO_MEMORY_LIMIT_BYTES:
        st.session_state.cleaning_undo_stack = [current.copy()]
        st.session_state.cleaning_undo_unavailable = False
    else:
        st.session_state.cleaning_undo_stack = []
        st.session_state.cleaning_undo_unavailable = True
    st.session_state.df_cleaned = dataframe
    st.session_state.pop("quality_preview", None)
    st.session_state.pop("quality_preview_base", None)
    st.session_state.pop("quality_report_cache", None)
    st.session_state.pop("quality_report_source", None)
    return True


def _clear_quality_preview() -> None:
    st.session_state.pop("quality_preview", None)
    st.session_state.pop("quality_preview_base", None)


def _quality_report(dataframe: pd.DataFrame):
    """Reuse the profile while the working DataFrame object is unchanged."""
    if st.session_state.get("quality_report_source") is not dataframe:
        st.session_state.quality_report_cache = analyze_data_quality(dataframe)
        st.session_state.quality_report_source = dataframe
    return st.session_state.quality_report_cache


def _render_quality_analyzer(dataframe: pd.DataFrame) -> None:
    report = _quality_report(dataframe)
    with st.container(border=True):
        render_section_header(
            "Data quality analyzer",
            "A local, explainable profile of the current working copy. No data is sent to an AI service.",
        )
        score_column, details_column = st.columns([1, 2])
        with score_column:
            st.metric(
                "Quality score",
                f"{report['score']:.0f} / 100",
                report["grade"],
            )
            st.progress(report["score"] / 100)
        with details_column:
            component_labels = {
                "completeness": "Completeness",
                "uniqueness": "Uniqueness",
                "outlier_resilience": "Outlier check",
                "type_consistency": "Type consistency",
            }
            component_columns = st.columns(4)
            for column, (key, label) in zip(
                component_columns, component_labels.items()
            ):
                with column:
                    st.metric(label, f"{report['components'][key]:.0f}%")

        with st.expander("How this score is calculated"):
            st.caption(
                "A heuristic weighted score: completeness 40%, duplicate-free "
                "rows 25%, IQR outlier resilience 20%, and type consistency 15%. "
                "It is a triage aid, not a measure of business value or data truth."
            )

        if report["issues"]:
            st.markdown("**Detected issues**")
            st.dataframe(
                pd.DataFrame(report["issues"]),
                width="stretch",
                hide_index=True,
            )
        else:
            st.success(
                "No missing values, duplicate rows, outliers, or likely type "
                "mismatches detected."
            )

        if report["outlier_details"]:
            st.markdown("**Potential outliers by column**")
            outlier_rows = [
                {
                    "Column": column,
                    "Outlier values": details["count"],
                    "Lower bound": details["lower_bound"],
                    "Upper bound": details["upper_bound"],
                }
                for column, details in report["outlier_details"].items()
            ]
            st.dataframe(
                pd.DataFrame(outlier_rows),
                width="stretch",
                hide_index=True,
            )

        suggestions = report["type_suggestions"]
        if suggestions:
            st.markdown("**Possible type mismatches**")
            st.dataframe(
                pd.DataFrame(suggestions).rename(
                    columns={
                        "column": "Column",
                        "suggested_type": "Suggested type",
                        "parse_percentage": "Values parsed (%)",
                    }
                ),
                width="stretch",
                hide_index=True,
            )

        st.markdown("**Suggested cleaning actions**")
        action_columns = st.columns(2)
        with action_columns[0]:
            fill_missing = st.checkbox(
                "Fill missing values (median / mode)",
                value=report["missing_count"] > 0,
                key="quality_fill_missing",
                disabled=report["missing_count"] == 0,
            )
            remove_duplicates_flag = st.checkbox(
                "Remove exact duplicate rows",
                value=report["duplicate_count"] > 0,
                key="quality_remove_duplicates",
                disabled=report["duplicate_count"] == 0,
            )
        with action_columns[1]:
            convert_types = st.checkbox(
                "Convert high-confidence type suggestions",
                value=bool(suggestions),
                key="quality_convert_types",
                disabled=not suggestions,
            )
            remove_outliers = st.checkbox(
                "Remove rows containing IQR outliers",
                value=False,
                key="quality_remove_outliers",
                disabled=report["outlier_count"] == 0,
                help="Outlier values may be valid observations. This action is opt-in and removes entire rows.",
            )

        if report["outlier_count"]:
            st.caption(
                "Outlier removal is off by default because unusually large or small values may be valid."
            )

        if st.button(
            "Preview selected changes",
            key="preview_quality_actions",
            type="primary",
        ):
            convert_columns = (
                {
                    item["column"]: item["suggested_type"]
                    for item in suggestions
                }
                if convert_types
                else {}
            )
            if not any(
                (
                    fill_missing,
                    remove_duplicates_flag,
                    convert_columns,
                    remove_outliers,
                )
            ):
                st.warning("Select at least one suggested action to preview.")
            else:
                try:
                    preview = preview_quality_actions(
                        dataframe,
                        fill_missing=fill_missing,
                        remove_duplicates_flag=remove_duplicates_flag,
                        convert_columns=convert_columns,
                        remove_outliers=remove_outliers,
                    )
                    if preview.equals(dataframe):
                        st.info("The selected actions would not change this dataset.")
                        _clear_quality_preview()
                    else:
                        st.session_state.quality_preview = preview
                        st.session_state.quality_preview_base = dataframe.copy()
                except (KeyError, TypeError, ValueError) as exc:
                    st.error(f"Could not preview the selected changes: {exc}")

        preview = st.session_state.get("quality_preview")
        preview_base = st.session_state.get("quality_preview_base")
        if preview is None or preview_base is None:
            return
        if not dataframe.equals(preview_base):
            _clear_quality_preview()
            st.warning("The working copy changed. Create a fresh preview before applying it.")
            return

        st.markdown("**Preview before applying**")
        before_missing = int(dataframe.isna().sum().sum())
        after_missing = int(preview.isna().sum().sum())
        before_duplicates = int(dataframe.duplicated().sum())
        after_duplicates = int(preview.duplicated().sum())
        before_rows, after_rows = st.columns(2)
        with before_rows:
            st.metric("Rows", f"{len(dataframe):,} → {len(preview):,}")
        with after_rows:
            st.metric("Missing cells", f"{before_missing:,} → {after_missing:,}")
        if after_missing > before_missing:
            st.warning(
                f"The type conversion preview creates {after_missing - before_missing:,} "
                "missing value(s). Review the affected columns before applying."
            )
        st.caption(
            f"Duplicate rows: {before_duplicates:,} → {after_duplicates:,}. "
            "Preview of the first 10 resulting rows:"
        )
        st.dataframe(preview.head(10), width="stretch", hide_index=True)
        apply_column, discard_column = st.columns(2)
        with apply_column:
            if st.button("Apply preview", key="apply_quality_preview"):
                if not dataframe.equals(st.session_state.quality_preview_base):
                    _clear_quality_preview()
                    st.error("The working copy changed; preview the actions again.")
                    return
                _commit_cleaned_dataframe(st.session_state.quality_preview)
                _clear_quality_preview()
                st.success("Previewed changes applied. You can undo this step.")
                st.rerun()
        with discard_column:
            if st.button("Discard preview", key="discard_quality_preview"):
                _clear_quality_preview()
                st.rerun()


def render():
    """Render the Data Cleaning page."""
    render_page_header(
        "Data cleaning",
        "Apply reversible cleaning steps to a working copy. The original upload remains unchanged.",
    )

    if st.session_state.df is None:
        st.warning("No dataset loaded. Upload a CSV or Excel file from Home.")
        return

    if st.session_state.df_cleaned is None:
        st.session_state.df_cleaned = st.session_state.df.copy()
    if "cleaning_undo_stack" not in st.session_state:
        st.session_state.cleaning_undo_stack = []
    if "cleaning_undo_unavailable" not in st.session_state:
        st.session_state.cleaning_undo_unavailable = False

    df_original = st.session_state.df
    df_cleaned = st.session_state.df_cleaned

    _render_quality_analyzer(df_cleaned)

    render_section_header("Cleaning summary", "Original data compared with the current working copy")
    summary = get_cleaning_summary(df_original, df_cleaned)

    render_kpi_row(
        [
            (
                "Rows · before → after",
                f"{summary['rows']['before']:,} → {summary['rows']['after']:,}",
                "",
                f"{summary['rows']['removed']:,} removed",
                "blue",
            ),
            (
                "Columns · before → after",
                f"{summary['columns']['before']:,} → {summary['columns']['after']:,}",
                "",
                f"{summary['columns']['removed']:,} removed",
                "blue",
            ),
            (
                "Missing · before → after",
                f"{summary['missing_values']['before']:,} → {summary['missing_values']['after']:,}",
                "",
                f"{summary['missing_values']['removed']:,} resolved",
                "orange",
            ),
            (
                "Duplicates · before → after",
                f"{summary['duplicate_rows']['before']:,} → {summary['duplicate_rows']['after']:,}",
                "",
                f"{summary['duplicate_rows']['removed']:,} removed",
                "red",
            ),
        ]
    )

    # ------------------------------------------------------------------
    # Section 1: Missing Values Overview
    # ------------------------------------------------------------------
    render_section_header("Missing values overview")
    missing_df = get_missing_values(df_cleaned)

    if missing_df.empty:
        st.info("✅ No missing values found in the dataset.")
    else:
        st.dataframe(missing_df, width="stretch")

        numeric_missing = []
        categorical_missing = []
        for col in missing_df["Column"].tolist():
            if pd.api.types.is_numeric_dtype(df_cleaned[col]):
                numeric_missing.append(col)
            else:
                categorical_missing.append(col)

        col_m1, col_m2 = st.columns(2)
        with col_m1:
            if numeric_missing:
                st.markdown("**Numeric columns with missing values:**")
                for col in numeric_missing:
                    st.caption(f"• {col}")
        with col_m2:
            if categorical_missing:
                st.markdown("**Categorical columns with missing values:**")
                for col in categorical_missing:
                    st.caption(f"• {col}")

    st.divider()

    # ------------------------------------------------------------------
    # Section 2: Fill Missing Values
    # ------------------------------------------------------------------
    render_section_header("Fill missing values")

    if missing_df.empty:
        st.info("No missing values to fill.")
    else:
        if numeric_missing:
            st.markdown("**Numeric columns** — choose fill strategy:")
            num_strategy = st.selectbox(
                "Strategy for numeric columns:",
                options=["mean", "median", "drop_rows"],
                index=0,
                key="num_fill_strategy",
                help="mean: fill with column mean; median: fill with column median; drop_rows: remove rows with missing values",
            )

        if categorical_missing:
            st.markdown("**Categorical columns** — choose fill strategy:")
            cat_strategy = st.selectbox(
                "Strategy for categorical columns:",
                options=["mode", "constant"],
                index=0,
                key="cat_fill_strategy",
                help="mode: fill with most frequent value; constant: fill with a custom value",
            )
            cat_fill_value = None
            if categorical_missing and cat_strategy == "constant":
                cat_fill_value = st.text_input(
                    "Custom fill value:",
                    value="",
                    key="cat_fill_value",
                    help="Value to fill missing categorical entries with",
                )

        cols_to_fill = st.multiselect(
            "Select columns to clean:",
            options=missing_df["Column"].tolist(),
            default=missing_df["Column"].tolist(),
            key="fill_cols",
        )

        if st.button("✅ Apply Missing Value Fill", key="apply_fill_missing"):
            if not cols_to_fill:
                st.warning("Please select at least one column.")
            else:
                try:
                    kwargs = {
                        "df": df_cleaned,
                        "numeric_strategy": num_strategy if numeric_missing else "mean",
                        "categorical_strategy": cat_strategy if categorical_missing else "mode",
                        "columns": cols_to_fill,
                    }
                    if cat_strategy == "constant":
                        kwargs["categorical_fill_value"] = (
                            cat_fill_value if cat_fill_value else "MISSING"
                        )

                    _commit_cleaned_dataframe(fill_missing_column_wise(**kwargs))
                    st.success("✅ Missing values filled successfully!")
                    st.rerun()
                except Exception as exc:
                    st.error(f"❌ Error filling missing values: {exc}")

    st.divider()

    # ------------------------------------------------------------------
    # Section 3: Remove Duplicate Rows
    # ------------------------------------------------------------------
    render_section_header("Duplicate rows")
    dup_info = get_duplicates(df_cleaned)
    if dup_info["count"] > 0:
        st.warning(
            f"Found {dup_info['count']} duplicate rows ({dup_info['percentage']}%)"
        )
        if st.button("🗑️ Remove Duplicates", key="apply_remove_dups"):
            try:
                _commit_cleaned_dataframe(remove_duplicates(df_cleaned))
                st.success(f"✅ Removed {dup_info['count']} duplicate rows!")
                st.rerun()
            except Exception as exc:
                st.error(f"❌ Error removing duplicates: {exc}")
    else:
        st.info("✅ No duplicate rows found.")

    st.divider()

    # ------------------------------------------------------------------
    # Section 4: Outlier Detection (IQR Method)
    # ------------------------------------------------------------------
    render_section_header("Outlier detection", "IQR method")
    numeric_cols = df_cleaned.select_dtypes(include=["number"]).columns.tolist()

    if not numeric_cols:
        st.info("No numeric columns available for outlier detection.")
    else:
        st.markdown(
            "Outliers are detected using the Interquartile Range (IQR) method: "
            "values below Q1 − 1.5×IQR or above Q3 + 1.5×IQR are flagged."
        )

        iqr_multiplier = st.slider(
            "IQR multiplier:",
            min_value=1.0,
            max_value=3.0,
            value=1.5,
            step=0.1,
            key="iqr_multiplier",
            help="Higher values flag fewer outliers. Default is 1.5.",
        )

        outlier_cols = st.multiselect(
            "Select columns to check for outliers:",
            options=numeric_cols,
            default=[],
            key="outlier_cols",
            help="Leave empty to check all numeric columns",
        )

        cols_to_check = outlier_cols if outlier_cols else numeric_cols

        if st.button("🔍 Detect Outliers", key="detect_outliers"):
            outlier_results = {}
            total_outliers = 0
            for col in cols_to_check:
                result = detect_outliers_iqr(df_cleaned, col, iqr_multiplier)
                outlier_results[col] = result
                total_outliers += result["count"]

            if total_outliers == 0:
                st.info("✅ No outliers detected in selected columns.")
            else:
                st.warning(
                    f"⚠️ Found {total_outliers} outlier values across {len(cols_to_check)} column(s)."
                )
                for col, res in outlier_results.items():
                    if res["count"] > 0:
                        with st.expander(f"📊 {col} — {res['count']} outliers"):
                            st.write(f"Lower bound: {res['lower_bound']}")
                            st.write(f"Upper bound: {res['upper_bound']}")
                            st.write(f"Outlier values: {res['values'][:10]}")

        if st.button("🗑️ Remove Detected Outliers", key="remove_outliers"):
            try:
                cols_to_remove = outlier_cols if outlier_cols else numeric_cols
                cleaned_dataframe, outlier_counts = remove_outliers_all_numeric(
                    df_cleaned,
                    multiplier=iqr_multiplier,
                    columns=cols_to_remove,
                )
                _commit_cleaned_dataframe(cleaned_dataframe)
                total_removed = sum(outlier_counts.values())
                st.success(f"✅ Removed {total_removed} outlier rows!")
                st.rerun()
            except Exception as exc:
                st.error(f"❌ Error removing outliers: {exc}")

    st.divider()

    # ------------------------------------------------------------------
    # Section 5: Drop High-Missing Columns
    # ------------------------------------------------------------------
    render_section_header("High-missing columns")
    threshold = st.slider(
        "Missing value threshold:",
        min_value=0.0,
        max_value=1.0,
        value=0.5,
        step=0.1,
        key="drop_threshold",
        help="Drop columns where more than this fraction of values are missing",
    )
    if st.button("🗑️ Drop High-Missing Columns", key="apply_drop_high_missing"):
        try:
            _commit_cleaned_dataframe(
                drop_high_missing_columns(df_cleaned, threshold=threshold)
            )
            st.success("✅ High-missing columns dropped!")
            st.rerun()
        except Exception as exc:
            st.error(f"❌ Error dropping columns: {exc}")

    st.divider()

    # ------------------------------------------------------------------
    # Section 6: Convert Column Data Types
    # ------------------------------------------------------------------
    render_section_header("Convert column types")
    st.info("Select a column and its target data type.")

    col_type1, col_type2 = st.columns(2)
    with col_type1:
        col_to_convert = st.selectbox(
            "Select column:",
            options=df_cleaned.columns.tolist(),
            key="convert_col_clean",
        )
    with col_type2:
        target_type = st.selectbox(
            "Target type:",
            options=["numeric", "datetime", "category", "string"],
            key="convert_type_clean",
        )

    if st.button("🔄 Convert Column Type", key="apply_convert_type"):
        try:
            _commit_cleaned_dataframe(
                convert_column_types(df_cleaned, {col_to_convert: target_type})
            )
            st.success(f"✅ Converted '{col_to_convert}' to {target_type}!")
            st.rerun()
        except Exception as exc:
            st.error(f"❌ Error converting column: {exc}")

    st.divider()

    # ------------------------------------------------------------------
    # Section 7: Reset & Download
    # ------------------------------------------------------------------
    render_section_header("Reset and download")

    col_undo, col_reset, col_download = st.columns(3)

    with col_undo:
        undo_available = bool(st.session_state.cleaning_undo_stack)
        if st.button(
            "Undo last change",
            key="undo_cleaning",
            disabled=not undo_available,
            width="stretch",
        ):
            st.session_state.df_cleaned = st.session_state.cleaning_undo_stack.pop()
            _clear_quality_preview()
            st.session_state.pop("quality_report_cache", None)
            st.session_state.pop("quality_report_source", None)
            st.success("Undid the last cleaning step.")
            st.rerun()
        elif st.session_state.cleaning_undo_unavailable:
            st.caption(
                "Undo is unavailable because the last snapshot exceeded the "
                "128 MiB memory limit."
            )

    with col_reset:
        if st.button("🔄 Reset to Original Dataset", key="reset_to_original"):
            _commit_cleaned_dataframe(st.session_state.df.copy())
            st.info("Reset cleaned dataset to original.")
            st.rerun()

    with col_download:
        if st.session_state.df_cleaned is not None:
            csv_buffer = io.StringIO()
            st.session_state.df_cleaned.to_csv(csv_buffer, index=False)
            csv_data = csv_buffer.getvalue()

            st.download_button(
                label="📥 Download Cleaned Dataset (CSV)",
                data=csv_data,
                file_name="cleaned_dataset.csv",
                mime="text/csv",
                key="download_cleaned",
                help="Download the cleaned dataset as a CSV file",
            )

    st.divider()

    # ------------------------------------------------------------------
    # Section 8: Cleaned Data Preview
    # ------------------------------------------------------------------
    render_section_header("Cleaned data preview")
    st.dataframe(st.session_state.df_cleaned.head(10), width="stretch")

    st.caption(
        f"Original rows: {df_original.shape[0]} | "
        f"Cleaned rows: {st.session_state.df_cleaned.shape[0]} | "
        f"Original columns: {df_original.shape[1]} | "
        f"Cleaned columns: {st.session_state.df_cleaned.shape[1]}"
    )