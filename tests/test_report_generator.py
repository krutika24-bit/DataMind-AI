import unittest

import pandas as pd

from modules.report_generator import generate_excel_report, generate_pdf_report


class ReportGeneratorTests(unittest.TestCase):
    def setUp(self):
        self.df = pd.DataFrame(
            {
                "amount": [10, 20, 30],
                "category": ["A", "B", "=SUM(A1:A2)"],
            }
        )

    def test_excel_report_returns_workbook_and_sanitizes_formula_prefixes(self):
        content, filename, mime = generate_excel_report(
            df=self.df,
            dataset_info={"rows": 3, "columns": 2, "memory_usage": "1 KB"},
            missing_df=None,
            duplicate_info={"count": 0},
            descriptive_stats=pd.DataFrame({"amount": [20.0]}, index=["mean"]),
            correlation_insights=[],
            ai_insights="",
        )

        self.assertTrue(content.startswith(b"PK"))
        self.assertEqual(filename, "datamind_analysis_report.xlsx")
        self.assertIn("spreadsheetml", mime)

    def test_pdf_report_returns_pdf_document(self):
        content, filename, mime = generate_pdf_report(
            "# DataMind AI\n\n## Dataset overview\n\n- Rows: 3"
        )

        self.assertTrue(content.startswith(b"%PDF"))
        self.assertEqual(filename, "datamind_analysis_report.pdf")
        self.assertEqual(mime, "application/pdf")


if __name__ == "__main__":
    unittest.main()
