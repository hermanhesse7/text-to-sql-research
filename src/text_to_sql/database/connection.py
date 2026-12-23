
import os

import oracledb

from dotenv import load_dotenv

load_dotenv()

def _get_connection(
    user_variable: str,
    password_variable: str,
    dsn_variable: str,
) -> oracledb.Connection:
    """Create an Oracle connection using the specified environment variables."""

    required_variables = (
        user_variable,
        password_variable,
        dsn_variable,
    )

    missing = [
        variable
        for variable in required_variables
        if not os.getenv(variable)
    ]

    if missing:
        raise RuntimeError(
            f"Missing environment variables: {', '.join(missing)}"
        )

    return oracledb.connect(
        user=os.environ[user_variable],
        password=os.environ[password_variable],
        dsn=os.environ[dsn_variable],
    )


def get_oracle_connection() -> oracledb.Connection:
    """Create a connection for schema introspection."""

    return _get_connection(
        "ORACLE_USER",
        "ORACLE_PASSWORD",
        "ORACLE_DSN",
    )


def get_readonly_connection() -> oracledb.Connection:
    """Create a restricted connection for SQL execution."""

    connection = _get_connection(
        "ORACLE_READONLY_USER",
        "ORACLE_READONLY_PASSWORD",
        "ORACLE_READONLY_DSN",
    )

    try:
        with connection.cursor() as cursor:
            cursor.execute(
                "ALTER SESSION SET CURRENT_SCHEMA = TEXT2SQL"
            )
        return connection

    except Exception:
        connection.close()
        raise
