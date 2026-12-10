"""
Exploratory Data Analysis (EDA) Module

Computes statistical summaries, correlations, outlier detection,
and trend analysis for numeric and categorical data.
"""

from typing import Any, Dict, List, Optional, Tuple

import pandas as pd
import numpy as np


def descriptive_statistics(df: pd.DataFrame) -> pd.DataFrame:
    """
    Compute descriptive statistics for numeric columns.

    Args:
        df: Input DataFrame.

    Returns:
        DataFrame with count, mean, std, min, quartiles, max for each numeric column.
    """
    numeric_df = df.select_dtypes(include=[np.number])
    if numeric_df.empty:
        return pd.DataFrame()
    return numeric_df.describe().T


def get_detailed_stats(df: pd.DataFrame, column: str) -> Dict[str, Any]:
    """
    Compute detailed statistics for a single numeric column.

    Args:
        df: Input DataFrame.
        column: Column name to analyze.

    Returns:
        Dictionary with mean, median, mode, std, variance, min, max, etc.
    """
    if column not in df.columns:
        return {}

    col_data = df[column].dropna()

    if col_data.empty or not pd.api.types.is_numeric_dtype(col_data):
        return {}

    mode_vals = col_data.mode()
    mode_val = mode_vals.iloc[0] if not mode_vals.empty else None

    def _to_float(val):
        try:
            return float(round(val, 4))
        except (TypeError, ValueError):
            return val

    return {
        "column": column,
        "count": int(col_data.count()),
        "missing": int(df[column].isna().sum()),
        "mean": _to_float(col_data.mean()),
        "median": _to_float(col_data.median()),
        "mode": _to_float(mode_val) if mode_val is not None else None,
        "std": _to_float(col_data.std()),
        "variance": _to_float(col_data.var()),
        "min": _to_float(col_data.min()),
        "max": _to_float(col_data.max()),
        "q1": _to_float(col_data.quantile(0.25)),
        "q3": _to_float(col_data.quantile(0.75)),
        "skewness": _to_float(col_data.skew()),
        "kurtosis": _to_float(col_data.kurtosis()),
        "range": _to_float(col_data.max() - col_data.min()),
    }


def get_all_detailed_stats(df: pd.DataFrame) -> List[Dict[str, Any]]:
    """
    Compute detailed statistics for all numeric columns.

    Args:
        df: Input DataFrame.

    Returns:
        List of dictionaries, one per numeric column.
    """
    numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
    return [get_detailed_stats(df, col) for col in numeric_cols]


def analyze_categorical_column(df: pd.DataFrame, column: str) -> Dict[str, Any]:
    """
    Analyze a categorical column and return summary statistics.

    Args:
        df: Input DataFrame.
        column: Column name to analyze.

    Returns:
        Dictionary with unique count, most frequent, least frequent, etc.
    """
    if column not in df.columns:
        return {}

    col_data = df[column].dropna()
    if col_data.empty:
        return {}

    value_counts = col_data.value_counts()
    most_frequent = value_counts.index[0] if len(value_counts) > 0 else None
    least_frequent = value_counts.index[-1] if len(value_counts) > 0 else None

    return {
        "column": column,
        "count": int(col_data.count()),
        "missing": int(df[column].isna().sum()),
        "unique_count": int(col_data.nunique()),
        "most_frequent": str(most_frequent) if most_frequent is not None else None,
        "most_frequent_count": int(value_counts.iloc[0]) if len(value_counts) > 0 else 0,
        "least_frequent": str(least_frequent) if least_frequent is not None else None,
        "least_frequent_count": int(value_counts.iloc[-1]) if len(value_counts) > 0 else 0,
        "top_5": value_counts.head(5).to_dict(),
    }


def analyze_all_categorical(df: pd.DataFrame) -> List[Dict[str, Any]]:
    """
    Analyze all categorical columns.

    Args:
        df: Input DataFrame.

    Returns:
        List of dictionaries, one per categorical column.
    """
    categorical_cols = df.select_dtypes(exclude=[np.number]).columns.tolist()
    return [analyze_categorical_column(df, col) for col in categorical_cols]


