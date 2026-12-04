from entity.transfer_transaction import TransferTransaction

transfer = TransferTransaction(601, 201, 1500.0, "2026-12-04", 202)

print("Transaction Type:", transfer.transaction_type)
print("Source Account:", transfer.account_id)
print("Destination Account:", transfer.related_account)
print("Amount:", transfer.amount)

transfer.execute()

try:
    invalid_transfer = TransferTransaction(602, 201, 1000.0, "2026-12-04", 201)
    invalid_transfer.execute()
except ValueError as e:
    print("Error:", e)