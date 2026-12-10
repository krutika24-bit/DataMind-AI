"""
Helper utility functions for DataMind AI.

Provides small, reusable functions used across multiple modules.
All functions are pure (no side effects) where possible.
"""

from typing import Any, Dict, List, Optional, Union
import pandas as pd
import numpy as np


def format_bytes(num_bytes: Union[int, float]) -> str:
    """
    Convert bytes to a human-readable string (KB, MB, GB).

    Args:
        num_bytes: Size in bytes.

    Returns:
        Human-readable size string, e.g. "12.5 MB".
    """
    for unit in ["B", "KB", "MB", "GB", "TB"]:
        if num_bytes < 1024.0:
            return f"{num_bytes:.2f} {unit}"
        num_bytes /= 1024.0
    return f"{num_bytes:.2f} PB"


def safe_divide(numerator: float, denominator: float, default: float = 0.0) -> float:
    """
    Safely divide two numbers, returning a default if denominator is zero.

    Args:
        numerator: The dividend.
        denominator: The divisor.
        default: Value to return if division by zero would occur.

    Returns:
        The quotient, or `default` if denominator is zero.
    """
    try:
        if denominator == 0 or np.isnan(denominator):
            return default
        return numerator / denominator
    except Exception:
        return default


def get_column_type_summary(df: pd.DataFrame) -> Dict[str, int]:
    """
    Count columns by pandas dtype category.

    Args:
        df: Input DataFrame.

    Returns:
        Dictionary mapping dtype category to count.
    """
    summary: Dict[str, int] = {
        "numeric": 0,
        "categorical": 0,
        "datetime": 0,
        "boolean": 0,
        "other": 0,
    }

    for col in df.columns:
        dtype = df[col].dtype
        if pd.api.types.is_numeric_dtype(dtype):
            summary["numeric"] += 1
        elif pd.api.types.is_bool_dtype(dtype):
            summary["boolean"] += 1
        elif pd.api.types.is_datetime64_any_dtype(dtype):
            summary["datetime"] += 1
        elif pd.api.types.is_categorical_dtype(dtype) or pd.api.types.is_object_dtype(dtype):
            summary["categorical"] += 1
        else:
            summary["other"] += 1

    return summary


def truncate_text(text: str, max_length: int = 100) -> str:
    """
    Truncate a string to max_length, appending ellipsis if needed.

    Args:
        text: Input string.
        max_length: Maximum length before truncation.

    Returns:
        Truncated string.
    """
    if len(text) <= max_length:
        return text
    return text[: max_length - 3] + "..."


def safe_column_name(name: str) -> str:
    """
    Sanitize a column name for use in file names or SQL.

    Args:
        name: Original column name.

    Returns:
        Sanitized name with unsafe characters replaced.
    """
    return "".join(c if c.isalnum() or c in ("_", "-") else "_" for c in name)