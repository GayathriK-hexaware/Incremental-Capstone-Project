from entity.customer import Customer
from entity.savings_account import SavingsAccount
from entity.checking_account import CheckingAccount
from datetime import date
from entity.transaction import Transaction
from entity.transfer_transaction import TransferTransaction
from entity.card import Card
from entity.branch import Branch
from entity.fraud_flag import FraudFlag

customer = Customer(101, "Gayathri", "K", "gayathri@gmail.com", "IND101")

savings = SavingsAccount(301, 101, 5000.0, "2026-12-01", "Active", 0.02)
checking = CheckingAccount(401, 101, 8000.0, "2026-12-01", "Active", 2000.0)

customer.open_account(savings)
customer.open_account(checking)

print("CUSTOMER DETAILS")
print("Name:", customer.first_name, customer.last_name)

print("\nACCOUNT DETAILS")

for account in customer.accounts:
    print("\nAccount ID:", account.account_id)
    print("Account Type:", account.account_type)
    print("Balance:", account.balance)

print("\nPOLYMORPHISM")

for account in customer.accounts:
    try:
        account.withdraw(5500)
        print(account.account_type, "Remaining Balance:", account.balance)
    except ValueError as e:
        print(account.account_type, "Error:", e)

print("\nSAVINGS INTEREST")

interest = savings.apply_monthly_interest()
print("Interest Added:", interest)
print("Updated Savings Balance:", savings.balance)
print("\nTRANSACTION DETAILS")

transaction = Transaction(501, 301, "Deposit", 2000.0, "2026-12-04", None)

print("Transaction ID:", transaction.transaction_id)
print("Type:", transaction.transaction_type)
print("Amount:", transaction.amount)
transaction.execute()

print("\nTRANSFER DETAILS")

transfer = TransferTransaction(601, 301, 1000.0, "2026-12-04", 401)

print("Source Account:", transfer.account_id)
print("Destination Account:", transfer.related_account)
transfer.execute()

print("\nCARD DETAILS")

card = Card(701, 301, "XXXX-XXXX-1234", date(2027, 12, 31), "Active")

print("Card Number:", card.card_number_masked)
print("Expired:", card.is_expired())
print("Can Authorize:", card.can_authorize())

card.block()
print("Can Authorize After Blocking:", card.can_authorize())

print("\nBRANCH DETAILS")

branch = Branch(801, "Chennai Main Branch", "Chennai")

print("Branch Name:", branch.branch_name)
print("City:", branch.city)

print("\nFRAUD FLAG DETAILS")

flag = FraudFlag(901, 501, "Multiple rapid transfers", "2026-12-04", False)

print("Reason:", flag.reason)
print("Reviewed:", flag.reviewed)

flag.mark_reviewed()
print("Reviewed After Action:", flag.reviewed)