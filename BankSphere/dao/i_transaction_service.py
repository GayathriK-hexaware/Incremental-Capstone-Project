
from abc import ABC, abstractmethod


class ITransactionService(ABC):

    @abstractmethod
    def deposit(self, account_id, amount):
        pass

    @abstractmethod
    def withdraw(self, account_id, amount):
        pass

    @abstractmethod
    def transfer(self, from_account_id, to_account_id, amount):
        pass

    @abstractmethod
    def get_statement(self, account_id, from_date, to_date):
        pass


