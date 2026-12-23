from text_to_sql.pipeline import TextToSQLPipeline


pipeline = TextToSQLPipeline()

question = "Find the first and last names of people who have travelled to Italy."

result = pipeline.run(question)

print("\nNATURAL LANGUAGE QUESTION")
print(question)

print("\nGENERATED AND VALIDATED SQL")
print(result.sql)

print("\nQUERY RESULTS")
print("Columns:", result.query_result.columns)

for row in result.query_result.rows:
    print(row)

print("\nEXECUTION SUMMARY")
print("Rows returned:", result.query_result.row_count)
print("Results truncated:", result.query_result.truncated)