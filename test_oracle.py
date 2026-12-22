import os

import oracledb
from dotenv import load_dotenv

load_dotenv()

connection = oracledb.connect(
    user=os.environ["ORACLE_USER"],
    password=os.environ["ORACLE_PASSWORD"],
    dsn=os.environ["ORACLE_DSN"],
)

with connection.cursor() as cursor:
    cursor.execute("SELECT COUNT(*) FROM TEXT2SQL.PERSON")
    count = cursor.fetchone()[0]
    print(f"Oracle connection successful. PERSON rows: {count}")

connection.close()