def correlation_matrix(
    df: pd.DataFrame,
    method: str = "pearson",
) -> pd.DataFrame:
    """
    Compute the correlation matrix for numeric columns.

    Args:
        df: Input DataFrame.
        method: Correlation method ("pearson", "spearman", "kendall").

    Returns:
        Correlation matrix DataFrame.
    """
    numeric_df = df.select_dtypes(include=[np.number])
    if numeric_df.empty or numeric_df.shape[1] < 2:
        return pd.DataFrame()
    return numeric_df.corr(method=method)


def detect_outliers_iqr(
    df: pd.DataFrame,
    column: str,
    multiplier: float = 1.5,
) -> Dict[str, Any]:
    """
    Detect outliers in a numeric column using the IQR method.

    Args:
        df: Input DataFrame.
        column: Column name to analyze.
        multiplier: IQR multiplier for outlier bounds (default 1.5).

    Returns:
        Dictionary with outlier count, indices, and bounds.
    """
    if column not in df.columns or not pd.api.types.is_numeric_dtype(df[column]):
        return {"count": 0, "indices": [], "lower_bound": None, "upper_bound": None}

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


def detect_all_outliers(
    df: pd.DataFrame,
    multiplier: float = 1.5,
) -> Dict[str, Dict[str, Any]]:
    """
    Detect outliers across all numeric columns.

    Args:
        df: Input DataFrame.
        multiplier: IQR multiplier.

    Returns:
        Dictionary mapping column name to outlier detection results.
    """
    numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
    return {
        col: detect_outliers_iqr(df, col, multiplier)
        for col in numeric_cols
    }


def get_correlation_insights(
    corr_matrix: pd.DataFrame,
    threshold: float = 0.7,
) -> List[Dict[str, Any]]:
    """
    Extract strong correlation pairs from a correlation matrix.

    Args:
        corr_matrix: Correlation matrix DataFrame.
        threshold: Absolute correlation threshold to flag.

    Returns:
        List of dictionaries with column pairs and correlation values.
    """
    insights = []
    if corr_matrix.empty:
        return insights

    for i in range(len(corr_matrix.columns)):
        for j in range(i + 1, len(corr_matrix.columns)):
            col1 = corr_matrix.columns[i]
            col2 = corr_matrix.columns[j]
            val = corr_matrix.iloc[i, j]
            if abs(val) >= threshold:
                insights.append({
                    "column_1": col1,
                    "column_2": col2,
                    "correlation": round(val, 4),
                    "strength": "strong" if abs(val) >= 0.8 else "moderate",
                    "direction": "positive" if val > 0 else "negative",
                })

    return sorted(insights, key=lambda x: abs(x["correlation"]), reverse=True)


