
from datetime import datetime, timedelta
from decimal import Decimal

from dao.i_fraud_detection_service import IFraudDetectionService
from entity.fraud_flag import FraudFlag
from exception.suspicious_activity_error import SuspiciousActivityError
from exception.account_not_found_error import AccountNotFoundError
from util.db_connection import DBConnection


class FraudDetectionService(IFraudDetectionService):

    connection = None

    def __init__(self):
        if FraudDetectionService.connection is None:
            FraudDetectionService.connection = DBConnection.get_connection()

    def evaluate(self, transaction_id: int) -> bool:
        cursor = self.connection.cursor()
        try:
            cursor.execute("""
                SELECT AccountID, TransactionType, TransactionDate
                FROM [Transaction]
                WHERE TransactionID = ?
            """, (transaction_id,))

            transaction = cursor.fetchone()

            if transaction is None:
                raise AccountNotFoundError(
                    f"Transaction ID {transaction_id} not found"
                )

            account_id, transaction_type, transaction_date = transaction

            if transaction_type != "Transfer":
                return False

            start_time = transaction_date - timedelta(minutes=2)

            cursor.execute("""
                SELECT COUNT(*)
                FROM [Transaction]
                WHERE AccountID = ?
                  AND TransactionType = 'Transfer'
                  AND TransactionDate BETWEEN ? AND ?
            """, (account_id, start_time, transaction_date))

            transfer_count = cursor.fetchone()[0]

            if transfer_count < 5:
                return False

            cursor.execute("""
                SELECT FlagID
                FROM FraudFlag
                WHERE TransactionID = ?
            """, (transaction_id,))

            existing_flag = cursor.fetchone()

            if existing_flag is None:
                reason = "Five transfers from the same account within two minutes"

                cursor.execute("""
                    INSERT INTO FraudFlag
                    (TransactionID, Reason, FlaggedOn, Reviewed)
                    VALUES (?, ?, ?, ?)
                """, (transaction_id, reason, datetime.now(), False))

                self.connection.commit()

            raise SuspiciousActivityError(
                "Suspicious activity detected: five transfers within two minutes"
            )

        except SuspiciousActivityError:
            raise
        except Exception:
            self.connection.rollback()
            raise
        finally:
            cursor.close()

    def get_unreviewed_flags(self) -> list[FraudFlag]:
        cursor = self.connection.cursor()

        try:
            cursor.execute("""
                SELECT FlagID, TransactionID, Reason, FlaggedOn, Reviewed
                FROM FraudFlag
                WHERE Reviewed = 0
            """)

            rows = cursor.fetchall()

            return [
                FraudFlag(
                    flag_id=row[0],
                    transaction_id=row[1],
                    reason=row[2],
                    flagged_on=row[3],
                    reviewed=row[4]
                )
                for row in rows
            ]

        finally:
            cursor.close()

    def review_flag(self, flag_id: int) -> bool:
        cursor = self.connection.cursor()

        try:
            cursor.execute("""
                SELECT FlagID, TransactionID, Reason, FlaggedOn, Reviewed
                FROM FraudFlag
                WHERE FlagID = ?
            """, (flag_id,))

            row = cursor.fetchone()

            if row is None:
                return False

            flag = FraudFlag(
                flag_id=row[0],
                transaction_id=row[1],
                reason=row[2],
                flagged_on=row[3],
                reviewed=row[4]
            )

            flag.mark_reviewed()

            cursor.execute("""
                UPDATE FraudFlag
                SET Reviewed = 1
                WHERE FlagID = ?
            """, (flag_id,))

            self.connection.commit()
            return True

        except Exception:
            self.connection.rollback()
            raise
        finally:
            cursor.close()
