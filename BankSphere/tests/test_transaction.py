from entity.transaction import Transaction

transaction = Transaction(501, 201, "Deposit", 2000.0, "2026-12-04", None)

print("Transaction ID:", transaction.transaction_id)
print("Account ID:", transaction.account_id)
print("Transaction Type:", transaction.transaction_type)
print("Amount:", transaction.amount)
print("Transaction Date:", transaction.transaction_date)

transaction.execute()
transaction.reverse()

try:
    transaction.amount = -500
except ValueError as e:
    print("Error:", e)