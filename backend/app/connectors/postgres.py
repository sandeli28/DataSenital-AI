from typing import Any
from app.connectors.base import BaseConnector


class PostgresConnector(BaseConnector):
    def __init__(self, host: str, port: int, db_name: str, username: str, secret: str):
        self.host = host
        self.port = port
        self.db_name = db_name
        self.username = username
        self.secret = secret

    def test_connection(self) -> dict[str, Any]:
        try:
            import psycopg
            with psycopg.connect(
                host=self.host, port=self.port, dbname=self.db_name,
                user=self.username, password=self.secret,
                connect_timeout=3
            ) as connection:
                with connection.cursor() as cursor:
                    cursor.execute("SELECT 1")
                    cursor.fetchone()
            return {"status": "CONNECTED", "safe_metadata": {"host": self.host, "database": self.db_name}}
        except Exception as exc:
            return {"status": "FAILED", "safe_metadata": {"error_type": type(exc).__name__}}
