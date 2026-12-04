from entity.checking_account import CheckingAccount

account = CheckingAccount(401, 101, 5000.0, "2026-12-01", "Active", 2000.0)

print("Account Type:", account.account_type)
print("Initial Balance:", account.balance)
print("Overdraft Limit:", account.overdraft_limit)

account.withdraw(6000)
print("After Withdrawal:", account.balance)

try:
    account.withdraw(2000)
except ValueError as e:
    print("Error:", e)