from entity.savings_account import SavingsAccount

account = SavingsAccount(301, 101, 5000.0, "2026-12-01", "Active", 0.02)

print("Account Type:", account.account_type)
print("Initial Balance:", account.balance)
print("Interest Rate:", account.interest_rate)

interest = account.apply_monthly_interest()

print("Interest Added:", interest)
print("Updated Balance:", account.balance)

try:
    account.interest_rate = 1.5
except ValueError as e:
    print("Error:", e)