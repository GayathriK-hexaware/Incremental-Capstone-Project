
from datetime import datetime
from decimal import Decimal
from typing import Union

from dao.i_transaction_service import ITransactionService
from entity.transaction import Transaction
from entity.transfer_transaction import TransferTransaction
from exception.invalid_transaction_amount_error import InvalidTransactionAmountError
from exception.account_not_found_error import AccountNotFoundError
from exception.account_frozen_error import AccountFrozenError
from exception.insufficient_balance_error import InsufficientBalanceError
from util.db_connection import DBConnection


class TransactionService(ITransactionService):

    connection = None

    def __init__(self):
        if TransactionService.connection is None:
            TransactionService.connection = DBConnection.get_connection()

    def _get_account_details(self, account_id: int):
        cursor = self.connection.cursor()

        try:
            cursor.execute(
                """
                SELECT Balance, Status, AccountType
                FROM Account
                WHERE AccountID = ?
                """,
                (account_id,)
            )

            row = cursor.fetchone()

            if row is None:
                raise AccountNotFoundError(
                    f"Account {account_id} not found."
                )

            balance = Decimal(str(row[0]))
            status = row[1]

            if status in ("Frozen", "Closed"):
                raise AccountFrozenError(
                    f"Account {account_id} is {status}."
                )

            return balance

        finally:
            cursor.close()

    def _insert_transaction(
        self,
        cursor,
        account_id: int,
        transaction_type: str,
        amount: Decimal,
        related_account_id=None
    ) -> Transaction:

        transaction_date = datetime.now()

        cursor.execute(
            """
            INSERT INTO [Transaction]
            (AccountID, TransactionType, Amount,
             TransactionDate, RelatedAccountID)
            OUTPUT INSERTED.TransactionID
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                account_id,
                transaction_type,
                amount,
                transaction_date,
                related_account_id
            )
        )

        transaction_id = cursor.fetchone()[0]

        if transaction_type == "Transfer":
            return TransferTransaction(
            transaction_id=transaction_id,
            account_id=account_id,
            amount=amount,
            transaction_date=transaction_date,
            related_account=related_account_id
    )

        return Transaction(
            transaction_id=transaction_id,
            account_id=account_id,
            transaction_type=transaction_type,
            amount=amount,
            transaction_date=transaction_date,
            related_account_id=related_account_id
        )

    def deposit(
        self,
        account_id: int,
        amount: Union[Decimal, float]
    ) -> Transaction:

        dec_amount = Decimal(str(amount))

        if dec_amount <= Decimal("0"):
            raise InvalidTransactionAmountError(
                "Deposit amount must be greater than zero."
            )

        cursor = self.connection.cursor()

        try:
            balance = self._get_account_details(account_id)
            new_balance = balance + dec_amount

            cursor.execute(
                """
                UPDATE Account
                SET Balance = ?
                WHERE AccountID = ?
                """,
                (new_balance, account_id)
            )

            transaction = self._insert_transaction(
                cursor,
                account_id,
                "Deposit",
                dec_amount
            )

            self.connection.commit()
            return transaction

        except Exception:
            self.connection.rollback()
            raise

        finally:
            cursor.close()

    def withdraw(
        self,
        account_id: int,
        amount: Union[Decimal, float]
    ) -> Transaction:

        dec_amount = Decimal(str(amount))

        if dec_amount <= Decimal("0"):
            raise InvalidTransactionAmountError(
                "Withdrawal amount must be greater than zero."
            )

        cursor = self.connection.cursor()

        try:
            balance = self._get_account_details(account_id)

            if dec_amount > balance:
                raise InsufficientBalanceError(
                    "Insufficient account balance."
                )

            new_balance = balance - dec_amount

            cursor.execute(
                """
                UPDATE Account
                SET Balance = ?
                WHERE AccountID = ?
                """,
                (new_balance, account_id)
            )

            transaction = self._insert_transaction(
                cursor,
                account_id,
                "Withdrawal",
                dec_amount
            )

            self.connection.commit()
            return transaction

        except Exception:
            self.connection.rollback()
            raise

        finally:
            cursor.close()

    def transfer(
        self,
        from_account_id: int,
        to_account_id: int,
        amount: Union[Decimal, float]
    ) -> Transaction:

        dec_amount = Decimal(str(amount))

        if dec_amount <= Decimal("0"):
            raise InvalidTransactionAmountError(
                "Transfer amount must be greater than zero."
            )

        if from_account_id == to_account_id:
            raise ValueError(
                "Source and destination accounts must be different."
            )

        cursor = self.connection.cursor()

        try:
            source_balance = self._get_account_details(
                from_account_id
            )

            destination_balance = self._get_account_details(
                to_account_id
            )

            if dec_amount > source_balance:
                raise InsufficientBalanceError(
                    "Insufficient balance for transfer."
                )

            cursor.execute(
                """
                UPDATE Account
                SET Balance = ?
                WHERE AccountID = ?
                """,
                (source_balance - dec_amount, from_account_id)
            )

            cursor.execute(
                """
                UPDATE Account
                SET Balance = ?
                WHERE AccountID = ?
                """,
                (destination_balance + dec_amount, to_account_id)
            )

            transaction = self._insert_transaction(
                cursor,
                from_account_id,
                "Transfer",
                dec_amount,
                to_account_id
            )

            self.connection.commit()
            return transaction

        except Exception:
            self.connection.rollback()
            raise

        finally:
            cursor.close()

    def get_statement(
        self,
        account_id: int,
        from_date: datetime,
        to_date: datetime
    ) -> list[Transaction]:

        self._get_account_details(account_id)

        if from_date > to_date:
            raise ValueError(
                "From date cannot be after to date."
            )

        cursor = self.connection.cursor()

        try:
            cursor.execute(
                """
                SELECT TransactionID, AccountID, TransactionType,
                       Amount, TransactionDate, RelatedAccountID
                FROM [Transaction]
                WHERE (AccountID = ? OR RelatedAccountID = ?)
                  AND TransactionDate BETWEEN ? AND ?
                ORDER BY TransactionDate ASC
                """,
                (account_id, account_id, from_date, to_date)
            )

            rows = cursor.fetchall()
            transactions = []

            for row in rows:
                tx_id, acc_id, tx_type, amount, tx_date, related_id = row

                if tx_type == "Transfer":
                    transaction = TransferTransaction(
                    transaction_id=tx_id,
                    account_id=acc_id,
                    amount=Decimal(str(amount)),
                    transaction_date=tx_date,
                    related_account=related_id
                )
                else:
                    transaction = Transaction(
                        transaction_id=tx_id,
                        account_id=acc_id,
                        transaction_type=tx_type,
                        amount=Decimal(str(amount)),
                        transaction_date=tx_date,
                        related_account_id=related_id
                    )

                transactions.append(transaction)

            return transactions

        finally:
            cursor.close()
