import unittest
from unittest.mock import patch

from dao.report_generator import ReportGenerator
from dao.database_context import DatabaseContext


class TestReportGenerator(unittest.TestCase):

    @patch.object(DatabaseContext, "execute_query")
    def test_statement_report(self, mock_query):
        mock_query.return_value = [
            {
                "TransactionID": 1,
                "AccountID": 101,
                "TransactionType": "Deposit",
                "Amount": 1000
            }
        ]

        result = ReportGenerator.get_statement(
            101,
            "2026-01-01",
            "2026-01-31"
        )

        self.assertEqual(len(result), 1)
        self.assertEqual(result[0]["AccountID"], 101)
        self.assertEqual(result[0]["TransactionType"], "Deposit")

        mock_query.assert_called_once()

    @patch.object(DatabaseContext, "execute_query")
    def test_empty_statement_report(self, mock_query):
        mock_query.return_value = []

        result = ReportGenerator.get_statement(
            101,
            "2026-01-01",
            "2026-01-31"
        )

        self.assertEqual(result, [])

    @patch.object(DatabaseContext, "execute_query")
    def test_monthly_transaction_volume(self, mock_query):
        mock_query.return_value = [
            {
                "Month": "2026-01",
                "TransactionCount": 10
            },
            {
                "Month": "2026-02",
                "TransactionCount": 15
            }
        ]

        result = ReportGenerator.get_monthly_transaction_volume()

        self.assertEqual(len(result), 2)
        self.assertEqual(result[0]["TransactionCount"], 10)

    @patch.object(DatabaseContext, "execute_query")
    def test_monthly_transaction_volume_empty(self, mock_query):
        mock_query.return_value = []

        result = ReportGenerator.get_monthly_transaction_volume()

        self.assertEqual(result, [])

    @patch.object(DatabaseContext, "execute_query")
    def test_top_spenders_report(self, mock_query):
        mock_query.return_value = [
            {
                "CustomerID": 1,
                "FirstName": "Arun",
                "LastName": "Kumar",
                "TotalSpent": 15000
            }
        ]

        result = ReportGenerator.generate_top_spenders(5)

        self.assertEqual(len(result), 1)
        self.assertEqual(result[0]["TotalSpent"], 15000)

        mock_query.assert_called_once()

    @patch.object(DatabaseContext, "execute_query")
    def test_unreviewed_fraud_report(self, mock_query):
        mock_query.return_value = [
            {
                "FlagID": 1,
                "TransactionID": 101,
                "Reason": "Rapid transfers",
                "Reviewed": False
            }
        ]

        result = ReportGenerator.generate_unreviewed_fraud_report()

        self.assertEqual(len(result), 1)
        self.assertFalse(result[0]["Reviewed"])

    @patch.object(DatabaseContext, "execute_query")
    def test_unreviewed_fraud_report_empty(self, mock_query):
        mock_query.return_value = []

        result = ReportGenerator.generate_unreviewed_fraud_report()

        self.assertEqual(result, [])


if __name__ == "__main__":
    unittest.main()