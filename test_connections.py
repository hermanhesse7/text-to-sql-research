from text_to_sql.database.connection import (
    get_oracle_connection,
    get_readonly_connection,
)


for name, connection_function in [
    ("Schema connection", get_oracle_connection),
    ("Read-only connection", get_readonly_connection),
]:
    connection = connection_function()

    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT USER FROM DUAL")
            print(f"{name}: {cursor.fetchone()[0]}")
    finally:
        connection.close()