def get_statistical_observations(
    df: pd.DataFrame,
    corr_matrix: pd.DataFrame,
    outliers: Dict[str, Dict[str, Any]],
) -> List[str]:
    """
    Generate plain-language statistical observations from the data.
    """
    observations: List[str] = []
    numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
    categorical_cols = df.select_dtypes(exclude=[np.number]).columns.tolist()

    if numeric_cols:
        desc = descriptive_statistics(df)
        if not desc.empty:
            means = desc["mean"]
            if not means.empty:
                high_mean_col = means.idxmax()
                low_mean_col = means.idxmin()
                observations.append(
                    "📊 **Averages**: '" + str(high_mean_col) + "' has the highest average "
                    "(" + f"{means[high_mean_col]:.2f}" + "), while '" + str(low_mean_col) +
                    "' has the lowest (" + f"{means[low_mean_col]:.2f}" + ")."
                )

            stds = desc["std"]
            if not stds.empty:
                high_std_col = stds.idxmax()
                low_std_col = stds.idxmin()
                observations.append(
                    "📈 **Variability**: '" + str(high_std_col) + "' shows the most variability "
                    "(std: " + f"{stds[high_std_col]:.2f}" + "), while '" + str(low_std_col) +
                    "' is the most consistent (std: " + f"{stds[low_std_col]:.2f}" + ")."
                )

    for col in numeric_cols:
        skew = df[col].skew()
        if abs(skew) > 1:
            direction = "right" if skew > 0 else "left"
            lower_higher = "lower" if skew > 0 else "higher"
            higher_lower = "higher" if skew > 0 else "lower"
            observations.append(
                "↔️ **Distribution**: '" + str(col) + "' is skewed " + direction +
                " (skewness: " + f"{skew:.2f}" + "), meaning most values are " +
                lower_higher + " with a tail toward " + higher_lower + " values."
            )

    if not corr_matrix.empty:
        insights = get_correlation_insights(corr_matrix, threshold=0.7)
        if insights:
            top_insight = insights[0]
            observations.append(
                "🔗 **Strong correlation**: '" + str(top_insight['column_1']) + "' and '" +
                str(top_insight['column_2']) + "' are " + top_insight['direction'] +
                "ly correlated (r = " + str(top_insight['correlation']) + "). " +
                "As one changes, the other tends to " +
                ('increase' if top_insight['direction'] == 'positive' else 'decrease') + "."
            )
        else:
            observations.append(
                "🔗 **Correlations**: No strong correlations (|r| >= 0.7) " +
                "found between numeric columns."
            )

    outlier_cols = {k: v for k, v in outliers.items() if v["count"] > 0}
    if outlier_cols:
        top_outlier_col = max(outlier_cols.items(), key=lambda x: x[1]["count"])
        observations.append(
            "🎯 **Outliers**: '" + str(top_outlier_col[0]) + "' has the most outliers " +
            "(" + str(top_outlier_col[1]['count']) + " values). These may be errors " +
            "or genuinely extreme observations worth investigating."
        )
    else:
        observations.append("✅ **Outliers**: No outliers detected in numeric columns.")

    if categorical_cols:
        for col in categorical_cols[:3]:
            cat_info = analyze_categorical_column(df, col)
            if cat_info.get("unique_count", 0) == 1:
                observations.append(
                    "🏷️ **Categorical**: '" + str(col) + "' has only one unique value " +
                    "('" + str(cat_info.get('most_frequent', '')) + "'), so it doesn't add " +
                    "variation to the analysis."
                )
            elif cat_info.get("unique_count", 0) > len(df) * 0.8:
                observations.append(
                    "🏷️ **Categorical**: '" + str(col) + "' has many unique values " +
                    "(" + str(cat_info['unique_count']) + "), making it more like an ID " +
                    "column than a grouping variable."
                )

    if not observations:
        observations.append("ℹ️ No significant statistical patterns detected.")

    return observations


# ---------------------------------------------------------------------------
# Business Insights Statistical Functions
# ---------------------------------------------------------------------------
# These functions compute the factual statistical basis used by the AI
# business insights module. All numbers are computed from the data; nothing
# is invented.


def compute_data_patterns(df: pd.DataFrame) -> Dict[str, Any]:
    """
    Compute important data patterns from the dataset.

    Patterns include numeric distributions, categorical frequencies, missing
    value patterns, constant/near-constant columns, and zero/negative value
    flags. All values are computed directly from the data.

    Args:
        df: Input DataFrame.

    Returns:
        Dictionary with keys:
            - numeric_distributions: list of per-column numeric summaries
            - categorical_frequencies: list of per-column categorical summaries
            - missing_patterns: list of columns with missing values
            - constant_columns: columns with a single unique value
            - high_cardinality_columns: categorical columns with many unique values
            - zero_or_negative_columns: numeric columns containing zeros/negatives
    """
    patterns: Dict[str, Any] = {
        "numeric_distributions": [],
        "categorical_frequencies": [],
        "missing_patterns": [],
        "constant_columns": [],
        "high_cardinality_columns": [],
        "zero_or_negative_columns": [],
    }

    if df is None or df.empty:
        return patterns

    numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
    categorical_cols = df.select_dtypes(exclude=[np.number]).columns.tolist()
    n_rows = len(df)

    for col in numeric_cols:
        col_data = df[col].dropna()
        if col_data.empty:
            continue
        distributions = {
            "column": col,
            "count": int(col_data.count()),
            "missing": int(df[col].isna().sum()),
            "mean": round(float(col_data.mean()), 4),
            "median": round(float(col_data.median()), 4),
            "std": round(float(col_data.std()), 4),
            "min": float(col_data.min()),
            "max": float(col_data.max()),
            "q1": round(float(col_data.quantile(0.25)), 4),
            "q3": round(float(col_data.quantile(0.75)), 4),
            "skewness": round(float(col_data.skew()), 4),
        }
        patterns["numeric_distributions"].append(distributions)

        n_zeros = int((col_data == 0).sum())
        n_negatives = int((col_data < 0).sum())
        if n_zeros > 0 or n_negatives > 0:
            patterns["zero_or_negative_columns"].append({
                "column": col,
                "zero_count": n_zeros,
                "negative_count": n_negatives,
            })

    for col in categorical_cols:
        col_data = df[col].dropna()
        if col_data.empty:
            continue
        value_counts = col_data.value_counts()
        n_unique = int(value_counts.shape[0])
        top_value = str(value_counts.index[0]) if n_unique > 0 else None
        top_count = int(value_counts.iloc[0]) if n_unique > 0 else 0
        top_pct = round((top_count / n_rows) * 100, 2) if n_rows > 0 else 0.0

        patterns["categorical_frequencies"].append({
            "column": col,
            "unique_count": n_unique,
            "top_value": top_value,
            "top_count": top_count,
            "top_percentage": top_pct,
        })

        if n_unique == 1:
            patterns["constant_columns"].append(col)
        elif n_rows > 0 and n_unique > n_rows * 0.8:
            patterns["high_cardinality_columns"].append({
                "column": col,
                "unique_count": n_unique,
                "percentage_of_rows": round((n_unique / n_rows) * 100, 2),
            })

    missing = df.isnull().sum()
    missing_pct = (missing / n_rows * 100) if n_rows > 0 else missing * 0
    for col in missing.index:
        if int(missing[col]) > 0:
            patterns["missing_patterns"].append({
                "column": col,
                "missing_count": int(missing[col]),
                "missing_percentage": round(float(missing_pct[col]), 2),
            })

    patterns["missing_patterns"].sort(
        key=lambda x: x["missing_count"], reverse=True
    )

    return patterns


