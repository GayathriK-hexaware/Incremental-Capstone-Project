
from datetime import datetime, date
from decimal import Decimal

from dao.customer_service import CustomerService
from dao.account_service import AccountService
from dao.transaction_service import TransactionService
from dao.card_service import CardService
from dao.fraud_detection_service import FraudDetectionService
from dao.report_generator import ReportGenerator

from entity.customer import Customer
from entity.savings_account import SavingsAccount
from entity.checking_account import CheckingAccount
from entity.transaction import Transaction
from entity.transfer_transaction import TransferTransaction
from entity.card import Card
from entity.branch import Branch
from entity.fraud_flag import FraudFlag

from dao.database_context import DatabaseContext

from exception.insufficient_balance_error import InsufficientBalanceError
from exception.invalid_transaction_amount_error import InvalidTransactionAmountError
from exception.account_frozen_error import AccountFrozenError
from exception.duplicate_customer_error import DuplicateCustomerError
from exception.card_expired_error import CardExpiredError
from exception.account_not_found_error import AccountNotFoundError
from exception.suspicious_activity_error import SuspiciousActivityError
from exception.database_connection_error import DatabaseConnectionError


class MainModule:

    def __init__(self):
        self.customer_service = CustomerService()
        self.account_service = AccountService()
        self.transaction_service = TransactionService()
        self.card_service = CardService()
        self.fraud_service = FraudDetectionService()

   
    @staticmethod
    def read_int(message):
        while True:
            try:
                value = int(input(message))
                if value <= 0:
                    print("Please enter a positive number.")
                    continue
                return value
            except ValueError:
                print("Invalid input. Enter a valid whole number.")

    @staticmethod
    def read_amount(message):
        while True:
            try:
                value = Decimal(input(message))
                if not value.is_finite() or value <= 0:
                    print("Amount must be a positive number.")
                    continue
                return value
            except Exception:
                print("Invalid amount. Please enter a valid number.")

    @staticmethod
    def read_date(message):
        while True:
            try:
                return datetime.strptime(
                    input(message), "%Y-%m-%d"
                )
            except ValueError:
                print("Invalid date. Use YYYY-MM-DD format.")


    @staticmethod
    def display(result):
        if result is None or result is False:
            print("No record found.")
        elif result is True:
            print("Operation completed successfully.")
        elif isinstance(result, list):
            if not result:
                print("No records found.")
            else:
                for item in result:
                    print(item)
        else:
            print(result)

    # 1. Customer Operations

    def customer_operations(self):
        while True:
            print("\n--- Customer Operations ---")
            print("1. Get customer by ID")
            print("2. Get customer by National ID")
            print("3. Register customer")
            print("4. Update customer")
            print("5. Delete customer")
            print("0. Back")

            choice = input("Enter choice: ")

            if choice == "1":
                customer_id = self.read_int("Customer ID: ")
                self.display(
                    self.customer_service.get_customer_by_id(customer_id)
                )

            elif choice == "2":
                national_id = input("National ID: ")
                self.display(
                    self.customer_service.get_customer_by_national_id(
                        national_id
                    )
                )

            elif choice == "3":
                customer = Customer(
                    first_name=input("First name: "),
                    last_name=input("Last name: "),
                    email=input("Email: "),
                    national_id=input("National ID: ")
                )
                customer_id = self.customer_service.register_customer(
                    customer
                )
                print(f"Customer registered. ID: {customer_id}")

            elif choice == "4":
                customer = Customer(
                    customer_id=self.read_int("Customer ID: "),
                    first_name=input("First name: "),
                    last_name=input("Last name: "),
                    email=input("Email: "),
                    national_id=input("National ID: ")
                )
                self.display(
                    self.customer_service.update_customer(customer)
                )

            elif choice == "5":
                customer_id = self.read_int("Customer ID: ")
                self.display(
                    self.customer_service.delete_customer(customer_id)
                )

            elif choice == "0":
                break

            else:
                print("Invalid choice.")

    # 2. Account Operations

    def account_operations(self):
        while True:
            print("\n--- Account Operations ---")
            print("1. Get account by ID")
            print("2. Get accounts by customer ID")
            print("3. Open account")
            print("4. Update account")
            print("5. Close account")
            print("0. Back")

            choice = input("Enter choice: ")

            if choice == "1":
                account_id = self.read_int("Account ID: ")
                self.display(
                    self.account_service.get_account_by_id(account_id)
                )

            elif choice == "2":
                customer_id = self.read_int("Customer ID: ")
                self.display(
                    self.account_service.get_accounts_by_customer_id(
                        customer_id
                    )
                )

            elif choice == "3":
                customer_id = self.read_int("Customer ID: ")
                account_type = input(
                    "Account type (Savings/Checking): "
                ).strip().lower()

                balance = self.read_amount("Opening balance: ")
                opened_date = self.read_date(
                    "Opening date (YYYY-MM-DD): "
                ).date()

                if account_type == "savings":
                    account = SavingsAccount(
                        customer_id=customer_id,
                        balance=balance,
                        opened_date=opened_date
                    )
                elif account_type == "checking":
                    account = CheckingAccount(
                        customer_id=customer_id,
                        balance=balance,
                        opened_date=opened_date
                    )
                else:
                    print("Invalid account type.")
                    continue

                account_id = self.account_service.open_account(account)
                print(f"Account opened. ID: {account_id}")

            elif choice == "4":
                account_id = self.read_int("Account ID: ")
                customer_id = self.read_int("Customer ID: ")
                account_type = input("Account type: ").strip().lower()
                balance = self.read_amount("Balance: ")
                opened_date = self.read_date(
                    "Opening date (YYYY-MM-DD): "
                ).date()
                status = input("Status: ")

                if account_type == "savings":
                    account = SavingsAccount(
                        account_id=account_id,
                        customer_id=customer_id,
                        balance=balance,
                        opened_date=opened_date,
                        status=status
                    )
                elif account_type == "checking":
                    account = CheckingAccount(
                        account_id=account_id,
                        customer_id=customer_id,
                        balance=balance,
                        opened_date=opened_date,
                        status=status
                    )
                else:
                    print("Invalid account type.")
                    continue

                self.display(
                    self.account_service.update_account(account)
                )

            elif choice == "5":
                account_id = self.read_int("Account ID: ")
                self.display(
                    self.account_service.close_account(account_id)
                )

            elif choice == "0":
                break

            else:
                print("Invalid choice.")

    # 3. Transaction Operations

    def transaction_operations(self):
        while True:
            print("\n--- Transaction Operations ---")
            print("1. Deposit")
            print("2. Withdraw")
            print("3. Transfer")
            print("4. Get statement")
            print("0. Back")

            choice = input("Enter choice: ")

            if choice == "1":
                account_id = self.read_int("Account ID: ")
                amount = self.read_amount("Deposit amount: ")
                self.display(
                    self.transaction_service.deposit(account_id, amount)
                )

            elif choice == "2":
                account_id = self.read_int("Account ID: ")
                amount = self.read_amount("Withdrawal amount: ")
                self.display(
                    self.transaction_service.withdraw(account_id, amount)
                )

            elif choice == "3":
                from_account_id = self.read_int("Source account ID: ")
                to_account_id = self.read_int("Destination account ID: ")
                amount = self.read_amount("Transfer amount: ")

                self.display(
                    self.transaction_service.transfer(
                        from_account_id,
                        to_account_id,
                        amount
                    )
                )

            elif choice == "4":
                account_id = self.read_int("Account ID: ")
                from_date = self.read_date("From date (YYYY-MM-DD): ")
                to_date = self.read_date("To date (YYYY-MM-DD): ")

                self.display(
                    self.transaction_service.get_statement(
                        account_id,
                        from_date,
                        to_date
                    )
                )

            elif choice == "0":
                break

            else:
                print("Invalid choice.")

    # 4. Card Operations

    def card_operations(self):
        while True:
            print("\n--- Card Operations ---")
            print("1. Get cards by account ID")
            print("2. Issue card")
            print("3. Block card")
            print("4. Authorize card")
            print("0. Back")

            choice = input("Enter choice: ")

            if choice == "1":
                account_id = self.read_int("Account ID: ")
                self.display(
                    self.card_service.get_cards_by_account_id(account_id)
                )

            elif choice == "2":
                account_id = self.read_int("Account ID: ")
                self.display(
                    self.card_service.issue_card(account_id)
                )

            elif choice == "3":
                card_id = self.read_int("Card ID: ")
                self.display(
                    self.card_service.block_card(card_id)
                )

            elif choice == "4":
                card_id = self.read_int("Card ID: ")
                amount = self.read_amount("Transaction amount: ")

                result = self.card_service.authorize(card_id, amount)

                if result:
                    print("Card authorized.")
                else:
                    print("Card authorization refused.")

            elif choice == "0":
                break

            else:
                print("Invalid choice.")

    # 5. Fraud Detection Operations


    def fraud_operations(self):
        while True:
            print("\n--- Fraud Detection Operations ---")
            print("1. Evaluate transaction")
            print("2. Get unreviewed flags")
            print("3. Review fraud flag")
            print("0. Back")

            choice = input("Enter choice: ").strip()

            try:
                if choice == "1":
                    transaction_id = self.read_int("Transaction ID: ")

                    result = self.fraud_service.evaluate(transaction_id)

                    if result:
                        print("Suspicious activity detected!")
                    else:
                        print("Transaction evaluated successfully.")
                        print("No suspicious activity detected.")

                elif choice == "2":
                    flags = self.fraud_service.get_unreviewed_flags()

                    if flags:
                        self.display(flags)
                    else:
                        print("No unreviewed fraud flags found.")

                elif choice == "3":
                    flag_id = self.read_int("Flag ID: ")

                    result = self.fraud_service.review_flag(flag_id)

                    if result:
                        print("Fraud flag reviewed successfully.")
                    else:
                        print("Unable to review the fraud flag.")

                elif choice == "0":
                    break

                else:
                    print("Invalid choice.")

            except Exception as error:
                print(f"Operation failed: {error}")

    # 6. DatabaseContext Operations

    def database_context_menu(self):

        while True:
            print("\n========== DATABASE CONTEXT OPERATIONS ==========")
            print("1. View Database Connection Details")
            print("2. View Table Record Counts")
            print("3. View Recent Transactions")
            print("0. Back to Main Menu")

            choice = input("Enter your choice: ").strip()

            try:
                if choice == "1":
                    result = DatabaseContext.get_database_info()
                    self.display(result)

                elif choice == "2":
                    result = DatabaseContext.get_table_counts()
                    self.display(result)

                elif choice == "3":
                    result = DatabaseContext.get_recent_transactions()
                    self.display(result)

                elif choice == "0":
                    break

                else:
                    print("Invalid choice. Please try again.")

            except Exception as error:
                print(f"Database operation failed: {error}")

    # 7. ReportGenerator Operations

    @staticmethod
    def report_generator_operations():
        print("\n--- Report Generator Operations ---")
        print("1. Monthly transaction volume")
        print("2. Top spending customers")
        print("0. Back")

        choice = input("Enter choice: ")

        if choice == "1":
            MainModule.display(
                ReportGenerator.get_monthly_transaction_volume()
            )

        elif choice == "2":
            limit = MainModule.read_int(
                "Number of top customers: "
            )
            MainModule.display(
                ReportGenerator.generate_top_spenders(limit)
            )

        elif choice == "0":
            return

        else:
            print("Invalid choice.")

    # 8. Domain Operations

    @staticmethod
    def domain_operations():
        while True:
            print("\n--- Domain Operations ---")
            print("1. Customer - Open account")
            print("2. Savings account - Apply monthly interest")
            print("3. Checking account - Withdraw")
            print("4. Account - Deposit")
            print("5. Account - Withdraw")
            print("6. Transaction - Execute")
            print("7. Transaction - Reverse")
            print("8. Transfer transaction - Execute")
            print("9. Card - Block / Check expiry")
            print("10. Fraud flag - Mark reviewed")
            print("11. Branch - Display details")
            print("0. Back")

            choice = input("Enter choice: ")

            if choice == "1":
                customer = Customer(
                    first_name=input("First name: "),
                    last_name=input("Last name: "),
                    email=input("Email: "),
                    national_id=input("National ID: ")
                )

                account = SavingsAccount(
                    customer_id=1,
                    balance=Decimal("1000"),
                    opened_date=date.today()
                )

                customer.open_account(account)
                print("Account added to customer.")
                print("Customer accounts:", customer.accounts)

            elif choice == "2":
                account = SavingsAccount(
                    balance=Decimal("10000"),
                    interest_rate=Decimal("0.05")
                )
                interest = account.apply_monthly_interest()
                print("Interest applied:", interest)
                print("Updated balance:", account.balance)

            elif choice == "3":
                account = CheckingAccount(
                    balance=Decimal("1000"),
                    overdraft_limit=Decimal("500")
                )
                amount = self_amount = Decimal(
                    input("Withdrawal amount: ")
                )
                account.withdraw(amount)
                print("Updated balance:", account.balance)

            elif choice == "4":
                account = SavingsAccount(
                    balance=Decimal("1000")
                )
                amount = Decimal(input("Deposit amount: "))
                account.deposit(amount)
                print("Updated balance:", account.balance)

            elif choice == "5":
                account = SavingsAccount(
                    balance=Decimal("1000")
                )
                amount = Decimal(input("Withdrawal amount: "))
                account.withdraw(amount)
                print("Updated balance:", account.balance)

            elif choice == "6":
                transaction = Transaction(
                    account_id=1,
                    transaction_type="Deposit",
                    amount=Decimal("500"),
                    transaction_date=datetime.now()
                )
                transaction.execute()

            elif choice == "7":
                transaction = Transaction(
                    account_id=1,
                    transaction_type="Withdrawal",
                    amount=Decimal("200"),
                    transaction_date=datetime.now()
                )
                transaction.reverse()

            elif choice == "8":
                transfer = TransferTransaction(
                    account_id=1,
                    amount=Decimal("300"),
                    transaction_date=datetime.now(),
                    related_account=2
                )
                transfer.execute()

            elif choice == "9":
                card = Card(
                    card_id=1,
                    account_id=1,
                    card_number_masked="** ** 1234",
                    expiry_date=date.today(),
                    status="Active"
                )
                print("Is expired:", card.is_expired())
                print("Can authorize:", card.can_authorize())
                card.block()
                print("Card blocked. Status:", card.status)

            elif choice == "10":
                flag = FraudFlag(
                    flag_id=1,
                    transaction_id=1,
                    reason="Sample suspicious transaction",
                    flagged_on=datetime.now(),
                    reviewed=False
                )
                flag.mark_reviewed()
                print("Fraud flag reviewed:", flag.reviewed)

            elif choice == "11":
                branch = Branch(
                    branch_id=1,
                    branch_name="Main Branch",
                    city="Chennai"
                )
                print(
                    branch.branch_id,
                    branch.branch_name,
                    branch.city
                )

            elif choice == "0":
                break

            else:
                print("Invalid choice.")

    # 9. Reports

    @staticmethod
    def reports():
        while True:
            print("\n--- Reports ---")
            print("1. Account statement")
            print("2. Monthly transaction volume")
            print("3. Top spenders")
            print("4. Unreviewed fraud flags")
            print("0. Back")

            choice = input("Enter choice: ")

            if choice == "1":
                account_id = MainModule.read_int("Account ID: ")
                from_date = input("From date (YYYY-MM-DD): ")
                to_date = input("To date (YYYY-MM-DD): ")

                result = ReportGenerator.get_statement(
                    account_id,
                    from_date,
                    to_date
                )
                MainModule.display(result)

            elif choice == "2":
                MainModule.display(
                    ReportGenerator.get_monthly_transaction_volume()
                )

            elif choice == "3":
                limit = MainModule.read_int("Number of top spenders: ")
                MainModule.display(
                    ReportGenerator.generate_top_spenders(limit)
                )

            elif choice == "4":
                MainModule.display(
                    ReportGenerator.generate_unreviewed_fraud_report()
                )

            elif choice == "0":
                break

            else:
                print("Invalid choice.")

    # Main Menu

    def run(self):
        while True:
            print("\n========== BankSphere ==========")
            print("1. Customer Operations")
            print("2. Account Operations")
            print("3. Transaction Operations")
            print("4. Card Operations")
            print("5. Fraud Detection Operations")
            print("6. Database Context Operations")
            print("7. Report Generator Operations")
            print("8. Domain Operations")
            print("9. Reports")
            print("0. Exit")

            choice = input("Enter your choice: ")

            try:
                if choice == "1":
                    self.customer_operations()

                elif choice == "2":
                    self.account_operations()

                elif choice == "3":
                    self.transaction_operations()

                elif choice == "4":
                    self.card_operations()

                elif choice == "5":
                    self.fraud_operations()

                elif choice == "6":
                    self.database_context_menu()

                elif choice == "7":
                    self.report_generator_operations()

                elif choice == "8":
                    self.domain_operations()

                elif choice == "9":
                    self.reports()

                elif choice == "0":
                    print("Thank you for using BankSphere.")
                    break

                else:
                    print("Invalid choice. Please try again.")

            except (
                InsufficientBalanceError,
                InvalidTransactionAmountError,
                AccountFrozenError,
                DuplicateCustomerError,
                CardExpiredError,
                AccountNotFoundError,
                SuspiciousActivityError,
                DatabaseConnectionError
            ) as error:
                print("BankSphere Error:", error)

            except (ValueError, TypeError) as error:
                print("Invalid input:", error)

            except Exception as error:
                print("Operation failed:", error)


if __name__ == "__main__":
    try:
        application = MainModule()
        application.run()

    except DatabaseConnectionError as error:
        print("Database connection failed:", error)

    except Exception as error:
        print("Unable to start BankSphere:", error)
