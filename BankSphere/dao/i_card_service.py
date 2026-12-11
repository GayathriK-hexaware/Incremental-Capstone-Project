from abc import ABC, abstractmethod


class ICardService(ABC):

    @abstractmethod
    def get_cards_by_account_id(self, account_id):
        pass

    @abstractmethod
    def issue_card(self, account_id):
        pass

    @abstractmethod
    def block_card(self, card_id):
        pass

    @abstractmethod
    def authorize(self, card_id, amount):
        pass


