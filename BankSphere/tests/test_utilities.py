import unittest
from unittest.mock import Mock, patch

import pyodbc

from util.property_util import PropertyUtil
from util.db_connection import DBConnection
from dao.database_context import DatabaseContext

from exception.database_connection_error import DatabaseConnectionError


class TestUtilities(unittest.TestCase):

    def setUp(self):
        DBConnection.connection = None

    def tearDown(self):
        DBConnection.connection = None

    def test_property_util_returns_connection_string(self):
        connection_string = PropertyUtil.get_property_string()

        self.assertIsInstance(connection_string, str)
        self.assertIn("DRIVER=", connection_string)
        self.assertIn("SERVER=", connection_string)
        self.assertIn("DATABASE=", connection_string)

    @patch("util.db_connection.pyodbc.connect")
    @patch("util.db_connection.PropertyUtil.get_property_string")
    def test_database_connection_success(
        self,
        mock_property,
        mock_connect
    ):
        expected_connection = Mock()

        mock_property.return_value = "DRIVER=test;SERVER=test;"
        mock_connect.return_value = expected_connection

        connection = DBConnection.get_connection()

        self.assertIs(connection, expected_connection)
        mock_connect.assert_called_once()

    @patch("util.db_connection.pyodbc.connect")
    @patch("util.db_connection.PropertyUtil.get_property_string")
    def test_database_connection_failure(
        self,
        mock_property,
        mock_connect
    ):
        mock_property.return_value = "invalid connection"
        mock_connect.side_effect = pyodbc.Error("Connection failed")

        with self.assertRaises(DatabaseConnectionError) as context:
            DBConnection.get_connection()

        self.assertIn("Unable to connect", str(context.exception))

    @patch("util.database_context.DBConnection.get_connection")
    def test_execute_query(self, mock_connection):
        connection = Mock()
        cursor = Mock()

        mock_connection.return_value = connection
        connection.cursor.return_value = cursor

        cursor.description = [
            ("CustomerID",),
            ("FirstName",)
        ]
        cursor.fetchall.return_value = [
            (1, "Arun"),
            (2, "Priya")
        ]

        result = DatabaseContext.execute_query(
            "SELECT CustomerID, FirstName FROM Customer"
        )

        self.assertEqual(len(result), 2)
        self.assertEqual(result[0]["CustomerID"], 1)
        self.assertEqual(result[0]["FirstName"], "Arun")

    @patch("util.database_context.DBConnection.get_connection")
    def test_execute_non_query(self, mock_connection):
        connection = Mock()
        cursor = Mock()

        mock_connection.return_value = connection
        connection.cursor.return_value = cursor
        cursor.rowcount = 1

        result = DatabaseContext.execute_non_query(
            "UPDATE Account SET Status = ? WHERE AccountID = ?",
            ("Closed", 101)
        )

        self.assertEqual(result, 1)
        connection.commit.assert_called_once()


if __name__ == "__main__":
    unittest.main()