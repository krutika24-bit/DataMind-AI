"""
Visualizations Module

Generates Plotly charts for exploratory data analysis.
All functions return plotly.graph_objects.Figure objects ready for
st.plotly_chart().
"""

from typing import Any, Dict, List, Optional

import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from utils.config import CHART_TEMPLATE, CHART_HEIGHT, CHART_COLOR_PALETTE


def _base_layout(title: str) -> Dict[str, Any]:
    """Return a base layout dict with consistent styling."""
    light_mode = st.session_state.get("light_mode", False)
    background = "#FFFFFF" if light_mode else "#111C2E"
    return {
        "title": title,
        "template": "plotly_white" if light_mode else CHART_TEMPLATE,
        "height": CHART_HEIGHT,
        "margin": dict(l=40, r=24, t=56, b=40),
        "paper_bgcolor": background,
        "plot_bgcolor": background,
        "font": dict(
            color="#142033" if light_mode else "#F1F5F9",
            family="Inter, sans-serif",
        ),
    }


def plot_missing_values_heatmap(df: pd.DataFrame) -> go.Figure:
    """
    Create a heatmap showing missing value patterns.

    Args:
        df: Input DataFrame.

    Returns:
        Plotly Figure.
    """
    missing = df.isnull()
    if not missing.any().any():
        # No missing values - return empty message figure
        fig = go.Figure()
        fig.add_annotation(
            text="No missing values found!",
            xref="paper", yref="paper",
            x=0.5, y=0.5, showarrow=False,
            font=dict(size=16, color="#2DD4BF"),
        )
        fig.update_layout(**_base_layout("Missing Values Heatmap"))
        return fig

    fig = px.imshow(
        missing.T,
        color_continuous_scale=["#2DD4BF", "#4F7CFF"],
        labels=dict(x="Row Index", y="Column", color="Missing"),
        title="Missing Values Heatmap",
    )
    fig.update_layout(**_base_layout("Missing Values Heatmap"))
    return fig


def plot_correlation_heatmap(corr_matrix: pd.DataFrame) -> go.Figure:
    """
    Create a heatmap of the correlation matrix.

    Args:
        corr_matrix: Correlation matrix DataFrame.

    Returns:
        Plotly Figure.
    """
    if corr_matrix.empty:
        fig = go.Figure()
        fig.add_annotation(
            text="Not enough numeric columns for correlation analysis.",
            xref="paper", yref="paper",
            x=0.5, y=0.5, showarrow=False,
            font=dict(size=16),
        )
        fig.update_layout(**_base_layout("Correlation Heatmap"))
        return fig

    fig = px.imshow(
        corr_matrix,
        color_continuous_scale="RdBu_r",
        zmin=-1, zmax=1,
        labels=dict(color="Correlation"),
        title="Correlation Matrix Heatmap",
    )
    fig.update_layout(**_base_layout("Correlation Matrix Heatmap"))
    return fig


def plot_histogram(df: pd.DataFrame, column: str) -> go.Figure:
    """
    Create a histogram for a numeric column.

    Args:
        df: Input DataFrame.
        column: Column name to plot.

    Returns:
        Plotly Figure.
    """
    fig = px.histogram(
        df,
        x=column,
        title=f"Distribution of {column}",
        color_discrete_sequence=[CHART_COLOR_PALETTE[0]],
        nbins=30,
    )
    fig.update_layout(**_base_layout(f"Distribution of {column}"))
    fig.update_xaxes(title_text=column)
    fig.update_yaxes(title_text="Count")
    return fig


def plot_boxplot(df: pd.DataFrame, column: str) -> go.Figure:
    """
    Create a box plot for a numeric column.

    Args:
        df: Input DataFrame.
        column: Column name to plot.

    Returns:
        Plotly Figure.
    """
    fig = px.box(
        df,
        y=column,
        title=f"Box Plot of {column}",
        color_discrete_sequence=[CHART_COLOR_PALETTE[1]],
        points="outliers",
    )
    fig.update_layout(**_base_layout(f"Box Plot of {column}"))
    fig.update_yaxes(title_text=column)
    return fig


def plot_scatter(
    df: pd.DataFrame,
    x_col: str,
    y_col: str,
    color_col: Optional[str] = None,
) -> go.Figure:
    """
    Create a scatter plot between two numeric columns.

    Args:
        df: Input DataFrame.
        x_col: X-axis column name.
        y_col: Y-axis column name.
        color_col: Optional column for point coloring.

    Returns:
        Plotly Figure.
    """
    fig = px.scatter(
        df,
        x=x_col,
        y=y_col,
        color=color_col if color_col else None,
        title=f"{y_col} vs {x_col}",
        color_discrete_sequence=CHART_COLOR_PALETTE,
    )
    fig.update_layout(**_base_layout(f"{y_col} vs {x_col}"))
    fig.update_xaxes(title_text=x_col)
    fig.update_yaxes(title_text=y_col)
    return fig


def plot_bar(
    df: pd.DataFrame,
    column: str,
    top_n: int = 10,
) -> go.Figure:
    """
    Create a bar chart of value counts for a categorical column.

    Args:
        df: Input DataFrame.
        column: Categorical column name.
        top_n: Number of top categories to show.

    Returns:
        Plotly Figure.
    """
    value_counts = df[column].value_counts().head(top_n)
    fig = px.bar(
        x=value_counts.index.astype(str),
        y=value_counts.values,
        title=f"Top {top_n} Values in {column}",
        labels={"x": column, "y": "Count"},
        color_discrete_sequence=[CHART_COLOR_PALETTE[2]],
    )
    fig.update_layout(**_base_layout(f"Top {top_n} Values in {column}"))
    fig.update_xaxes(tickangle=45)
    return fig


def plot_pie(
    df: pd.DataFrame,
    column: str,
    top_n: int = 10,
) -> go.Figure:
    """
    Create a pie chart of value proportions for a categorical column.

    Args:
        df: Input DataFrame.
        column: Categorical column name.
        top_n: Number of top categories to show (remaining grouped as 'Other').

    Returns:
        Plotly Figure.
    """
    value_counts = df[column].value_counts()
    if len(value_counts) > top_n:
        top_values = value_counts.head(top_n)
        other_count = value_counts.iloc[top_n:].sum()
        values = list(top_values.values) + [other_count]
        labels = [str(v) for v in top_values.index] + ["Other"]
    else:
        values = list(value_counts.values)
        labels = [str(v) for v in value_counts.index]

    fig = px.pie(
        names=labels,
        values=values,
        title=f"Distribution of {column}",
        color_discrete_sequence=CHART_COLOR_PALETTE,
        hole=0.3,
    )
    fig.update_layout(**_base_layout(f"Distribution of {column}"))
    fig.update_traces(textposition="inside", textinfo="percent+label")
    return fig