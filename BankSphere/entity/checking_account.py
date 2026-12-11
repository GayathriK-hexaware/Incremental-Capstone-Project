from entity.account import Account
from exception.insufficient_balance_error import InsufficientBalanceError
from exception.invalid_transaction_amount_error import InvalidTransactionAmountError


class CheckingAccount(Account):
    def __init__(self, account_id=None, customer_id=None, balance=0.0, opened_date=None, status="Active", overdraft_limit=0.0):
        super().__init__(account_id, customer_id, "Checking", balance, opened_date, status)
        self.overdraft_limit = overdraft_limit

    @property
    def overdraft_limit(self):
        return self._overdraft_limit

    @overdraft_limit.setter
    def overdraft_limit(self, value):
        if value < 0:
            raise ValueError("Overdraft limit cannot be negative")
        self._overdraft_limit = value

    def withdraw(self, amount):
        if amount <= 0:
            raise InvalidTransactionAmountError("Withdrawal amount must be greater than zero")
        if amount > self._balance + self._overdraft_limit:
            raise InsufficientBalanceError("Overdraft limit exceeded")
        self._balance -= amount