from exception.invalid_transaction_amount_error import InvalidTransactionAmountError


class Transaction:
    def __init__(self, transaction_id=None, account_id=None, transaction_type=None, amount=0.0, transaction_date=None, related_account_id=None):
        self._transaction_id = transaction_id
        self._account_id = account_id
        self._transaction_type = transaction_type
        self.amount = amount
        self._transaction_date = transaction_date
        self._related_account_id = related_account_id

    @property
    def transaction_id(self):
        return self._transaction_id

    @transaction_id.setter
    def transaction_id(self, value):
        self._transaction_id = value

    @property
    def account_id(self):
        return self._account_id

    @account_id.setter
    def account_id(self, value):
        self._account_id = value

    @property
    def transaction_type(self):
        return self._transaction_type

    @transaction_type.setter
    def transaction_type(self, value):
        self._transaction_type = value

    @property
    def amount(self):
        return self._amount

    @amount.setter
    def amount(self, value):
        if value <= 0:
            raise InvalidTransactionAmountError("Transaction amount must be greater than zero")
        self._amount = value

    @property
    def transaction_date(self):
        return self._transaction_date

    @transaction_date.setter
    def transaction_date(self, value):
        self._transaction_date = value

    @property
    def related_account_id(self):
        return self._related_account_id

    @related_account_id.setter
    def related_account_id(self, value):
        self._related_account_id = value

    def execute(self, account=None):
        if account is not None:
            if self._transaction_type == "Deposit":
                account.deposit(self._amount)
            elif self._transaction_type == "Withdrawal":
                account.withdraw(self._amount)
        print("Transaction executed")

    def reverse(self, account=None):
        if account is not None:
            if self._transaction_type == "Deposit":
                account.withdraw(self._amount)
            elif self._transaction_type == "Withdrawal":
                account.deposit(self._amount)
        print("Transaction reversed")
    def __str__(self):
        return (
            f"\nTransaction ID   : {self.transaction_id}"
            f"\nAccount ID       : {self.account_id}"
            f"\nType             : {self.transaction_type}"
            f"\nAmount           : {self.amount}"
            f"\nTransaction Date : {self.transaction_date}"
            f"\nRelated Account  : {self.related_account_id}"
        )