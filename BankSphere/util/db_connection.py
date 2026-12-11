
import pyodbc
from util.property_util import PropertyUtil
from exception.database_connection_error import DatabaseConnectionError

class DBConnection:
    connection = None
    @staticmethod
    def get_connection():

        try:
            if DBConnection.connection is None:
                connection_string = PropertyUtil.get_property_string()

                DBConnection.connection = pyodbc.connect(
                    connection_string
                )

            return DBConnection.connection

        except pyodbc.Error as error:
            raise DatabaseConnectionError(
                f"Unable to connect to SQL Server: {error}"
            ) from error