def compute_trends(df: pd.DataFrame) -> Dict[str, Any]:
    """
    Compute positive and negative trends in the dataset.

    Trends are identified in two ways:
    1. Time-based trends: if a datetime column exists, compare the first and
       last periods of each numeric column.
    2. Correlation-based trends: Spearman correlation between numeric column
       pairs indicates the direction and strength of a monotonic relationship.

    All values are computed directly from the data.

    Args:
        df: Input DataFrame.

    Returns:
        Dictionary with keys:
            - has_datetime: whether a datetime column was detected
            - datetime_column: name of the datetime column (if any)
            - time_trends: list of time-based trend dicts
            - correlation_trends: list of numeric pair trend dicts
            - monotonic_columns: numeric columns trending up/down over row order
    """
    trends: Dict[str, Any] = {
        "has_datetime": False,
        "datetime_column": None,
        "time_trends": [],
        "correlation_trends": [],
        "monotonic_columns": [],
    }

    if df is None or df.empty:
        return trends

    numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
    n_rows = len(df)

    datetime_col = None
    for col in df.columns:
        if pd.api.types.is_datetime64_any_dtype(df[col]):
            datetime_col = col
            break
        if df[col].dtype == object:
            try:
                parsed = pd.to_datetime(df[col], errors="coerce")
                if parsed.notna().sum() > n_rows * 0.5:
                    datetime_col = col
                    break
            except Exception:
                continue

    trends["has_datetime"] = datetime_col is not None
    trends["datetime_column"] = datetime_col

    if datetime_col is not None and numeric_cols:
        try:
            df_sorted = df.copy()
            df_sorted[datetime_col] = pd.to_datetime(
                df_sorted[datetime_col], errors="coerce"
            )
            df_sorted = df_sorted.dropna(subset=[datetime_col]).sort_values(
                datetime_col
            )
            if len(df_sorted) >= 2:
                n = len(df_sorted)
                split = max(1, n // 2)
                first_half = df_sorted.iloc[:split]
                second_half = df_sorted.iloc[split:]

                for col in numeric_cols:
                    col_data = df_sorted[col].dropna()
                    if col_data.empty:
                        continue
                    first_mean = float(first_half[col].mean())
                    second_mean = float(second_half[col].mean())
                    if first_mean == 0:
                        change_pct = None
                    else:
                        change_pct = round(
                            ((second_mean - first_mean) / abs(first_mean)) * 100, 2
                        )
                    direction = (
                        "increasing"
                        if second_mean > first_mean
                        else "decreasing"
                        if second_mean < first_mean
                        else "stable"
                    )
                    trends["time_trends"].append({
                        "column": col,
                        "first_period_mean": round(first_mean, 4),
                        "second_period_mean": round(second_mean, 4),
                        "change_percentage": change_pct,
                        "direction": direction,
                    })
        except Exception:
            pass

    if len(numeric_cols) >= 2:
        numeric_df = df[numeric_cols].dropna()
        if not numeric_df.empty and len(numeric_df) >= 2:
            try:
                spearman = numeric_df.corr(method="spearman")
                for i in range(len(spearman.columns)):
                    for j in range(i + 1, len(spearman.columns)):
                        col1 = spearman.columns[i]
                        col2 = spearman.columns[j]
                        val = spearman.iloc[i, j]
                        if pd.isna(val):
                            continue
                        abs_val = abs(val)
                        if abs_val >= 0.5:
                            trends["correlation_trends"].append({
                                "column_1": col1,
                                "column_2": col2,
                                "spearman": round(float(val), 4),
                                "direction": "positive" if val > 0 else "negative",
                                "strength": (
                                    "strong" if abs_val >= 0.7 else "moderate"
                                ),
                            })
                trends["correlation_trends"].sort(
                    key=lambda x: abs(x["spearman"]), reverse=True
                )
            except Exception:
                pass

    for col in numeric_cols:
        col_data = df[col].dropna()
        if len(col_data) < 3:
            continue
        try:
            idx = pd.Series(range(len(col_data)), index=col_data.index)
            corr = col_data.corr(idx)
            if pd.notna(corr) and abs(corr) >= 0.3:
                trends["monotonic_columns"].append({
                    "column": col,
                    "trend_correlation": round(float(corr), 4),
                    "direction": "increasing" if corr > 0 else "decreasing",
                    "strength": (
                        "strong" if abs(corr) >= 0.7 else "moderate"
                    ),
                })
        except Exception:
            continue

    trends["monotonic_columns"].sort(
        key=lambda x: abs(x["trend_correlation"]), reverse=True
    )

    return trends


def compute_unusual_observations(df: pd.DataFrame) -> Dict[str, Any]:
    """
    Compute unusual observations in the dataset.

    Includes outliers (IQR method), high-missing columns, low-variance
    columns, and extreme values (min/max far from median).

    Args:
        df: Input DataFrame.

    Returns:
        Dictionary with keys:
            - outliers: dict mapping column to outlier detection results
            - total_outliers: total outlier count across all columns
            - high_missing_columns: columns with > 50% missing values
            - low_variance_columns: numeric columns with near-zero variance
            - extreme_values: numeric columns where min/max deviate from median
    """
    unusual: Dict[str, Any] = {
        "outliers": {},
        "total_outliers": 0,
        "high_missing_columns": [],
        "low_variance_columns": [],
        "extreme_values": [],
    }

    if df is None or df.empty:
        return unusual

    numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
    n_rows = len(df)

    outliers = detect_all_outliers(df)
    total_outliers = 0
    for col, result in outliers.items():
        if result.get("count", 0) > 0:
            unusual["outliers"][col] = result
            total_outliers += int(result["count"])
    unusual["total_outliers"] = total_outliers

    from utils.config import MISSING_VALUE_THRESHOLD

    for col in df.columns:
        missing_pct = float(df[col].isna().mean()) if n_rows > 0 else 0.0
        if missing_pct >= MISSING_VALUE_THRESHOLD:
            unusual["high_missing_columns"].append({
                "column": col,
                "missing_percentage": round(missing_pct * 100, 2),
            })
    unusual["high_missing_columns"].sort(
        key=lambda x: x["missing_percentage"], reverse=True
    )

    for col in numeric_cols:
        col_data = df[col].dropna()
        if col_data.empty:
            continue
        try:
            variance = float(col_data.var())
            mean_val = float(col_data.mean())
            if abs(mean_val) > 1e-9:
                cv = abs(variance ** 0.5 / mean_val)
            else:
                cv = float("inf") if variance > 0 else 0.0
            if cv < 0.01 and variance > 0:
                unusual["low_variance_columns"].append({
                    "column": col,
                    "variance": round(variance, 6),
                    "mean": round(mean_val, 4),
                    "coefficient_of_variation": round(cv, 6),
                })
        except Exception:
            continue

    for col in numeric_cols:
        col_data = df[col].dropna()
        if col_data.empty:
            continue
        median = float(col_data.median())
        q1 = float(col_data.quantile(0.25))
        q3 = float(col_data.quantile(0.75))
        iqr = q3 - q1
        min_val = float(col_data.min())
        max_val = float(col_data.max())
        extremes = []
        if iqr > 0:
            if min_val < q1 - 3 * iqr:
                extremes.append(("min", min_val))
            if max_val > q3 + 3 * iqr:
                extremes.append(("max", max_val))
        if extremes:
            unusual["extreme_values"].append({
                "column": col,
                "median": round(median, 4),
                "q1": round(q1, 4),
                "q3": round(q3, 4),
                "extremes": extremes,
            })

    return unusual


def compute_correlations(df: pd.DataFrame) -> Dict[str, Any]:
    """
    Compute important correlations between numeric columns.

    Args:
        df: Input DataFrame.

    Returns:
        Dictionary with keys:
            - correlation_matrix: DataFrame of Pearson correlations
            - strong_positive: list of pairs with r >= 0.7
            - strong_negative: list of pairs with r <= -0.7
            - moderate: list of pairs with 0.3 <= |r| < 0.7
            - has_correlations: whether any strong correlation exists
    """
    correlations: Dict[str, Any] = {
        "correlation_matrix": pd.DataFrame(),
        "strong_positive": [],
        "strong_negative": [],
        "moderate": [],
        "has_correlations": False,
    }

    if df is None or df.empty:
        return correlations

    numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
    if len(numeric_cols) < 2:
        return correlations

    try:
        corr_matrix = df[numeric_cols].corr(method="pearson")
        correlations["correlation_matrix"] = corr_matrix

        from utils.config import CORRELATION_STRONG_THRESHOLD

        for i in range(len(corr_matrix.columns)):
            for j in range(i + 1, len(corr_matrix.columns)):
                col1 = corr_matrix.columns[i]
                col2 = corr_matrix.columns[j]
                val = corr_matrix.iloc[i, j]
                if pd.isna(val):
                    continue
                entry = {
                    "column_1": col1,
                    "column_2": col2,
                    "correlation": round(float(val), 4),
                    "direction": "positive" if val > 0 else "negative",
                }
                if val >= CORRELATION_STRONG_THRESHOLD:
                    correlations["strong_positive"].append(entry)
                elif val <= -CORRELATION_STRONG_THRESHOLD:
                    correlations["strong_negative"].append(entry)
                elif abs(val) >= 0.3:
                    correlations["moderate"].append(entry)

        correlations["strong_positive"].sort(
            key=lambda x: x["correlation"], reverse=True
        )
        correlations["strong_negative"].sort(
            key=lambda x: x["correlation"]
        )
        correlations["moderate"].sort(
            key=lambda x: abs(x["correlation"]), reverse=True
        )

        correlations["has_correlations"] = bool(
            correlations["strong_positive"] or correlations["strong_negative"]
        )
    except Exception:
        pass

    return correlations


def compute_business_stats_summary(df: pd.DataFrame) -> Dict[str, Any]:
    """
    Compute a comprehensive business statistics summary.

    Combines patterns, trends, unusual observations, and correlations into a
    single dictionary suitable for sending to the AI model as the factual
    basis for business insights.

    Args:
        df: Input DataFrame.

    Returns:
        Dictionary with dataset info and all computed statistical sections.
        Includes a 'sufficient_data' flag indicating whether there is enough
        data to generate meaningful insights.
    """
    from modules.data_profiler import get_basic_info

    if df is None or df.empty:
        return {
            "sufficient_data": False,
            "reason": "No dataset loaded or dataset is empty.",
            "dataset_info": {},
        }

    n_rows, n_cols = df.shape
    numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
    categorical_cols = df.select_dtypes(exclude=[np.number]).columns.tolist()

    sufficient = n_rows >= 5 and n_cols >= 1

    summary = {
        "sufficient_data": sufficient,
        "reason": None if sufficient else (
            f"Dataset too small ({n_rows} rows, {n_cols} columns). "
            "Need at least 5 rows and 1 column."
        ),
        "dataset_info": get_basic_info(df),
        "patterns": compute_data_patterns(df),
        "trends": compute_trends(df),
        "unusual": compute_unusual_observations(df),
        "correlations": compute_correlations(df),
    }
    return summary