"""
Data Profiler Module

Computes descriptive statistics and metadata about a dataset:
- Shape, dtypes, memory usage
- Missing value analysis
- Duplicate detection
- Per-column profiles
"""

from typing import Any, Dict, List

import pandas as pd

from utils.helpers import get_column_type_summary, format_bytes


def get_basic_info(df: pd.DataFrame) -> Dict[str, Any]:
    """
    Get high-level information about the dataset.

    Args:
        df: Input DataFrame.

    Returns:
        Dictionary with shape, columns, dtypes, memory usage, etc.
    """
    return {
        "rows": df.shape[0],
        "columns": df.shape[1],
        "column_names": list(df.columns),
        "dtypes": df.dtypes.astype(str).to_dict(),
        "memory_usage_bytes": int(df.memory_usage(deep=True).sum()),
        "memory_usage": format_bytes(df.memory_usage(deep=True).sum()),
        "column_type_summary": get_column_type_summary(df),
    }


def get_missing_values(df: pd.DataFrame) -> pd.DataFrame:
    """
    Compute missing value statistics per column.

    Args:
        df: Input DataFrame.

    Returns:
        DataFrame with columns: Column, Missing Count, Missing %.
    """
    missing = df.isnull().sum()
    missing_pct = (missing / len(df)) * 100

    missing_df = pd.DataFrame({
        "Column": missing.index,
        "Missing Count": missing.values,
        "Missing %": missing_pct.values.round(2),
    }).sort_values("Missing Count", ascending=False)

    return missing_df[missing_df["Missing Count"] > 0]


def get_duplicates(df: pd.DataFrame) -> Dict[str, Any]:
    """
    Detect duplicate rows in the dataset.

    Args:
        df: Input DataFrame.

    Returns:
        Dictionary with duplicate count, percentage, and example rows.
    """
    duplicate_count = int(df.duplicated().sum())
    duplicate_pct = (duplicate_count / len(df)) * 100 if len(df) > 0 else 0.0

    return {
        "count": duplicate_count,
        "percentage": round(duplicate_pct, 2),
        "examples": df[df.duplicated(keep=False)].head(5).to_dict("records")
        if duplicate_count > 0
        else [],
    }


def get_column_profiles(df: pd.DataFrame) -> List[Dict[str, Any]]:
    """
    Generate a per-column profile summary.

    Args:
        df: Input DataFrame.

    Returns:
        List of dictionaries, one per column, with stats.
    """
    profiles = []
    for col in df.columns:
        col_data = df[col]
        profile = {
            "column": col,
            "dtype": str(col_data.dtype),
            "non_null": int(col_data.notna().sum()),
            "null_count": int(col_data.isna().sum()),
            "null_percentage": round((col_data.isna().sum() / len(df)) * 100, 2)
            if len(df) > 0 else 0.0,
            "unique_count": int(col_data.nunique()),
        }

        if pd.api.types.is_numeric_dtype(col_data):
            profile.update({
                "mean": round(col_data.mean(), 2),
                "std": round(col_data.std(), 2),
                "min": col_data.min(),
                "max": col_data.max(),
                "median": round(col_data.median(), 2),
            })

        profiles.append(profile)

    return profiles