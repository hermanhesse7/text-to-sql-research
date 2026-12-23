
from text_to_sql.database.connection import get_oracle_connection
from text_to_sql.database.formatter import format_schema
from text_to_sql.database.schema import get_schema
from text_to_sql.generation.sql_generator import SQLGenerator
from text_to_sql.llm.client import LLMClient
from text_to_sql.validation.sql_validator import SQLValidator


class TextToSQLPipeline:
    """Orchestrates natural-language-to-SQL generation and validation."""

    def __init__(self, llm_client: LLMClient | None = None) -> None:
        self.llm_client = llm_client or LLMClient()
        self.sql_generator = SQLGenerator(self.llm_client)

    def generate_sql(self, question: str) -> str:
        """
        Generate and validate SQL for a natural-language question.

        Returns:
            Validated SQL query.

        Raises:
            ValueError: If the question is empty or SQL validation fails.
            RuntimeError: If database connection or LLM generation fails.
        """

        if not question or not question.strip():
            raise ValueError("Question cannot be empty.")

        # Step 1: Retrieve the current database schema.
        connection = get_oracle_connection()

        try:
            schema = get_schema(connection)
        finally:
            connection.close()

        # Step 2: Format schema for the LLM.
        schema_text = format_schema(schema)

        # Step 3: Generate SQL.
        generated_sql = self.sql_generator.generate(
            question=question,
            schema_text=schema_text,
        )

        # Step 4: Validate generated SQL.
        validator = SQLValidator(schema)
        validator.validate(generated_sql)

        # Step 5: Return validated SQL.
        return generated_sql
