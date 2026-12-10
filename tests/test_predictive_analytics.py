import unittest

import numpy as np
import pandas as pd

from modules.predictive_analytics import run_predictive_analysis


class PredictiveAnalyticsTests(unittest.TestCase):
    def test_regression_evaluates_only_a_holdout_and_handles_missing_features(self):
        dataframe = pd.DataFrame(
            {
                "signal": np.arange(30, dtype=float),
                "group": ["north", "south"] * 15,
                "target": np.arange(30, dtype=float) * 2 + 1,
            }
        )
        dataframe.loc[[2, 8, 17], "signal"] = np.nan

        result = run_predictive_analysis(
            dataframe,
            target="target",
            task="regression",
            model_name="Linear model",
            test_fraction=0.2,
        )

        self.assertEqual(result["train_rows"] + result["test_rows"], len(dataframe))
        self.assertEqual(result["test_rows"], 6)
        self.assertEqual(
            set(result["metrics"]),
            {"R²", "Mean absolute error", "Root mean squared error"},
        )
        self.assertEqual(len(result["predictions"]), result["test_rows"])
        self.assertIsNone(result["confusion_matrix"])
        self.assertIn("training rows only", result["notes"][0])

    def test_classification_returns_holdout_metrics_and_confusion_matrix(self):
        dataframe = pd.DataFrame(
            {
                "amount": np.arange(40, dtype=float),
                "region": ["east", "west", "north", "south"] * 10,
                "segment": ["premium", "basic"] * 20,
            }
        )

        result = run_predictive_analysis(
            dataframe,
            target="segment",
            task="classification",
            model_name="Random forest",
            test_fraction=0.2,
        )

        self.assertEqual(
            set(result["metrics"]),
            {"Accuracy", "Balanced accuracy", "Weighted F1"},
        )
        self.assertEqual(result["confusion_matrix"].shape, (2, 2))
        self.assertEqual(len(result["predictions"]), result["test_rows"])

    def test_regression_drops_invalid_targets_and_rejects_target_as_feature(self):
        dataframe = pd.DataFrame(
            {
                "feature": np.arange(12, dtype=float),
                "target": [*range(11), "not-a-number"],
            }
        )

        result = run_predictive_analysis(
            dataframe,
            target="target",
            task="regression",
            model_name="Linear model",
        )

        self.assertTrue(
            any("1 row(s) were excluded" in note for note in result["notes"])
        )
        with self.assertRaisesRegex(ValueError, "cannot include the target"):
            run_predictive_analysis(
                dataframe,
                target="target",
                task="regression",
                model_name="Linear model",
                feature_columns=["target"],
            )

    def test_classification_requires_multiple_observations_per_class(self):
        dataframe = pd.DataFrame(
            {
                "feature": range(10),
                "target": ["a"] * 9 + ["rare"],
            }
        )

        with self.assertRaisesRegex(ValueError, "at least two rows"):
            run_predictive_analysis(
                dataframe,
                target="target",
                task="classification",
                model_name="Linear model",
            )


if __name__ == "__main__":
    unittest.main()
