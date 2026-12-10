"""
Page 3: Exploratory Analysis

Provides comprehensive exploratory data analysis (EDA) with:
- Descriptive statistics (mean, median, mode, std, variance, etc.)
- Numerical and categorical column analysis
- Interactive visualizations: histogram, box plot, scatter plot, bar chart, pie chart
- Correlation heatmap and highly correlated feature identification
- Plain-language statistical observations
"""

import streamlit as st
import pandas as pd
import numpy as np

from modules.eda import (
    descriptive_statistics,
    get_detailed_stats,
    analyze_categorical_column,
    correlation_matrix,
    detect_all_outliers,
    get_correlation_insights,
    get_statistical_observations,
)
from modules.visualizations import (
    plot_missing_values_heatmap,
    plot_correlation_heatmap,
    plot_histogram,
    plot_boxplot,
    plot_scatter,
    plot_bar,
    plot_pie,
)
from ui.components import render_page_header, render_section_header


def render():
    """Render the Exploratory Analysis page."""
    render_page_header(
        "Exploratory analysis",
        "Explore distributions, relationships, and quality patterns in your dataset.",
    )

    if st.session_state.df is None:
        st.warning("No dataset loaded. Upload a CSV or Excel file from Home.")
        return

    df = st.session_state.df

    numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
    categorical_cols = df.select_dtypes(exclude=[np.number]).columns.tolist()

    # ------------------------------------------------------------------
    # Dataset Overview
    # ------------------------------------------------------------------
    render_section_header("Dataset snapshot")
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Total Rows", df.shape[0])
    with col2:
        st.metric("Total Columns", df.shape[1])
    with col3:
        st.metric("Numeric Columns", len(numeric_cols))
    with col4:
        st.metric("Categorical Columns", len(categorical_cols))

    # ------------------------------------------------------------------
    # 1. Descriptive Statistics
    # ------------------------------------------------------------------
    render_section_header("Descriptive statistics", "Numeric columns")

    if numeric_cols:
        desc_stats = descriptive_statistics(df)
        if not desc_stats.empty:
            st.dataframe(desc_stats.round(2), width="stretch")

            st.markdown("**Detailed Column Breakdown**")
            selected_stat_col = st.selectbox(
                "Select a column for detailed stats:",
                options=numeric_cols,
                key="detailed_stat_col",
            )

            if selected_stat_col:
                from modules.eda import get_detailed_stats
                stats = get_detailed_stats(df, selected_stat_col)
                if stats:
                    stat_col1, stat_col2, stat_col3, stat_col4 = st.columns(4)
                    with stat_col1:
                        st.metric("Mean", stats["mean"])
                        st.metric("Median", stats["median"])
                    with stat_col2:
                        mode_val = stats["mode"] if stats["mode"] is not None else "N/A"
                        st.metric("Mode", mode_val)
                        st.metric("Std Dev", stats["std"])
                    with stat_col3:
                        st.metric("Variance", stats["variance"])
                        st.metric("Min", stats["min"])
                    with stat_col4:
                        st.metric("Max", stats["max"])
                        st.metric("Range", stats["range"])

                    st.caption(
                        "Count: " + str(stats["count"]) + " | Missing: " +
                        str(stats["missing"]) + " | Q1: " + str(stats["q1"]) +
                        " | Q3: " + str(stats["q3"]) + " | Skewness: " +
                        str(stats["skewness"]) + " | Kurtosis: " + str(stats["kurtosis"])
                    )
        else:
            st.info("No numeric columns available for descriptive statistics.")
    else:
        st.info("No numeric columns found in the dataset.")

    # ------------------------------------------------------------------
    # 2. Categorical Column Analysis
    # ------------------------------------------------------------------
    render_section_header("Categorical analysis")

    if categorical_cols:
        selected_cat_col = st.selectbox(
            "Select a categorical column to analyze:",
            options=categorical_cols,
            key="categorical_analysis_col",
        )

        if selected_cat_col:
            cat_info = analyze_categorical_column(df, selected_cat_col)

            cat_col1, cat_col2, cat_col3 = st.columns(3)
            with cat_col1:
                st.metric("Unique Values", cat_info["unique_count"])
                st.metric("Most Frequent", str(cat_info["most_frequent"]))
            with cat_col2:
                st.metric("Most Frequent Count", cat_info["most_frequent_count"])
                st.metric("Missing Values", cat_info["missing"])
            with cat_col3:
                st.metric("Least Frequent", str(cat_info["least_frequent"]))
                st.metric("Least Freq Count", cat_info["least_frequent_count"])

            st.markdown("**Top 5 Most Common Values:**")
            top_5_df = pd.DataFrame(
                list(cat_info["top_5"].items()),
                columns=["Value", "Count"],
            )
            st.dataframe(top_5_df, width="stretch", hide_index=True)
    else:
        st.info("No categorical columns found in the dataset.")

    # ------------------------------------------------------------------
    # 3. Correlation Analysis
    # ------------------------------------------------------------------
    render_section_header("Correlation analysis")

    if len(numeric_cols) >= 2:
        corr_matrix = correlation_matrix(df)
        if not corr_matrix.empty:
            col_corr1, col_corr2 = st.columns(2)
            with col_corr1:
                st.plotly_chart(
                    plot_correlation_heatmap(corr_matrix),
                    width="stretch",
                )
            with col_corr2:
                st.markdown("**Highly Correlated Features** (|r| >= 0.7)")
                insights = get_correlation_insights(corr_matrix)
                if insights:
                    st.markdown(
                        "The following pairs are strongly correlated. "
                        "This may indicate redundancy:"
                    )
                    for ins in insights[:10]:
                        strength_label = (
                            "Strong" if ins["strength"] == "strong" else "Moderate"
                        )
                        st.write(
                            f"• **{ins['column_1']}** ↔ **{ins['column_2']}**: "
                            f"{ins['correlation']} ({ins['direction']}, {strength_label})"
                        )
                else:
                    st.info("No strong correlations (|r| >= 0.7) found.")
        else:
            st.info("Unable to compute correlation matrix.")
    else:
        st.info("Need at least 2 numeric columns for correlation analysis.")

    # ------------------------------------------------------------------
    # 4. Missing Values Heatmap
    # ------------------------------------------------------------------
    render_section_header("Missing values")
    st.plotly_chart(
        plot_missing_values_heatmap(df),
        width="stretch",
    )

    # ------------------------------------------------------------------
    # 5. Interactive Visualizations
    # ------------------------------------------------------------------
    render_section_header("Interactive visualizations")

    chart_type = st.selectbox(
        "Select chart type:",
        options=[
            "Histogram",
            "Box Plot",
            "Scatter Plot",
            "Bar Chart",
            "Pie Chart",
        ],
        index=0,
        key="eda_chart_type",
    )

    if chart_type == "Histogram" and numeric_cols:
        col = st.selectbox(
            "Select numeric column:",
            options=numeric_cols,
            key="eda_hist_col",
        )
        st.plotly_chart(
            plot_histogram(df, col),
            width="stretch",
        )
        st.caption(
            "💡 A histogram shows the frequency distribution of a numeric variable. "
            "Look for the shape (symmetric, skewed), peaks (modes), and spread."
        )

    elif chart_type == "Box Plot" and numeric_cols:
        col = st.selectbox(
            "Select numeric column:",
            options=numeric_cols,
            key="eda_box_col",
        )
        st.plotly_chart(
            plot_boxplot(df, col),
            width="stretch",
        )
        st.caption(
            "💡 A box plot shows the median (line inside box), quartiles (box edges), "
            "whiskers (range), and outliers (dots beyond whiskers)."
        )

    elif chart_type == "Scatter Plot" and len(numeric_cols) >= 2:
        col_x = st.selectbox(
            "X-axis column:",
            options=numeric_cols,
            key="eda_scatter_x",
        )
        col_y = st.selectbox(
            "Y-axis column:",
            options=[c for c in numeric_cols if c != col_x],
            key="eda_scatter_y",
        )
        color_col = st.selectbox(
            "Color by (optional):",
            options=["None"] + categorical_cols,
            key="eda_scatter_color",
        )
        color = None if color_col == "None" else color_col
        st.plotly_chart(
            plot_scatter(df, col_x, col_y, color_col=color),
            width="stretch",
        )
        st.caption(
            "💡 A scatter plot shows the relationship between two numeric variables. "
            "Look for patterns: positive correlation (upward trend), "
            "negative correlation (downward trend), or no correlation (scattered)."
        )

    elif chart_type == "Bar Chart" and categorical_cols:
        col = st.selectbox(
            "Select categorical column:",
            options=categorical_cols,
            key="eda_bar_col",
        )
        top_n = st.slider("Top N categories:", 5, 50, 10, key="eda_bar_top_n")
        st.plotly_chart(
            plot_bar(df, col, top_n=top_n),
            width="stretch",
        )
        st.caption(
            "💡 A bar chart shows the count of each category in a categorical variable. "
            "Useful for comparing frequencies across groups."
        )

    elif chart_type == "Pie Chart" and categorical_cols:
        col = st.selectbox(
            "Select categorical column:",
            options=categorical_cols,
            key="eda_pie_col",
        )
        top_n = st.slider("Top N categories:", 3, 20, 8, key="eda_pie_top_n")
        st.plotly_chart(
            plot_pie(df, col, top_n=top_n),
            width="stretch",
        )
        st.caption(
            "💡 A pie chart shows the proportion of each category as a slice of the whole. "
            "Best for categorical variables with few distinct values."
        )

    else:
        st.info(
            f"No suitable columns for {chart_type}. "
            f"Numeric columns: {len(numeric_cols)}, Categorical columns: {len(categorical_cols)}"
        )

    # ------------------------------------------------------------------
    # 6. Outlier Detection
    # ------------------------------------------------------------------
    render_section_header("Outlier detection", "IQR method")
    st.markdown(
        "Outliers are values that fall outside Q1 − 1.5×IQR or Q3 + 1.5×IQR. "
        "They may be data errors or genuinely extreme observations."
    )
    outliers = detect_all_outliers(df)
    has_outliers = any(v["count"] > 0 for v in outliers.values())

    if has_outliers:
        for col, result in outliers.items():
            if result["count"] > 0:
                st.write(
                    f"• **{col}**: {result['count']} outlier(s) "
                    f"(bounds: [{result['lower_bound']}, {result['upper_bound']}])"
                )
    else:
        st.info("✅ No outliers detected in numeric columns.")

    # ------------------------------------------------------------------
    # 7. Statistical Observations
    # ------------------------------------------------------------------
    render_section_header("Key statistical observations")
    st.markdown(
        "Plain-language insights automatically extracted from your data:"
    )

    corr_matrix_for_obs = correlation_matrix(df) if len(numeric_cols) >= 2 else pd.DataFrame()
    observations = get_statistical_observations(df, corr_matrix_for_obs, outliers)

    for obs in observations:
        st.markdown(obs)