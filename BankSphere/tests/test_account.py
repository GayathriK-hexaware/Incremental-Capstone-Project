from entity.account import Account
from entity.checking_account import CheckingAccount

try:
    account = Account()
except TypeError as e:
    print("Error:", e)

savings = CheckingAccount(301, 101, 5000.0, "2026-12-01", "Active", 0.02)

savings.deposit(1000)
print("After Deposit:", savings.balance)

savings.withdraw(2000)
print("After Withdrawal:", savings.balance)