
from dao.i_customer_service import ICustomerService
from util.db_connection import DBConnection
from exception.duplicate_customer_error import DuplicateCustomerError

class CustomerService(ICustomerService):

    connection = None

    def __init__(self) -> None:
        CustomerService.connection = DBConnection.get_connection()

    def get_customer_by_id(self, customer_id: int):
        cursor = self.connection.cursor()

        cursor.execute(
            "SELECT * FROM Customer WHERE CustomerID = ?",
            (customer_id,)
        )

        row = cursor.fetchone()

        if row is None:
            return None

        columns = [column[0] for column in cursor.description]
        return dict(zip(columns, row))

    def get_customer_by_national_id(self, national_id: str):
        cursor = self.connection.cursor()

        cursor.execute(
            "SELECT * FROM Customer WHERE NationalID = ?",
            (national_id,)
        )

        row = cursor.fetchone()

        if row is None:
            return None

        columns = [column[0] for column in cursor.description]
        return dict(zip(columns, row))

    def register_customer(self, customer_data):
        cursor = self.connection.cursor()

        cursor.execute(
            """
            SELECT CustomerID
            FROM Customer
            WHERE NationalID = ? OR Email = ?
            """,
            (customer_data.national_id, customer_data.email)
        )

        if cursor.fetchone() is not None:
            raise DuplicateCustomerError(
                "Customer with this NationalID or Email already exists"
            )

        cursor.execute(
            """
            INSERT INTO Customer (FirstName, LastName, Email, NationalID)
            OUTPUT INSERTED.CustomerID
            VALUES (?, ?, ?, ?)
            """,
            (
                customer_data.first_name,
                customer_data.last_name,
                customer_data.email,
                customer_data.national_id
            )
        )

        customer_id = cursor.fetchone()[0]
        self.connection.commit()

        return customer_id

    def update_customer(self, customer_data) -> bool:
        cursor = self.connection.cursor()

        cursor.execute(
            """
            SELECT CustomerID
            FROM Customer
            WHERE (NationalID = ? OR Email = ?)
              AND CustomerID != ?
            """,
            (
                customer_data.national_id,
                customer_data.email,
                customer_data.customer_id
            )
        )

        if cursor.fetchone() is not None:
            raise DuplicateCustomerError(
                "Another customer already has this NationalID or Email"
            )

        cursor.execute(
            """
            UPDATE Customer
            SET FirstName = ?,
                LastName = ?,
                Email = ?,
                NationalID = ?
            WHERE CustomerID = ?
            """,
            (
                customer_data.first_name,
                customer_data.last_name,
                customer_data.email,
                customer_data.national_id,
                customer_data.customer_id
            )
        )

        self.connection.commit()
        return cursor.rowcount > 0

    def delete_customer(self, customer_id: int) -> bool:
        cursor = self.connection.cursor()

        cursor.execute(
            "DELETE FROM Customer WHERE CustomerID = ?",
            (customer_id,)
        )

        self.connection.commit()
        return cursor.rowcount > 0