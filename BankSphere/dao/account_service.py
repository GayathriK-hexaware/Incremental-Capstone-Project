
from dao.i_account_service import IAccountService
from util.db_connection import DBConnection


class AccountService(IAccountService):

    connection = None

    def __init__(self) -> None:
        AccountService.connection = DBConnection.get_connection()

    def get_account_by_id(self, account_id: int):
        cursor = self.connection.cursor()

        cursor.execute(
            "SELECT * FROM Account WHERE AccountID = ?",
            (account_id,)
        )

        row = cursor.fetchone()

        if row is None:
            return None

        columns = [column[0] for column in cursor.description]
        return dict(zip(columns, row))

    def get_accounts_by_customer_id(self, customer_id: int) -> list:
        cursor = self.connection.cursor()

        cursor.execute(
            "SELECT * FROM Account WHERE CustomerID = ?",
            (customer_id,)
        )

        rows = cursor.fetchall()
        columns = [column[0] for column in cursor.description]

        return [
            dict(zip(columns, row))
            for row in rows
        ]

    def open_account(self, account_data) -> int:
        cursor = self.connection.cursor()

        cursor.execute(
            """
            INSERT INTO Account
                (CustomerID, AccountType, Balance, OpenedDate, Status)
            OUTPUT INSERTED.AccountID
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                account_data.customer_id,
                account_data.account_type,
                account_data.balance,
                account_data.opened_date,
                account_data.status
            )
        )

        account_id = cursor.fetchone()[0]
        self.connection.commit()

        return account_id

    def update_account(self, account_data) -> bool:
        cursor = self.connection.cursor()

        cursor.execute(
            """
            UPDATE Account
            SET CustomerID = ?,
                AccountType = ?,
                Balance = ?,
                OpenedDate = ?,
                Status = ?
            WHERE AccountID = ?
            """,
            (
                account_data.customer_id,
                account_data.account_type,
                account_data.balance,
                account_data.opened_date,
                account_data.status,
                account_data.account_id
            )
        )

        self.connection.commit()
        return cursor.rowcount > 0

    def close_account(self, account_id: int) -> bool:
        cursor = self.connection.cursor()

        cursor.execute(
            """
            UPDATE Account
            SET Status = 'Closed'
            WHERE AccountID = ?
            """,
            (account_id,)
        )

        self.connection.commit()
        return cursor.rowcount > 0
