import os

import oracledb


def get_oracle_connection() -> oracledb.Connection:
    """Create a connection to the Oracle database."""

    required_variables = (
        "ORACLE_USER",
        "ORACLE_PASSWORD",
        "ORACLE_DSN",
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
        user=os.environ["ORACLE_USER"],
        password=os.environ["ORACLE_PASSWORD"],
        dsn=os.environ["ORACLE_DSN"],
    )