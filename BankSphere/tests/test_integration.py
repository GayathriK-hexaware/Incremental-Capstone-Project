
import unittest
from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from uuid import uuid4

from dao.customer_service import CustomerService
from dao.account_service import AccountService
from dao.transaction_service import TransactionService
from dao.card_service import CardService
from dao.fraud_detection_service import FraudDetectionService
from dao.report_generator import ReportGenerator

from entity.customer import Customer

from exception.suspicious_activity_error import SuspiciousActivityError
from util.db_connection import DBConnection


class TestBankSphereIntegration(unittest.TestCase):

    @classmethod
    def setUpClass(cls):

        # Connect to the test database.
        if DBConnection.connection is not None:
            DBConnection.connection.close()
            DBConnection.connection = None

        cls.connection = DBConnection.get_connection()

        cursor = cls.connection.cursor()
        cursor.execute("SELECT DB_NAME()")
        database_name = cursor.fetchone()[0]
        cursor.close()

        if database_name != "BankSphereTestDB":
            raise RuntimeError(
                f"Expected BankSphereTestDB, connected to {database_name}"
            )

        # Initialize services.
        cls.customer_service = CustomerService()
        cls.account_service = AccountService()
        cls.transaction_service = TransactionService()
        cls.card_service = CardService()
        cls.fraud_service = FraudDetectionService()

        # Create a unique customer for this test run.
        unique_id = uuid4().hex[:10]

        customer = Customer(
            first_name="Integration",
            last_name="Test",
            email=f"integration_{unique_id}@example.com",
            national_id=f"INT{unique_id}"
        )

        cls.customer_id = (
            cls.customer_service.register_customer(customer)
        )

        # Create the source account.
        source_account = SimpleNamespace(
            customer_id=cls.customer_id,
            account_type="Savings",
            balance=Decimal("10000.00"),
            opened_date=date.today(),
            status="Active"
        )

        cls.account_id = cls.account_service.open_account(
            source_account
        )

        # Create a second account for transfer testing.
        destination_account = SimpleNamespace(
            customer_id=cls.customer_id,
            account_type="Savings",
            balance=Decimal("5000.00"),
            opened_date=date.today(),
            status="Active"
        )

        cls.destination_account_id = (
            cls.account_service.open_account(destination_account)
        )

    def test_customer_registration_and_retrieval(self):

        customer = self.customer_service.get_customer_by_id(
            self.customer_id
        )

        self.assertIsNotNone(customer)
        self.assertEqual(
            customer["CustomerID"],
            self.customer_id
        )

    def test_account_creation_and_retrieval(self):

        account = self.account_service.get_account_by_id(
            self.account_id
        )

        self.assertIsNotNone(account)
        self.assertEqual(
            account["AccountID"],
            self.account_id
        )
        self.assertEqual(
            account["CustomerID"],
            self.customer_id
        )

    def test_deposit_and_withdraw(self):

        account = self.account_service.get_account_by_id(
            self.account_id
        )

        initial_balance = Decimal(str(account["Balance"]))

        self.transaction_service.deposit(
            self.account_id,
            Decimal("500.00")
        )

        account = self.account_service.get_account_by_id(
            self.account_id
        )

        self.assertEqual(
            Decimal(str(account["Balance"])),
            initial_balance + Decimal("500.00")
        )

        self.transaction_service.withdraw(
            self.account_id,
            Decimal("200.00")
        )

        account = self.account_service.get_account_by_id(
            self.account_id
        )

        self.assertEqual(
            Decimal(str(account["Balance"])),
            initial_balance + Decimal("300.00")
        )

    def test_transfer_between_accounts(self):

        source = self.account_service.get_account_by_id(
            self.account_id
        )

        destination = self.account_service.get_account_by_id(
            self.destination_account_id
        )

        source_balance = Decimal(str(source["Balance"]))
        destination_balance = Decimal(str(destination["Balance"]))

        amount = Decimal("250.00")

        transaction = self.transaction_service.transfer(
            self.account_id,
            self.destination_account_id,
            amount
        )

        self.assertIsNotNone(transaction)
        self.assertEqual(
            transaction.related_account,
            self.destination_account_id
        )

        updated_source = self.account_service.get_account_by_id(
            self.account_id
        )

        updated_destination = self.account_service.get_account_by_id(
            self.destination_account_id
        )

        self.assertEqual(
            Decimal(str(updated_source["Balance"])),
            source_balance - amount
        )

        self.assertEqual(
            Decimal(str(updated_destination["Balance"])),
            destination_balance + amount
        )

    def test_transaction_statement(self):

        transactions = self.transaction_service.get_statement(
            self.account_id,
            date.min,
            date.max
        )

        self.assertIsInstance(transactions, list)
        self.assertGreaterEqual(len(transactions), 1)

    def test_card_issue_and_block(self):

        card = self.card_service.issue_card(self.account_id)

        self.assertIsNotNone(card)
        self.assertEqual(card.account_id, self.account_id)

        blocked = self.card_service.block_card(card.card_id)

        self.assertTrue(blocked)

        authorized = self.card_service.authorize(
            card.card_id,
            Decimal("100.00")
        )

        self.assertFalse(authorized)

    def test_fraud_detection_and_review(self):

        # Generate five transfers within the two-minute window.
        transactions = []

        for _ in range(5):
            transaction = self.transaction_service.transfer(
                self.account_id,
                self.destination_account_id,
                Decimal("10.00")
            )
            transactions.append(transaction)

        last_transaction = transactions[-1]

        # The fifth transfer should trigger suspicious activity.
        with self.assertRaises(SuspiciousActivityError):
            self.fraud_service.evaluate(
                last_transaction.transaction_id
            )

        # Retrieve the unreviewed fraud flag for this transaction.
        flags = self.fraud_service.get_unreviewed_flags()

        matching_flags = [
            flag for flag in flags
            if flag.transaction_id == last_transaction.transaction_id
        ]

        self.assertEqual(len(matching_flags), 1)

        flag = matching_flags[0]

        # Review the fraud flag.
        result = self.fraud_service.review_flag(flag.flag_id)

        self.assertTrue(result)

        # Confirm that the reviewed flag is no longer unreviewed.
        remaining_flags = self.fraud_service.get_unreviewed_flags()

        remaining_ids = [
            item.flag_id for item in remaining_flags
        ]

        self.assertNotIn(flag.flag_id, remaining_ids)

    def test_report_generator(self):

        statement = ReportGenerator.get_statement(
            self.account_id,
            date.min,
            date.max
        )

        self.assertIsInstance(statement, list)

        monthly_volume = (
            ReportGenerator.get_monthly_transaction_volume()
        )

        self.assertIsInstance(monthly_volume, list)

        fraud_report = (
            ReportGenerator.generate_unreviewed_fraud_report()
        )

        self.assertIsInstance(fraud_report, list)


if __name__ == "__main__":
    unittest.main()
