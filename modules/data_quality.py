"""Dataset quality scoring, type suggestions, and safe cleaning previews."""

import re
from typing import Any, Dict, List, Optional

import numpy as np
import pandas as pd

from modules.data_cleaner import (
    convert_column_types,
    fill_missing_column_wise,
    remove_duplicates,
    remove_outliers_all_numeric,
)


_IDENTIFIER_NAME = re.compile(
    r"(?:^|[\s_-])(id|code|zip|postal|phone|account|sku|ssn)(?:$|[\s_-])",
    re.IGNORECASE,
)
_DATE_NAME = re.compile(r"date|time|timestamp|created|updated|dob", re.IGNORECASE)
_DATE_VALUE = re.compile(
    r"(?:\d{4}[-/]\d{1,2}|"
    r"\d{1,2}[-/]\d{1,2}[-/]\d{2,4}|"
    r"\d{4}-\d{2}-\d{2}T)",
    re.IGNORECASE,
)
_SCORE_WEIGHTS = {
    "completeness": 0.40,
    "uniqueness": 0.25,
    "outlier_resilience": 0.20,
    "type_consistency": 0.15,
}


def _suggested_column_types(df: pd.DataFrame) -> List[Dict[str, Any]]:
    suggestions = []
    for column in df.columns:
        series = df[column]
        if not (
            pd.api.types.is_object_dtype(series.dtype)
            or pd.api.types.is_string_dtype(series.dtype)
            or isinstance(series.dtype, pd.CategoricalDtype)
        ):
            continue

        values = series.dropna()
        if len(values) < 3:
            continue

        normalized_name = re.sub(r"([a-z0-9])([A-Z])", r"\1 \2", str(column))
        column_is_identifier = bool(_IDENTIFIER_NAME.search(normalized_name))
        text_values = values.astype("string").str.strip()
        text_values = text_values[text_values.ne("")]
        if text_values.empty:
            continue

        numeric_values = pd.to_numeric(text_values, errors="coerce")
        numeric_rate = float(numeric_values.notna().mean())
        if numeric_rate >= 0.9 and not column_is_identifier:
            suggestions.append(
                {
                    "column": column,
                    "suggested_type": "numeric",
                    "parse_percentage": round(numeric_rate * 100, 1),
                }
            )
            continue

        has_date_signal = bool(
            _DATE_NAME.search(str(column))
            or text_values.str.contains(_DATE_VALUE, regex=True, na=False).any()
        )
        if has_date_signal:
            parsed_dates = pd.to_datetime(
                text_values,
                errors="coerce",
                format="mixed",
            )
            date_rate = float(parsed_dates.notna().mean())
            if date_rate >= 0.9:
                suggestions.append(
                    {
                        "column": column,
                        "suggested_type": "datetime",
                        "parse_percentage": round(date_rate * 100, 1),
                    }
                )

    return suggestions


