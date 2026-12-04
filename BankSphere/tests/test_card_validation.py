from datetime import date, timedelta
from entity.card import Card

active_card = Card(701, 201, "XXXX-XXXX-1234", date.today() + timedelta(days=30), "Active")
print("Active Card:", active_card.can_authorize())

active_card.block()
print("Blocked Card:", active_card.can_authorize())

expired_card = Card(702, 201, "XXXX-XXXX-5678", date.today() - timedelta(days=1), "Active")
print("Expired Card:", expired_card.can_authorize())