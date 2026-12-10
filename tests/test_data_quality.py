import unittest

import numpy as np
import pandas as pd

from modules.data_quality import analyze_data_quality, preview_quality_actions


class DataQualityTests(unittest.TestCase):
    def test_clean_dataset_scores_full_marks(self):
        dataframe = pd.DataFrame(
            {
                "amount": [1, 2, 3, 4],
                "category": ["a", "b", "a", "b"],
            }
        )

        report = analyze_data_quality(dataframe)

        self.assertEqual(report["score"], 100.0)
        self.assertEqual(report["grade"], "Excellent")
        self.assertEqual(report["issues"], [])

    def test_analyzer_reports_quality_issues_and_avoids_id_conversion(self):
        dataframe = pd.DataFrame(
            {
                "amount": [1, 2, 3, 4, 1000, np.nan, 1],
                "amount_text": ["10", "11", "12", "13", "14", "15", "10"],
                "customer_id": ["001", "002", "003", "004", "005", "006", "001"],
                "event_date": [
                    "2024-01-01",
                    "2024-01-02",
                    "2024-01-03",
                    "2024-01-04",
                    "2024-01-05",
                    "2024-01-06",
                    "2024-01-01",
                ],
            }
        )

        report = analyze_data_quality(dataframe)
        issue_names = {issue["issue"] for issue in report["issues"]}
        suggested_columns = {
            item["column"] for item in report["type_suggestions"]
        }

        self.assertLess(report["score"], 100)
        self.assertEqual(report["missing_count"], 1)
        self.assertEqual(report["duplicate_count"], 1)
        self.assertEqual(report["outlier_count"], 1)
        self.assertEqual(
            issue_names,
            {
                "Missing values",
                "Duplicate rows",
                "Potential outliers",
                "Possible type mismatches",
            },
        )
        self.assertIn("amount_text", suggested_columns)
        self.assertIn("event_date", suggested_columns)
        self.assertNotIn("customer_id", suggested_columns)

    def test_preview_applies_selected_operations_without_mutating_source(self):
        dataframe = pd.DataFrame(
            {
                "amount": [1.0, 2.0, np.nan, 4.0, 4.0],
                "amount_text": ["10", "11", "12", "13", "13"],
                "category": ["a", "b", "a", "b", "b"],
            }
        )
        original = dataframe.copy(deep=True)

        preview = preview_quality_actions(
            dataframe,
            fill_missing=True,
            remove_duplicates_flag=True,
            convert_columns={"amount_text": "numeric"},
        )

        pd.testing.assert_frame_equal(dataframe, original)
        self.assertEqual(preview.isna().sum().sum(), 0)
        self.assertTrue(pd.api.types.is_numeric_dtype(preview["amount_text"]))
        self.assertEqual(len(preview), 4)

    def test_preview_rejects_unapproved_type_suggestions(self):
        dataframe = pd.DataFrame({"category": ["a", "b", "c"]})

        with self.assertRaises(ValueError):
            preview_quality_actions(
                dataframe,
                convert_columns={"category": "string"},
            )

    def test_empty_dataset_receives_zero_score(self):
        report = analyze_data_quality(pd.DataFrame())

        self.assertEqual(report["score"], 0.0)
        self.assertEqual(report["grade"], "Needs attention")


if __name__ == "__main__":
    unittest.main()
