from text_to_sql.database.connection import get_readonly_connection

connection = get_readonly_connection()

try:
    with connection.cursor() as cursor:
        cursor.execute("SELECT USER FROM DUAL")
        print("Authenticated user:", cursor.fetchone()[0])

        cursor.execute("SELECT SYS_CONTEXT('USERENV', 'CURRENT_SCHEMA') FROM DUAL")
        print("Current schema:", cursor.fetchone()[0])

        cursor.execute("SELECT COUNT(*) FROM TRAVEL")
        print("Travel records:", cursor.fetchone()[0])

finally:
    connection.close()