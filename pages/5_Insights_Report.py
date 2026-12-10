"""
Page 5: Insights Report

Generates a comprehensive analysis report and provides a download button.
Users can select which sections to include in the report.
"""

import streamlit as st
import pandas as pd

from modules.data_profiler import get_basic_info, get_missing_values, get_duplicates
from modules.eda import descriptive_statistics, correlation_matrix, get_correlation_insights
from modules.report_generator import (
    generate_excel_report,
    generate_pdf_report,
    generate_report_markdown,
    get_download_link,
)
from ui.components import render_empty_state, render_page_header, render_section_header


def render():
    """Render the Insights Report page."""
    render_page_header(
        "Insights report",
        "Choose the sections to include, preview the report, and download it as Markdown.",
    )

    if st.session_state.df is None:
        render_empty_state(
            title="No dataset loaded",
            message="Upload a dataset from Home before generating a report.",
        )
        return

    df = st.session_state.df

    # ------------------------------------------------------------------
    # Report options
    # ------------------------------------------------------------------
    render_section_header("Report sections")
    with st.container(border=True):
        option_columns = st.columns(3)
        with option_columns[0]:
            include_overview = st.checkbox("Dataset overview", value=True)
            include_missing = st.checkbox("Missing values", value=True)
            include_duplicates = st.checkbox("Duplicates", value=True)
        with option_columns[1]:
            include_statistics = st.checkbox("Descriptive statistics", value=True)
            include_correlations = st.checkbox("Correlations", value=True)
            include_charts = st.checkbox("Visualization descriptions", value=False)
        with option_columns[2]:
            include_ai_insights = st.checkbox("AI insights", value=True)
            st.caption("AI insights require an available OpenRouter connection.")

    # ------------------------------------------------------------------
    # Compute analysis data
    # ------------------------------------------------------------------
    dataset_info = get_basic_info(df)
    missing_df = get_missing_values(df)
    duplicate_info = get_duplicates(df)
    desc_stats = descriptive_statistics(df)
    corr_matrix = correlation_matrix(df)
    corr_insights = get_correlation_insights(corr_matrix) if not corr_matrix.empty else []

    # AI insights (if configured)
    ai_insights_text = ""
    if include_ai_insights:
        try:
            from modules.ai_assistant import (
                OpenRouterClient,
                build_insights_prompt,
            )
            client = OpenRouterClient()
            if client.is_configured():
                missing_summary = (
                    f"{len(missing_df)} columns with missing values"
                    if not missing_df.empty
                    else "No missing values"
                )
                messages = build_insights_prompt(
                    dataset_info=dataset_info if include_overview else {},
                    correlation_insights=corr_insights,
                    missing_info=missing_summary,
                )
                ai_insights_text = client.chat(messages)
            else:
                ai_insights_text = (
                    "AI insights not available. OpenRouter API key not configured."
                )
        except Exception as exc:
            ai_insights_text = f"AI insights unavailable: {exc}"

    chart_descriptions = []
    if include_charts:
        numeric_cols = df.select_dtypes(include=["number"]).columns.tolist()
        for col in numeric_cols[:5]:  # Limit to first 5 numeric columns
            chart_descriptions.append(f"Histogram of {col}")
        for col in numeric_cols[:3]:
            chart_descriptions.append(f"Box plot of {col}")

    # ------------------------------------------------------------------
    # Generate report
    # ------------------------------------------------------------------
    if st.button("Generate report", type="primary", width="stretch"):
        with st.spinner("Generating report..."):
            report_md = generate_report_markdown(
                dataset_info=dataset_info,
                missing_df=missing_df if include_missing else None,
                duplicate_info=duplicate_info if include_duplicates else None,
                descriptive_stats=desc_stats if include_statistics else None,
                correlation_insights=corr_insights if include_correlations else None,
                ai_insights=ai_insights_text if include_ai_insights else None,
                chart_descriptions=chart_descriptions if include_charts else None,
            )

            # Store in session state for download
            st.session_state.generated_report = report_md
            st.success("Report generated successfully!")

    # ------------------------------------------------------------------
    # Download button
    # ------------------------------------------------------------------
    if "generated_report" in st.session_state:
        st.divider()
        render_section_header("Report preview and download")

        download_columns = st.columns(3)
        with download_columns[0]:
            content_bytes, filename, mime = get_download_link(
                st.session_state.generated_report,
                filename="datamind_analysis_report.md",
            )
            st.download_button(
                label="Download Markdown",
                data=content_bytes,
                file_name=filename,
                mime=mime,
                width="stretch",
            )
        with download_columns[1]:
            try:
                content_bytes, filename, mime = generate_excel_report(
                    df=df,
                    dataset_info=dataset_info,
                    missing_df=missing_df if include_missing else None,
                    duplicate_info=duplicate_info if include_duplicates else None,
                    descriptive_stats=desc_stats if include_statistics else None,
                    correlation_insights=corr_insights if include_correlations else None,
                    ai_insights=ai_insights_text if include_ai_insights else None,
                )
                st.download_button(
                    label="Download Excel",
                    data=content_bytes,
                    file_name=filename,
                    mime=mime,
                    width="stretch",
                )
            except Exception as exc:
                st.error(f"Excel export unavailable: {exc}")
        with download_columns[2]:
            try:
                content_bytes, filename, mime = generate_pdf_report(
                    st.session_state.generated_report
                )
                st.download_button(
                    label="Download PDF",
                    data=content_bytes,
                    file_name=filename,
                    mime=mime,
                    width="stretch",
                )
            except Exception as exc:
                st.error(f"PDF export unavailable: {exc}")

        # Preview
        with st.container(border=True):
            preview = st.session_state.generated_report[:4000]
            st.markdown(preview)
            if len(st.session_state.generated_report) > len(preview):
                st.caption("Preview shortened. Download the report to view all content.")