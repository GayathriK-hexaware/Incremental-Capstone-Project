
from abc import ABC, abstractmethod


class IFraudDetectionService(ABC):

    @abstractmethod
    def evaluate(self, transaction_id):
        pass

    @abstractmethod
    def get_unreviewed_flags(self):
        pass

    @abstractmethod
    def review_flag(self, flag_id):
        pass

