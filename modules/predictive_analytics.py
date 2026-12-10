"""Leakage-aware holdout evaluation for common tabular prediction tasks."""

import math
from typing import Any, Dict, List, Optional

import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestClassifier, RandomForestRegressor
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LinearRegression, LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    balanced_accuracy_score,
    confusion_matrix,
    f1_score,
    mean_absolute_error,
    mean_squared_error,
    r2_score,
)
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler


MODEL_OPTIONS = ["Linear model", "Random forest"]
_MINIMUM_ROWS = 10
_MAX_CATEGORIES = 50


def get_predictive_feature_columns(df: pd.DataFrame) -> List[Any]:
    """Return columns supported by the tabular preprocessing pipeline."""
    numeric = df.select_dtypes(include=[np.number]).columns.tolist()
    categorical = df.select_dtypes(
        include=["object", "string", "category", "bool"]
    ).columns.tolist()
    return list(dict.fromkeys([*numeric, *categorical]))


def run_predictive_analysis(
    df: pd.DataFrame,
    *,
    target: Any,
    task: str,
    model_name: str,
    test_fraction: float = 0.2,
    feature_columns: Optional[List[Any]] = None,
    random_state: int = 42,
) -> Dict[str, Any]:
    """Fit a tabular model and report metrics on an untouched holdout split.

    Imputation, category encoding, and scaling are inside the sklearn pipeline,
    so their learned values come only from the training partition.
    """
    if task not in {"classification", "regression"}:
        raise ValueError("Choose either classification or regression.")
    if model_name not in MODEL_OPTIONS:
        raise ValueError("Choose a supported model.")
    if not 0.1 <= test_fraction <= 0.5:
        raise ValueError("The test fraction must be between 10% and 50%.")
    if target not in df.columns:
        raise ValueError("The selected target column is not in this dataset.")

    supported_columns = get_predictive_feature_columns(df)
    if feature_columns is None:
        selected_features = [column for column in supported_columns if column != target]
    else:
        selected_features = list(dict.fromkeys(feature_columns))
        invalid_features = [
            column
            for column in selected_features
            if column not in supported_columns or column == target
        ]
        if invalid_features:
            raise ValueError(
                "Features must be supported columns and cannot include the target."
            )
    if not selected_features:
        raise ValueError("Select at least one supported feature besides the target.")

    features = df[selected_features].copy()
    numeric_columns = features.select_dtypes(include=[np.number]).columns.tolist()
    categorical_columns = [
        column for column in selected_features if column not in numeric_columns
    ]
    if numeric_columns:
        features[numeric_columns] = features[numeric_columns].replace(
            [np.inf, -np.inf], np.nan
        )
    for column in categorical_columns:
        features[column] = features[column].map(
            lambda value: str(value) if pd.notna(value) else np.nan
        )

    labels = df[target].copy()
    invalid_target_rows = 0
    if task == "regression":
        numeric_labels = pd.to_numeric(labels, errors="coerce")
        invalid_target_rows = int((labels.notna() & numeric_labels.isna()).sum())
        labels = numeric_labels

    valid_target = labels.notna()
    excluded_target_rows = int((~valid_target).sum())
    features = features.loc[valid_target]
    labels = labels.loc[valid_target]
    if len(labels) < _MINIMUM_ROWS:
        raise ValueError(
            f"At least {_MINIMUM_ROWS} rows with a valid target are needed."
        )

    stratify = None
    if task == "classification":
        class_counts = labels.value_counts()
        class_count = len(class_counts)
        if class_count < 2:
            raise ValueError("Classification requires at least two target classes.")
        if (class_counts < 2).any():
            raise ValueError(
                "Each target class needs at least two rows for a train/test split."
            )
        test_rows = max(math.ceil(len(labels) * test_fraction), class_count)
        if test_rows >= len(labels) or len(labels) - test_rows < class_count:
            raise ValueError(
                "There are too few rows for a holdout set containing every class. "
                "Add data or reduce the number of target classes."
            )
        stratify = labels
    else:
        test_rows = math.ceil(len(labels) * test_fraction)
        if test_rows < 2 or len(labels) - test_rows < 2:
            raise ValueError(
                "Regression needs at least two rows in both the training and test sets."
            )

    X_train, X_test, y_train, y_test = train_test_split(
        features,
        labels,
        test_size=test_rows,
        random_state=random_state,
        stratify=stratify,
    )

    transformers = []
    if numeric_columns:
        numeric_pipeline = Pipeline(
            steps=[
                ("imputer", SimpleImputer(strategy="median", keep_empty_features=True)),
                ("scaler", StandardScaler()),
            ]
        )
        transformers.append(("numeric", numeric_pipeline, numeric_columns))
    if categorical_columns:
        categorical_pipeline = Pipeline(
            steps=[
                (
                    "imputer",
                    SimpleImputer(
                        strategy="most_frequent",
                        keep_empty_features=True,
                    ),
                ),
                (
                    "encoder",
                    OneHotEncoder(
                        handle_unknown="ignore",
                        max_categories=_MAX_CATEGORIES,
                    ),
                ),
            ]
        )
        transformers.append(
            ("categorical", categorical_pipeline, categorical_columns)
        )

    preprocessor = ColumnTransformer(transformers=transformers)
    if task == "classification":
        estimator = (
            LogisticRegression(max_iter=1000)
            if model_name == "Linear model"
            else RandomForestClassifier(
                n_estimators=200,
                class_weight="balanced",
                random_state=random_state,
                n_jobs=-1,
            )
        )
    else:
        estimator = (
            LinearRegression()
            if model_name == "Linear model"
            else RandomForestRegressor(
                n_estimators=200,
                random_state=random_state,
                n_jobs=-1,
            )
        )

    pipeline = Pipeline(
        steps=[("preprocessor", preprocessor), ("model", estimator)]
    )
    pipeline.fit(X_train, y_train)
    predictions = pipeline.predict(X_test)

    if task == "classification":
        metrics = {
            "Accuracy": float(accuracy_score(y_test, predictions)),
            "Balanced accuracy": float(
                balanced_accuracy_score(y_test, predictions)
            ),
            "Weighted F1": float(
                f1_score(y_test, predictions, average="weighted", zero_division=0)
            ),
        }
        class_labels = pipeline.named_steps["model"].classes_
        confusion = pd.DataFrame(
            confusion_matrix(y_test, predictions, labels=class_labels),
            index=[str(label) for label in class_labels],
            columns=[str(label) for label in class_labels],
        )
    else:
        metrics = {
            "R²": float(r2_score(y_test, predictions)),
            "Mean absolute error": float(mean_absolute_error(y_test, predictions)),
            "Root mean squared error": float(
                mean_squared_error(y_test, predictions) ** 0.5
            ),
        }
        confusion = None

    prediction_frame = pd.DataFrame(
        {
            "Actual": y_test.to_numpy(),
            "Predicted": predictions,
        },
        index=y_test.index,
    ).sort_index()

    notes = [
        "Preprocessing is fitted on training rows only; the test set is held out for evaluation.",
        "Random splitting assumes independent rows. Use a time-aware or group-aware validation strategy for time series or repeated entities.",
    ]
    if excluded_target_rows:
        notes.append(
            f"{excluded_target_rows} row(s) were excluded because the target was missing or invalid."
        )

    return {
        "task": task,
        "target": target,
        "model_name": model_name,
        "feature_columns": selected_features,
        "train_rows": len(X_train),
        "test_rows": len(X_test),
        "metrics": metrics,
        "predictions": prediction_frame,
        "confusion_matrix": confusion,
        "notes": notes,
    }
