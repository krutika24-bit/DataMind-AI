"""
Data Cleaner Module

Provides common data cleaning operations:
- Remove duplicates
- Fill missing values
- Drop columns with excessive missing data
- Convert data types
"""

from typing import Any, Dict, List, Optional, Union

import pandas as pd
import numpy as np


def remove_duplicates(df: pd.DataFrame) -> pd.DataFrame:
    """
    Remove duplicate rows from the DataFrame.

    Args:
        df: Input DataFrame.

    Returns:
        DataFrame with duplicates removed.
    """
    return df.drop_duplicates().reset_index(drop=True)


def fill_missing(
    df: pd.DataFrame,
    strategy: str = "mean",
    columns: Optional[List[str]] = None,
    fill_value: Any = None,
) -> pd.DataFrame:
    """
    Fill missing values in specified columns.

    Args:
        df: Input DataFrame.
        strategy: One of "mean", "median", "mode", "constant", "drop".
        columns: List of columns to process. If None, all columns are processed.
        fill_value: Value to use when strategy="constant".

    Returns:
        DataFrame with missing values filled.
    """
    df_cleaned = df.copy()
    target_cols = columns if columns else df_cleaned.columns

    for col in target_cols:
        if col not in df_cleaned.columns:
            continue

        if strategy == "mean" and pd.api.types.is_numeric_dtype(df_cleaned[col]):
            df_cleaned[col] = df_cleaned[col].fillna(df_cleaned[col].mean())
        elif strategy == "median" and pd.api.types.is_numeric_dtype(df_cleaned[col]):
            df_cleaned[col] = df_cleaned[col].fillna(df_cleaned[col].median())
        elif strategy == "mode":
            mode_val = df_cleaned[col].mode()
            if not mode_val.empty:
                df_cleaned[col] = df_cleaned[col].fillna(mode_val[0])
        elif strategy == "constant":
            df_cleaned[col] = df_cleaned[col].fillna(fill_value)
        elif strategy == "drop":
            df_cleaned = df_cleaned.dropna(subset=[col])

    return df_cleaned


def drop_high_missing_columns(
    df: pd.DataFrame,
    threshold: float = 0.5,
) -> pd.DataFrame:
    """
    Drop columns where the fraction of missing values exceeds threshold.

    Args:
        df: Input DataFrame.
        threshold: Missing fraction threshold (0.0 to 1.0).

    Returns:
        DataFrame with high-missing columns removed.
    """
    missing_fraction = df.isnull().mean()
    cols_to_drop = missing_fraction[missing_fraction > threshold].index.tolist()
    return df.drop(columns=cols_to_drop)


def convert_column_types(
    df: pd.DataFrame,
    type_mapping: Dict[str, str],
) -> pd.DataFrame:
    """
    Convert specified columns to given dtypes.

    Args:
        df: Input DataFrame.
        type_mapping: Dictionary of {column_name: target_dtype_string}.
                      Supported dtypes: "numeric", "datetime", "category", "string".

    Returns:
        DataFrame with converted columns.

    Raises:
        ValueError: If conversion fails for any column.
    """
    df_converted = df.copy()

    for col, target_type in type_mapping.items():
        if col not in df_converted.columns:
            continue

        try:
            if target_type == "numeric":
                df_converted[col] = pd.to_numeric(df_converted[col], errors="coerce")
            elif target_type == "datetime":
                df_converted[col] = pd.to_datetime(df_converted[col], errors="coerce")
            elif target_type == "category":
                df_converted[col] = df_converted[col].astype("category")
            elif target_type == "string":
                df_converted[col] = df_converted[col].astype("string")
        except Exception as exc:
            raise ValueError(
                f"Failed to convert column '{col}' to '{target_type}': {exc}"
            ) from exc

    return df_converted


def detect_outliers_iqr(
    df: pd.DataFrame,
    column: str,
    multiplier: float = 1.5,
) -> Dict[str, Any]:
    """Detect outliers in a numeric column using the IQR method."""
    if column not in df.columns or not pd.api.types.is_numeric_dtype(df[column]):
        return {
            "count": 0,
            "indices": [],
            "lower_bound": None,
            "upper_bound": None,
            "values": [],
        }

    q1 = df[column].quantile(0.25)
    q3 = df[column].quantile(0.75)
    iqr = q3 - q1
    lower_bound = q1 - multiplier * iqr
    upper_bound = q3 + multiplier * iqr

    outlier_mask = (df[column] < lower_bound) | (df[column] > upper_bound)
    outlier_indices = df.index[outlier_mask].tolist()

    return {
        "count": len(outlier_indices),
        "indices": outlier_indices,
        "lower_bound": round(lower_bound, 4),
        "upper_bound": round(upper_bound, 4),
        "values": df.loc[outlier_indices, column].tolist(),
    }


