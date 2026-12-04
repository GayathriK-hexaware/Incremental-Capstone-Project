from entity.checking_account import CheckingAccount

account = CheckingAccount(401, 101, 5000.0, "2026-12-01", "Active", 2000.0)

print("Initial Balance:", account.balance)
print("Overdraft Limit:", account.overdraft_limit)

account.withdraw(6000)
print("Balance after withdrawal:", account.balance)

try:
    account.withdraw(1001)
except ValueError as e:
    print("Withdrawal Error:", e)

try:
    account.overdraft_limit = -500
except ValueError as e:
    print("Limit Error:", e)

try:
    invalid_account = CheckingAccount(402, 101, 5000.0, "2026-12-01", "Active", -1000)
except ValueError as e:
    print("Constructor Error:", e)