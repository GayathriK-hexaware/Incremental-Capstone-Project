
from dao.database_context import DatabaseContext


class ReportGenerator:

    @staticmethod
    def get_statement(
        account_id: int,
        from_date: str,
        to_date: str
    ) -> list[dict]:

        query = """
            SELECT
                TransactionID,
                AccountID,
                TransactionType,
                Amount,
                TransactionDate,
                RelatedAccountID
            FROM [Transaction]
            WHERE
                (AccountID = ? OR RelatedAccountID = ?)
                AND TransactionDate BETWEEN ? AND ?
            ORDER BY TransactionDate
        """

        return DatabaseContext.execute_query(
            query,
            (account_id, account_id, from_date, to_date)
        )

    @staticmethod
    def get_monthly_transaction_volume() -> list[dict]:

        query = """
            SELECT
                CONVERT(CHAR(7), TransactionDate, 120) AS Month,
                COUNT(*) AS TransactionCount
            FROM [Transaction]
            GROUP BY CONVERT(CHAR(7), TransactionDate, 120)
            ORDER BY Month
        """

        return DatabaseContext.execute_query(query)

    @staticmethod
    def generate_top_spenders(limit: int = 5) -> list[dict]:

        query = """
            SELECT TOP (?)
                c.CustomerID,
                c.FirstName,
                c.LastName,
                SUM(t.Amount) AS TotalSpent
            FROM Customer c
            INNER JOIN Account a
                ON c.CustomerID = a.CustomerID
            INNER JOIN [Transaction] t
                ON a.AccountID = t.AccountID
            WHERE t.TransactionType IN ('Withdrawal', 'Transfer')
            GROUP BY
                c.CustomerID,
                c.FirstName,
                c.LastName
            ORDER BY TotalSpent DESC
        """

        return DatabaseContext.execute_query(query, (limit,))

    @staticmethod
    def generate_unreviewed_fraud_report() -> list[dict]:

        query = """
            SELECT
                FlagID,
                TransactionID,
                Reason,
                FlaggedOn,
                Reviewed
            FROM FraudFlag
            WHERE Reviewed = 0
            ORDER BY FlaggedOn DESC
        """

        return DatabaseContext.execute_query(query)
