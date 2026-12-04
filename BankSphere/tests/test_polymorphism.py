from entity.savings_account import SavingsAccount
from entity.checking_account import CheckingAccount

accounts = [
    SavingsAccount(301, 101, 5000.0, "2026-12-01", "Active", 0.02),
    CheckingAccount(401, 101, 5000.0, "2026-12-01", "Active", 2000.0)
]

for account in accounts:
    print("\nAccount Type:", account.account_type)

    try:
        account.withdraw(5500)
        print("Withdrawal Successful")
        print("Remaining Balance:", account.balance)
    except ValueError as e:
        print("Error:", e)