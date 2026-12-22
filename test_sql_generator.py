from dotenv import load_dotenv

from text_to_sql.database.connection import get_oracle_connection
from text_to_sql.database.formatter import format_schema
from text_to_sql.database.schema import get_schema
from text_to_sql.llm.client import LLMClient
from text_to_sql.generation.sql_generator import SQLGenerator


def main() -> None:
    load_dotenv()

    # Retrieve database schema.
    connection = get_oracle_connection()

    try:
        schema = get_schema(connection)
        schema_text = format_schema(schema)
    finally:
        connection.close()

    # Initialize LLM and SQL generator.
    llm_client = LLMClient()
    sql_generator = SQLGenerator(llm_client)

    question = "Find the first and last names of people who have travelled to Italy."

    generated_sql = sql_generator.generate(
        question=question,
        schema_text=schema_text,
    )

    print("\nNatural-language question:")
    print(question)

    print("\nGenerated SQL:")
    print(generated_sql)


if __name__ == "__main__":
    main()