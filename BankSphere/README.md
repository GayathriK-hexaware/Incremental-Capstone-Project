# BankSphere – Banking Management System

## 1. Project Overview

BankSphere is a Python-based Banking Management System developed as an incremental capstone project during Hexaware training.

The application manages banking operations such as customer registration, account management, deposits, withdrawals, fund transfers, card management, fraud detection, and report generation.

The project follows object-oriented programming principles and uses Microsoft SQL Server for persistent data storage.

## 2. Objectives

- Manage customer information and bank accounts.
- Perform deposits, withdrawals, and fund transfers.
- Manage debit cards and card authorization.
- Detect suspicious banking transactions.
- Generate account statements and banking reports.
- Handle business rule violations using custom exceptions.
- Maintain database connectivity and data consistency.

## 3. Technology Stack

| Technology                          | Purpose                        |
| ----------------------------------- | ------------------------------ |
| Python 3.13                         | Application development        |
| Microsoft SQL Server                | Database                       |
| SQL Server Management Studio (SSMS) | Database management            |
| pyodbc                              | Python–SQL Server connectivity |
| unittest                            | Unit and integration testing   |
| Git and GitHub                      | Version control                |

## 4. Project Structure

```text
BankSphere/
│
├── dao/
│   ├── customer_service.py
│   ├── account_service.py
│   ├── transaction_service.py
│   ├── card_service.py
│   ├── fraud_detection_service.py
│   ├── report_generator.py
│   └── database_context.py
│
├── entity/
│
├── exception/
│
├── main/
│   ├── main.py
│   └── domain_demo.py
│
├── util/
│   ├── db_connection.py
│   ├── property_util.py
│   └── config.ini
│
├── database/
│   ├── create_tables.sql
│   ├── insert_sample_data.sql
│   └── schema_validation.sql
│
├── docs/
│   └── BankSphere_ERD.png
│
├── tests/
│   ├── __init__.py
│   ├── test_entities.py
│   ├── test_services.py
│   ├── test_utilities.py
│   ├── test_reports.py
│   └── test_integration.py
│
└── README.md
```

## 5. Database Setup

The project uses Microsoft SQL Server as its database.

### Step 1: Create the database

```sql
CREATE DATABASE BankSphereDB;
GO
```

### Step 2: Create the tables

Execute:

```text
database/create_tables.sql
```

### Step 3: Insert sample data

Execute:

```text
database/insert_sample_data.sql
```

### Step 4: Validate the schema

Execute:

```text
database/schema_validation.sql
```

The database stores customer, account, branch, transaction, card, and fraud flag information.

## 6. Python Environment Setup

### Prerequisites

- Python 3.13
- Microsoft SQL Server
- SQL Server Management Studio
- Microsoft ODBC Driver for SQL Server

### Install dependencies

Install the SQL Server Python connectivity package:

```bash
pip install pyodbc
```

If the project has a `requirements.txt` file, install all dependencies using:

```bash
pip install -r requirements.txt
```

## 7. Database Configuration

The application uses a configuration file to manage database connection details.

Update `util/config.ini` with your SQL Server connection settings.

Do not hard-code database credentials in Python source files.

Keep local credentials out of public GitHub commits.

## 8. Application Execution

Run the application from the BankSphere project root:

```bash
python -m main.main
```

To run the domain demonstration:

```bash
python -m main.domain_demo
```

## 9. Application Features

### Customer Management

- Register customers.
- Retrieve customer information.
- Update customer information.
- Delete customer records.

### Account Management

- Open and retrieve accounts.
- Manage account status.
- Support savings and checking account business rules.

### Transaction Management

- Deposit money.
- Withdraw money.
- Transfer money between accounts.
- Retrieve transaction statements.

### Card Management

- Issue cards.
- Block cards.
- Validate card authorization.
- Check card expiration.

### Fraud Detection

- Identify suspicious transfer activity.
- Generate fraud flags.
- Retrieve unreviewed fraud flags.
- Review fraud flags.

### Reports

- Account statements.
- Monthly transaction volume.
- Top spenders.
- Unreviewed fraud reports.

## 10. Business Rules and Exception Handling

The application uses custom exceptions to handle banking business rule violations.

Examples include:

- Insufficient balance.
- Invalid transaction amount.
- Frozen account transactions.
- Duplicate customer registration.
- Expired cards.
- Missing accounts.
- Suspicious transaction activity.
- Database connection failures.

Suspicious transfer activity is detected when five transfers occur from the same account within two minutes.

## 11. Testing

The project uses Python's built-in `unittest` framework.

Run all unit and integration tests:

```bash
python -m unittest discover -s tests -p "test_*.py" -v
```

### Test Results

| Test Category     | Number of Tests |
| ----------------- | --------------: |
| Entity Tests      |              15 |
| Service Tests     |              14 |
| Utility Tests     |               5 |
| Report Tests      |               7 |
| Integration Tests |               8 |
| **Total**         |          **49** |

**Latest test execution:** 49 tests passed successfully.

Integration tests use a separate `BankSphereTestDB` database to avoid modifying the original development database.

## 12. Project Development – Sprint Summary

| Sprint   | Deliverables                                                                         |
| -------- | ------------------------------------------------------------------------------------ |
| Sprint 1 | Database design, SQL scripts, sample data, and ER diagram                            |
| Sprint 2 | Entity classes and object-oriented business rules                                    |
| Sprint 3 | Interfaces, services, custom exceptions, and report generation                       |
| Sprint 4 | Database connectivity, application execution, validation, testing, and documentation |

## 13. Conclusion

BankSphere demonstrates the implementation of a banking application using Python object-oriented programming and Microsoft SQL Server.

The project brings together database operations, business logic, transaction processing, exception handling, fraud detection, and automated testing in a structured application.
