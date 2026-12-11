from datetime import date
from secrets import randbelow
from dao.i_card_service import ICardService
from entity.card import Card
from exception.account_not_found_error import AccountNotFoundError
from exception.card_expired_error import CardExpiredError
from exception.invalid_transaction_amount_error import InvalidTransactionAmountError
from util.db_connection import DBConnection


class CardService(ICardService):

    connection = None

    def __init__(self):
        if CardService.connection is None:
            CardService.connection = DBConnection.get_connection()

    def get_cards_by_account_id(self, account_id: int) -> list[Card]:

        cursor = self.connection.cursor()

        try:
            cursor.execute(
                """
                SELECT CardID, AccountID, CardNumberMasked,
                       ExpiryDate, Status
                FROM Card
                WHERE AccountID = ?
                """,
                (account_id,)
            )

            rows = cursor.fetchall()
            cards = []

            for row in rows:
                card = Card(
                    card_id=row[0],
                    account_id=row[1],
                    card_number_masked=row[2],
                    expiry_date=row[3],
                    status=row[4]
                )
                cards.append(card)

            return cards

        finally:
            cursor.close()

    def issue_card(self, account_id: int) -> Card:

        cursor = self.connection.cursor()

        try:
            cursor.execute(
                """
                SELECT Status
                FROM Account
                WHERE AccountID = ?
                """,
                (account_id,)
            )

            account = cursor.fetchone()

            if account is None:
                raise AccountNotFoundError(
                    f"Account {account_id} not found."
                )

            if account[0] in ("Frozen", "Closed"):
                raise ValueError(
                    "Cannot issue a card for a frozen or closed account."
                )

            last_four = f"{randbelow(10000):04d}"
            masked_number = f"** ** {last_four}"

            # Assumption: newly issued cards have a 3-year validity.
            expiry_date = date.today().replace(
                year=date.today().year + 3
            )

            cursor.execute(
                """
                INSERT INTO Card
                (AccountID, CardNumberMasked, ExpiryDate, Status)
                OUTPUT INSERTED.CardID
                VALUES (?, ?, ?, ?)
                """,
                (account_id, masked_number, expiry_date, "Active")
            )

            card_id = cursor.fetchone()[0]

            self.connection.commit()

            return Card(
                card_id=card_id,
                account_id=account_id,
                card_number_masked=masked_number,
                expiry_date=expiry_date,
                status="Active"
            )

        except Exception:
            self.connection.rollback()
            raise

        finally:
            cursor.close()

    def block_card(self, card_id: int) -> bool:

        cursor = self.connection.cursor()

        try:
            cursor.execute(
                """
                UPDATE Card
                SET Status = 'Blocked'
                WHERE CardID = ?
                """,
                (card_id,)
            )

            updated = cursor.rowcount > 0

            self.connection.commit()

            return updated

        except Exception:
            self.connection.rollback()
            raise

        finally:
            cursor.close()

    def authorize(self, card_id: int, amount) -> bool:

        if amount <= 0:
            raise InvalidTransactionAmountError(
                "Transaction amount must be greater than zero."
            )

        cursor = self.connection.cursor()

        try:
            cursor.execute(
                """
                SELECT CardID, AccountID, CardNumberMasked,
                       ExpiryDate, Status
                FROM Card
                WHERE CardID = ?
                """,
                (card_id,)
            )

            row = cursor.fetchone()

            if row is None:
                raise ValueError(
                    f"Card {card_id} not found."
                )

            card = Card(
                card_id=row[0],
                account_id=row[1],
                card_number_masked=row[2],
                expiry_date=row[3],
                status=row[4]
            )

            if card.status == "Blocked":
                return False

            if card.is_expired():
                raise CardExpiredError(
                    "This card has expired."
                )

            return True

        finally:
            cursor.close()
