"""Focused tests for the cleaning rules and core business calculations."""

from __future__ import annotations

import unittest

import pandas as pd

from src.analysis import analyze_retail_data
from src.data_pipeline import prepare_transactions


class DataPipelineTests(unittest.TestCase):
    def setUp(self) -> None:
        self.raw = pd.DataFrame(
            [
                ["100001", "12345A", " Valid product ", 2, "2011-01-01 10:00", 10.0, "10001", "United Kingdom"],
                ["100001", "12345A", " Valid product ", 2, "2011-01-01 10:00", 10.0, "10001", "United Kingdom"],
                ["C10002", "12345A", "Valid product", -1, "2011-01-02 11:00", 10.0, "10001", "United Kingdom"],
                ["100003", "POST", "Postage", 1, "2011-01-03 12:00", 5.0, None, "France"],
                ["100004", "54321", None, 1, "2011-01-04 13:00", 5.0, "10002", "France"],
                ["100005", "54321", "Free item", 1, "2011-01-05 14:00", 0.0, "10002", "France"],
                ["100006", "54321", "Second product", 3, "2011-01-06 15:00", 4.0, None, "France"],
            ],
            columns=[
                "InvoiceNo", "StockCode", "Description", "Quantity", "InvoiceDate",
                "UnitPrice", "CustomerID", "Country",
            ],
        )

    def test_cleaning_rules_are_auditable(self) -> None:
        transactions, sales = prepare_transactions(self.raw)
        self.assertEqual(len(transactions), 6)
        self.assertEqual(len(sales), 2)
        self.assertTrue(transactions.loc[transactions["InvoiceNo"] == "C10002", "IsCancelledInvoice"].all())
        self.assertTrue(sales["Revenue"].gt(0).all())
        self.assertEqual(sales["Description"].iloc[0], "Valid product")

    def test_core_metrics_use_valid_sales_only(self) -> None:
        transactions, sales = prepare_transactions(self.raw)
        results = analyze_retail_data(transactions, sales)
        self.assertEqual(results["metrics"]["orders"], 2)
        self.assertAlmostEqual(results["metrics"]["revenue_gbp"], 32.0)
        self.assertEqual(results["metrics"]["known_customers"], 1)


if __name__ == "__main__":
    unittest.main()

