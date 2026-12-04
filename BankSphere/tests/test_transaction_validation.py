from entity.transaction import Transaction

transaction = Transaction(501, 201, "Deposit", 2000.0, "2026-12-04", None)

print("Transaction Amount:", transaction.amount)

try:
    transaction.amount = 0
except ValueError as e:
    print("Zero Amount Error:", e)

try:
    transaction.amount = -500
except ValueError as e:
    print("Negative Amount Error:", e)