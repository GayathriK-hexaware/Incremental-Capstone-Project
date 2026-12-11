
import configparser
from pathlib import Path


class PropertyUtil:

    @staticmethod
    def get_property_string() -> str:
        config = configparser.ConfigParser()

        config_path = Path(__file__).with_name("config.ini")
        config.read(config_path)

        driver = config.get("database", "driver")
        server = config.get("database", "server")
        database = config.get("database", "database")
        trusted_connection = config.get("database", "trusted_connection")
        trust_server_certificate = config.get(
            "database", "trust_server_certificate"
        )

        connection_string = (
            f"DRIVER={{{driver}}};"
            f"SERVER={server};"
            f"DATABASE={database};"
            f"Trusted_Connection={trusted_connection};"
            f"TrustServerCertificate={trust_server_certificate};"
        )

        return connection_string
