from entity.customer import Customer
from entity.savings_account import SavingsAccount
from entity.checking_account import CheckingAccount

customer = Customer(101, "Gayathri", "K", "gayathri@gmail.com", "IND101")

savings = SavingsAccount(301, 101, 5000.0, "2026-12-01", "Active", 0.02)
checking = CheckingAccount(401, 101, 8000.0, "2026-12-01", "Active", 2000.0)

customer.open_account(savings)
customer.open_account(checking)

print("Customer:", customer.first_name, customer.last_name)
print("Total Accounts:", len(customer.accounts))

for account in customer.accounts:
    print("Account ID:", account.account_id)
    print("Account Type:", account.account_type)
    print("Balance:", account.balance)