def remove_outliers_iqr(
    df: pd.DataFrame,
    column: str,
    multiplier: float = 1.5,
) -> Tuple[pd.DataFrame, int]:
    """Remove outlier rows from a numeric column using the IQR method."""
    if column not in df.columns or not pd.api.types.is_numeric_dtype(df[column]):
        return df.copy(), 0

    outlier_info = detect_outliers_iqr(df, column, multiplier)
    if outlier_info["count"] == 0:
        return df.copy(), 0

    df_cleaned = df.drop(index=outlier_info["indices"]).reset_index(drop=True)
    return df_cleaned, outlier_info["count"]


def remove_outliers_all_numeric(
    df: pd.DataFrame,
    multiplier: float = 1.5,
    columns: Optional[List[str]] = None,
) -> Tuple[pd.DataFrame, Dict[str, int]]:
    """Remove outlier rows from all (or specified) numeric columns using IQR."""
    df_cleaned = df.copy()
    outlier_counts: Dict[str, int] = {}

    numeric_cols = (
        columns
        if columns
        else df_cleaned.select_dtypes(include=[np.number]).columns.tolist()
    )

    for col in numeric_cols:
        if col not in df_cleaned.columns:
            continue
        df_cleaned, count = remove_outliers_iqr(df_cleaned, col, multiplier)
        outlier_counts[col] = count

    return df_cleaned, outlier_counts


def fill_missing_column_wise(
    df: pd.DataFrame,
    numeric_strategy: str = "mean",
    categorical_strategy: str = "mode",
    categorical_fill_value: Any = None,
    columns: Optional[List[str]] = None,
) -> pd.DataFrame:
    """Fill missing values with different strategies for numeric vs categorical columns."""
    df_cleaned = df.copy()
    target_cols = columns if columns else df_cleaned.columns

    if categorical_strategy == "constant" and categorical_fill_value is None:
        raise ValueError(
            "categorical_fill_value must be provided when categorical_strategy is 'constant'."
        )

    for col in target_cols:
        if col not in df_cleaned.columns:
            continue

        if not df_cleaned[col].isna().any():
            continue

        if pd.api.types.is_numeric_dtype(df_cleaned[col]):
            if numeric_strategy == "mean":
                df_cleaned[col] = df_cleaned[col].fillna(df_cleaned[col].mean())
            elif numeric_strategy == "median":
                df_cleaned[col] = df_cleaned[col].fillna(df_cleaned[col].median())
            elif numeric_strategy == "drop_rows":
                df_cleaned = df_cleaned.dropna(subset=[col])
        else:
            if categorical_strategy == "mode":
                mode_val = df_cleaned[col].mode()
                if not mode_val.empty:
                    df_cleaned[col] = df_cleaned[col].fillna(mode_val[0])
            elif categorical_strategy == "constant":
                df_cleaned[col] = df_cleaned[col].fillna(categorical_fill_value)

    return df_cleaned


def get_cleaning_summary(
    df_original: pd.DataFrame,
    df_cleaned: pd.DataFrame,
) -> Dict[str, Any]:
    """Compute before-and-after cleaning summary statistics."""
    return {
        "rows": {
            "before": int(df_original.shape[0]),
            "after": int(df_cleaned.shape[0]),
            "removed": int(df_original.shape[0] - df_cleaned.shape[0]),
        },
        "columns": {
            "before": int(df_original.shape[1]),
            "after": int(df_cleaned.shape[1]),
            "removed": int(df_original.shape[1] - df_cleaned.shape[1]),
        },
        "missing_values": {
            "before": int(df_original.isnull().sum().sum()),
            "after": int(df_cleaned.isnull().sum().sum()),
            "removed": int(
                df_original.isnull().sum().sum()
                - df_cleaned.isnull().sum().sum()
            ),
        },
        "duplicate_rows": {
            "before": int(df_original.duplicated().sum()),
            "after": int(df_cleaned.duplicated().sum()),
            "removed": int(
                df_original.duplicated().sum() - df_cleaned.duplicated().sum()
            ),
        },
        "memory_usage": {
            "before": int(df_original.memory_usage(deep=True).sum()),
            "after": int(df_cleaned.memory_usage(deep=True).sum()),
        },
    }