from datetime import date
from entity.card import Card

card = Card(701, 201, "XXXX-XXXX-1234", date(2027, 12, 31), "Active")

print("Card ID:", card.card_id)
print("Account ID:", card.account_id)
print("Masked Card Number:", card.card_number_masked)
print("Status:", card.status)
print("Is Expired:", card.is_expired())

card.block()
print("Status after blocking:", card.status)

expired_card = Card(702, 201, "XXXX-XXXX-5678", date(2025, 12, 31), "Active")
print("Expired Card:", expired_card.is_expired())