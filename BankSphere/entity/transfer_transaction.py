from entity.transaction import Transaction

class TransferTransaction(Transaction):
    def __init__(self, transaction_id=None, account_id=None, amount=0.0, transaction_date=None, related_account=None):
        super().__init__(transaction_id, account_id, "Transfer", amount, transaction_date,related_account)
        self._related_account = related_account

    @property
    def related_account(self):
        return self._related_account

    @related_account.setter
    def related_account(self, value):
        self._related_account = value
        self._related_account_id = value

    def execute(self):
        if self.account_id == self.related_account:
            raise ValueError("Source and destination accounts must be different")

        print("Transfer transaction executed")

    def __str__(self):
        return (
            f"\nTransfer Transaction ID : {self.transaction_id}"
            f"\nSource Account ID       : {self.account_id}"
            f"\nDestination Account ID  : {self.related_account}"
            f"\nAmount                  : {self.amount}"
            f"\nTransaction Date        : {self.transaction_date}"
        )