import unittest
from unittest.mock import Mock, patch
from datetime import datetime, timedelta, date

from dao.customer_service import CustomerService
from dao.account_service import AccountService
from dao.transaction_service import TransactionService
from dao.card_service import CardService
from dao.fraud_detection_service import FraudDetectionService

from entity.customer import Customer

from exception.duplicate_customer_error import DuplicateCustomerError
from exception.invalid_transaction_amount_error import InvalidTransactionAmountError
from exception.insufficient_balance_error import InsufficientBalanceError
from exception.account_frozen_error import AccountFrozenError
from exception.account_not_found_error import AccountNotFoundError
from exception.card_expired_error import CardExpiredError
from exception.suspicious_activity_error import SuspiciousActivityError


class TestServices(unittest.TestCase):

    def setUp(self):
        self.connection = Mock()
        self.cursor = Mock()
        self.connection.cursor.return_value = self.cursor

    @patch("dao.customer_service.DBConnection.get_connection")
    def test_duplicate_customer(self, mock_connection):
        mock_connection.return_value = self.connection
        self.cursor.fetchone.return_value = (1,)

        service = CustomerService()

        customer = Customer(
            first_name="Arun",
            last_name="Kumar",
            email="arun@gmail.com",
            national_id="NID101"
        )

        with self.assertRaises(DuplicateCustomerError):
            service.register_customer(customer)

    @patch("dao.account_service.DBConnection.get_connection")
    def test_account_not_found(self, mock_connection):
        mock_connection.return_value = self.connection
        self.cursor.fetchone.return_value = None

        service = AccountService()

        result = service.get_account_by_id(99999)

        self.assertIsNone(result)

    @patch("dao.transaction_service.DBConnection.get_connection")
    def test_zero_and_negative_transaction_amounts(self, mock_connection):
        mock_connection.return_value = self.connection
        TransactionService.connection = None

        service = TransactionService()

        for amount in [0, -100]:
            with self.subTest(amount=amount):
                with self.assertRaises(InvalidTransactionAmountError):
                    service.deposit(101, amount)

                with self.assertRaises(InvalidTransactionAmountError):
                    service.withdraw(101, amount)

    @patch("dao.transaction_service.DBConnection.get_connection")
    def test_withdrawal_exceeding_balance(self, mock_connection):
        mock_connection.return_value = self.connection
        TransactionService.connection = None

        self.cursor.fetchone.return_value = (1000, "Active", "Savings")

        service = TransactionService()

        with self.assertRaises(InsufficientBalanceError):
            service.withdraw(101, 1500)

        self.connection.rollback.assert_called()

    @patch("dao.transaction_service.DBConnection.get_connection")
    def test_frozen_account_transaction(self, mock_connection):
        mock_connection.return_value = self.connection
        TransactionService.connection = None

        self.cursor.fetchone.return_value = (1000, "Frozen", "Savings")

        service = TransactionService()

        with self.assertRaises(AccountFrozenError):
            service.deposit(101, 500)

        self.connection.rollback.assert_called()

    @patch("dao.transaction_service.DBConnection.get_connection")
    def test_missing_account_transaction(self, mock_connection):
        mock_connection.return_value = self.connection
        TransactionService.connection = None

        self.cursor.fetchone.return_value = None

        service = TransactionService()

        with self.assertRaises(AccountNotFoundError):
            service.deposit(99999, 500)

    @patch("dao.transaction_service.DBConnection.get_connection")
    def test_transfer_to_same_account(self, mock_connection):
        mock_connection.return_value = self.connection
        TransactionService.connection = None

        service = TransactionService()

        with self.assertRaises(ValueError):
            service.transfer(101, 101, 100)

    @patch("dao.card_service.DBConnection.get_connection")
    def test_expired_card_authorization(self, mock_connection):
        mock_connection.return_value = self.connection

        CardService.connection = None
        self.cursor.fetchone.return_value = (
            1,
            101,
            "** ** 1234",
            date.today() - timedelta(days=1),
            "Active"
        )

        service = CardService()

        with self.assertRaises(CardExpiredError):
            service.authorize(1, 500)

    @patch("dao.card_service.DBConnection.get_connection")
    def test_blocked_card_authorization(self, mock_connection):
        mock_connection.return_value = self.connection

        CardService.connection = None
        self.cursor.fetchone.return_value = (
            1,
            101,
            "** ** 1234",
            date.today() + timedelta(days=30),
            "Blocked"
        )

        service = CardService()

        self.assertFalse(service.authorize(1, 500))

    @patch("dao.card_service.DBConnection.get_connection")
    def test_card_rejects_invalid_amount(self, mock_connection):
        mock_connection.return_value = self.connection
        CardService.connection = None

        service = CardService()

        with self.assertRaises(InvalidTransactionAmountError):
            service.authorize(1, 0)

    @patch("dao.fraud_detection_service.DBConnection.get_connection")
    def test_fraud_detection_for_non_transfer(self, mock_connection):
        mock_connection.return_value = self.connection
        FraudDetectionService.connection = None

        self.cursor.fetchone.return_value = (
            101,
            "Deposit",
            datetime.now()
        )

        service = FraudDetectionService()

        self.assertFalse(service.evaluate(1))

    @patch("dao.fraud_detection_service.DBConnection.get_connection")
    def test_fraud_detection_for_rapid_transfers(self, mock_connection):
        mock_connection.return_value = self.connection
        FraudDetectionService.connection = None

        self.cursor.fetchone.side_effect = [
            (101, "Transfer", datetime.now()),
            (5,),
            None
        ]

        service = FraudDetectionService()

        with self.assertRaises(SuspiciousActivityError):
            service.evaluate(1)

        self.connection.commit.assert_called()

    @patch("dao.fraud_detection_service.DBConnection.get_connection")
    def test_review_fraud_flag(self, mock_connection):
        mock_connection.return_value = self.connection
        FraudDetectionService.connection = None

        self.cursor.fetchone.return_value = (
            1,
            101,
            "Rapid transfers",
            datetime.now(),
            False
        )

        service = FraudDetectionService()

        result = service.review_flag(1)

        self.assertTrue(result)
        self.connection.commit.assert_called()

    @patch("dao.fraud_detection_service.DBConnection.get_connection")
    def test_review_missing_fraud_flag(self, mock_connection):
        mock_connection.return_value = self.connection
        FraudDetectionService.connection = None

        self.cursor.fetchone.return_value = None

        service = FraudDetectionService()

        self.assertFalse(service.review_flag(999))


if __name__ == "__main__":
    unittest.main()