def analyze_data_quality(df: pd.DataFrame) -> Dict[str, Any]:
    """Return a transparent heuristic score and measurable quality findings."""
    row_count, column_count = df.shape
    total_cells = row_count * column_count
    missing_count = int(df.isna().sum().sum())
    duplicate_count = int(df.duplicated().sum())
    type_suggestions = _suggested_column_types(df)

    outlier_details: Dict[Any, Dict[str, Any]] = {}
    numeric_columns = df.select_dtypes(include=[np.number]).columns
    numeric_observation_count = 0
    outlier_count = 0
    for column in numeric_columns:
        values = df[column].dropna()
        numeric_observation_count += int(len(values))
        if len(values) < 4:
            continue
        q1 = values.quantile(0.25)
        q3 = values.quantile(0.75)
        iqr = q3 - q1
        if not np.isfinite(iqr) or iqr <= 0:
            continue
        lower_bound = q1 - 1.5 * iqr
        upper_bound = q3 + 1.5 * iqr
        count = int(((values < lower_bound) | (values > upper_bound)).sum())
        if count:
            outlier_details[column] = {
                "count": count,
                "lower_bound": float(lower_bound),
                "upper_bound": float(upper_bound),
            }
            outlier_count += count

    if not total_cells:
        components = {name: 0.0 for name in _SCORE_WEIGHTS}
    else:
        components = {
            "completeness": 100 * (1 - missing_count / total_cells),
            "uniqueness": (
                100 * (1 - duplicate_count / row_count) if row_count else 0.0
            ),
            "outlier_resilience": (
                100 * (1 - outlier_count / numeric_observation_count)
                if numeric_observation_count
                else 100.0
            ),
            "type_consistency": (
                100 * (1 - len(type_suggestions) / column_count)
                if column_count
                else 0.0
            ),
        }
    score = round(
        sum(_SCORE_WEIGHTS[name] * components[name] for name in _SCORE_WEIGHTS),
        1,
    )

    missing_by_column = [
        {
            "column": column,
            "count": int(count),
            "percentage": round(100 * count / row_count, 1) if row_count else 0.0,
        }
        for column, count in df.isna().sum().items()
        if count
    ]
    missing_by_column.sort(key=lambda item: item["count"], reverse=True)

    issues = []
    if missing_count:
        issues.append(
            {
                "issue": "Missing values",
                "count": missing_count,
                "severity": "High" if missing_count / max(total_cells, 1) >= 0.2 else "Medium",
                "details": f"Across {len(missing_by_column)} column(s)",
            }
        )
    if duplicate_count:
        issues.append(
            {
                "issue": "Duplicate rows",
                "count": duplicate_count,
                "severity": (
                    "High" if duplicate_count / max(row_count, 1) >= 0.1 else "Medium"
                ),
                "details": f"{100 * duplicate_count / max(row_count, 1):.1f}% of rows",
            }
        )
    if outlier_count:
        issues.append(
            {
                "issue": "Potential outliers",
                "count": outlier_count,
                "severity": "Review",
                "details": f"Across {len(outlier_details)} numeric column(s); IQR rule",
            }
        )
    if type_suggestions:
        issues.append(
            {
                "issue": "Possible type mismatches",
                "count": len(type_suggestions),
                "severity": "Review",
                "details": "High-confidence parse suggestions; confirm before applying",
            }
        )

    return {
        "score": score,
        "grade": (
            "Excellent" if score >= 90 else
            "Good" if score >= 75 else
            "Fair" if score >= 55 else
            "Needs attention"
        ),
        "components": {key: round(value, 1) for key, value in components.items()},
        "issues": issues,
        "missing_count": missing_count,
        "missing_by_column": missing_by_column,
        "duplicate_count": duplicate_count,
        "outlier_count": outlier_count,
        "outlier_details": outlier_details,
        "type_suggestions": type_suggestions,
    }


def preview_quality_actions(
    df: pd.DataFrame,
    *,
    fill_missing: bool = False,
    remove_duplicates_flag: bool = False,
    convert_columns: Optional[Dict[str, str]] = None,
    remove_outliers: bool = False,
) -> pd.DataFrame:
    """Apply selected, allow-listed cleaning steps to a copy for review."""
    result = df.copy()
    conversions = convert_columns or {}
    allowed_types = {"numeric", "datetime"}
    for column, target_type in conversions.items():
        if column not in result.columns:
            raise ValueError(f"Column no longer exists: {column}")
        if target_type not in allowed_types:
            raise ValueError(f"Unsupported suggested type: {target_type}")
    if conversions:
        result = convert_column_types(result, conversions)
    if fill_missing:
        result = fill_missing_column_wise(
            result,
            numeric_strategy="median",
            categorical_strategy="mode",
        )
    if remove_duplicates_flag:
        result = remove_duplicates(result)
    if remove_outliers:
        result, _ = remove_outliers_all_numeric(result, multiplier=1.5)
    return result
