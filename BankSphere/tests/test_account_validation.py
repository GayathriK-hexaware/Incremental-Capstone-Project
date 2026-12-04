from entity.savings_account import SavingsAccount

account = SavingsAccount(301, 101, 5000.0, "2026-12-01", "Active", 0.02)

try:
    account.deposit(-500)
except ValueError as e:
    print("Deposit Error:", e)

try:
    account.withdraw(6000)
except ValueError as e:
    print("Withdrawal Error:", e)

try:
    account.balance = -1000
except ValueError as e:
    print("Balance Error:", e)

try:
    invalid_account = SavingsAccount(302, 101, -500, "2026-12-01", "Active", 0.02)
except ValueError as e:
    print("Constructor Error:", e)