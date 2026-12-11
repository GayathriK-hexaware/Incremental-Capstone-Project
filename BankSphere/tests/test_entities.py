import unittest
from datetime import date, timedelta

from entity.customer import Customer
from entity.account import Account
from entity.savings_account import SavingsAccount
from entity.checking_account import CheckingAccount
from entity.card import Card
from entity.fraud_flag import FraudFlag
from entity.transaction import Transaction
from entity.transfer_transaction import TransferTransaction
from exception.insufficient_balance_error import InsufficientBalanceError

class TestEntities(unittest.TestCase):

    def test_customer_creation_and_open_account(self):
        customer = Customer(
            customer_id=1,
            first_name="Arun",
            last_name="Kumar",
            email="arun@gmail.com",
            national_id="NID101"
        )

        account = SavingsAccount(
            account_id=101,
            customer_id=1,
            balance=5000,
            interest_rate=0.05
        )

        customer.open_account(account)

        self.assertEqual(customer.customer_id, 1)
        self.assertEqual(len(customer.accounts), 1)
        self.assertEqual(customer.accounts[0].account_id, 101)

    def test_account_rejects_negative_balance(self):
        with self.assertRaises(ValueError):
            SavingsAccount(balance=-100)

    def test_savings_account_withdrawal(self):
        account = SavingsAccount(balance=5000)

        account.withdraw(1000)

        self.assertEqual(account.balance, 4000)

    def test_savings_account_withdrawal_exceeding_balance(self):
        account = SavingsAccount(balance=500)

        with self.assertRaises(InsufficientBalanceError):
            account.withdraw(1000)

        self.assertEqual(account.balance, 500)

    def test_monthly_interest(self):
        account = SavingsAccount(
            balance=10000,
            interest_rate=0.05
        )

        account.apply_monthly_interest()

        self.assertGreater(account.balance, 10000)

    def test_interest_rate_boundaries(self):
        account = SavingsAccount(balance=1000)

        account.interest_rate = 0
        self.assertEqual(account.interest_rate, 0)

        account.interest_rate = 1
        self.assertEqual(account.interest_rate, 1)

        with self.assertRaises(ValueError):
            account.interest_rate = -0.01

        with self.assertRaises(ValueError):
            account.interest_rate = 1.01

    def test_checking_account_within_overdraft_limit(self):
        account = CheckingAccount(
            balance=1000,
            overdraft_limit=500
        )

        account.withdraw(1200)

        self.assertEqual(account.balance, -200)

    def test_checking_account_exceeding_overdraft_limit(self):
        account = CheckingAccount(
            balance=1000,
            overdraft_limit=500
        )

        with self.assertRaises(InsufficientBalanceError):
            account.withdraw(1600)

        self.assertEqual(account.balance, 1000)
    def test_checking_account_rejects_negative_overdraft(self):
        with self.assertRaises(ValueError):
            CheckingAccount(overdraft_limit=-100)

    def test_card_expiration(self):
        expired_card = Card(
            expiry_date=date.today() - timedelta(days=1)
        )

        self.assertTrue(expired_card.is_expired())
        self.assertFalse(expired_card.can_authorize())

    def test_active_card_authorization(self):
        card = Card(
            expiry_date=date.today() + timedelta(days=30)
        )

        self.assertTrue(card.can_authorize())

    def test_block_card(self):
        card = Card(
            expiry_date=date.today() + timedelta(days=30)
        )

        card.block()

        self.assertEqual(card.status, "Blocked")
        self.assertFalse(card.can_authorize())

    def test_fraud_flag_review(self):
        flag = FraudFlag(
            flag_id=1,
            transaction_id=101,
            reason="Multiple rapid transfers"
        )

        flag.mark_reviewed()

        self.assertTrue(flag.reviewed)

    def test_transaction_creation(self):
        transaction = Transaction(
            transaction_id=1,
            account_id=101,
            transaction_type="Deposit",
            amount=500
        )

        self.assertEqual(transaction.amount, 500)
        self.assertEqual(transaction.transaction_type, "Deposit")

    def test_transfer_transaction_creation(self):
        transaction = TransferTransaction(
            transaction_id=2,
            account_id=101,
            amount=300,
            related_account=202
        )

        self.assertEqual(transaction.account_id, 101)
        self.assertEqual(transaction.related_account, 202)


if __name__ == "__main__":
    unittest.main()