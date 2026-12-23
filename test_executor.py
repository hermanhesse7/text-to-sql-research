from text_to_sql.execution.sql_executor import SQLExecutor


executor = SQLExecutor(max_rows=3)

sql = """
SELECT PERSON_ID, FIRST_NAME, LAST_NAME
FROM TEXT2SQL.PERSON
ORDER BY PERSON_ID
"""

result = executor.execute(sql)

print("COLUMNS:", result.columns)
print("ROWS:", result.rows)
print("ROW COUNT:", result.row_count)
print("TRUNCATED:", result.truncated)