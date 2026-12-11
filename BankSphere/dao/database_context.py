
from util.db_connection import DBConnection


class DatabaseContext:

    @staticmethod
    def execute_query(query: str, params: tuple = ()) -> list:
        """Execute a SELECT query and return rows as dictionaries."""
        connection = DBConnection.get_connection()
        cursor = connection.cursor()

        try:
            cursor.execute(query, params)

            if cursor.description is None:
                return []

            columns = [column[0] for column in cursor.description]
            rows = cursor.fetchall()

            return [
                dict(zip(columns, row))
                for row in rows
            ]

        finally:
            cursor.close()

    @staticmethod
    def execute_non_query(query: str, params: tuple = ()) -> int:
        """Execute INSERT, UPDATE or DELETE and return affected rows."""
        connection = DBConnection.get_connection()
        cursor = connection.cursor()

        try:
            cursor.execute(query, params)
            affected_rows = cursor.rowcount
            connection.commit()

            return affected_rows

        except Exception:
            connection.rollback()
            raise

        finally:
            cursor.close()

    @staticmethod
    def get_database_info() -> list:
        """Display the connected database and SQL Server details."""
        query = """
            SELECT
                DB_NAME() AS DatabaseName,
                @@SERVERNAME AS ServerName,
                GETDATE() AS CurrentDatabaseDate
        """

        return DatabaseContext.execute_query(query)

    @staticmethod
    def get_table_counts() -> list:
        """Display the number of records in each BankSphere table."""
        query = """
            SELECT 'Customer' AS TableName, COUNT(*) AS TotalRecords
            FROM Customer

            UNION ALL

            SELECT 'Account', COUNT(*) FROM Account

            UNION ALL

            SELECT 'Transaction', COUNT(*) FROM [Transaction]

            UNION ALL

            SELECT 'Branch', COUNT(*) FROM Branch

            UNION ALL

            SELECT 'Card', COUNT(*) FROM Card

            UNION ALL

            SELECT 'FraudFlag', COUNT(*) FROM FraudFlag
        """

        return DatabaseContext.execute_query(query)

    @staticmethod
    def get_recent_transactions(limit: int = 5) -> list:
        """Display the latest transactions without changing database data."""
        if limit < 1 or limit > 100:
            raise ValueError("Limit must be between 1 and 100.")

        query = """
            SELECT TOP (?)
                TransactionID,
                AccountID,
                TransactionType,
                Amount,
                TransactionDate,
                RelatedAccountID
            FROM [Transaction]
            ORDER BY TransactionDate DESC
        """

        return DatabaseContext.execute_query(query, (limit,))
