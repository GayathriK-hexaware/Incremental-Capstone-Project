
from abc import ABC, abstractmethod

class IAccountService(ABC):

    @abstractmethod
    def get_account_by_id(self, account_id):
        pass

    @abstractmethod
    def get_accounts_by_customer_id(self, customer_id):
        pass

    @abstractmethod
    def open_account(self, account_data):
        pass

    @abstractmethod
    def update_account(self, account_data):
        pass

    @abstractmethod
    def close_account(self, account_id):
        pass


