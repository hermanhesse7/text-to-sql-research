
from dataclasses import dataclass

from text_to_sql.database.connection import get_oracle_connection
from text_to_sql.database.formatter import format_schema
from text_to_sql.database.schema import get_schema
from text_to_sql.execution.sql_executor import (
    QueryResult,
    SQLExecutor,
)
from text_to_sql.generation.sql_generator import SQLGenerator
from text_to_sql.llm.client import LLMClient
from text_to_sql.validation.sql_validator import SQLValidator


@dataclass
class PipelineResult:
    """Complete result of a Text-to-SQL pipeline execution."""

    sql: str
    query_result: QueryResult


class TextToSQLPipeline:
    """Orchestrates natural-language-to-SQL generation and execution."""

    def __init__(
        self,
        llm_client: LLMClient | None = None,
        sql_executor: SQLExecutor | None = None,
    ) -> None:
        self.llm_client = llm_client or LLMClient()
        self.sql_generator = SQLGenerator(self.llm_client)
        self.sql_executor = sql_executor or SQLExecutor()

    def _generate_validated_sql(self, question: str) -> str:
        """Generate SQL and validate it against the database schema."""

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

        return generated_sql

    def generate_sql(self, question: str) -> str:
        """Generate and validate SQL without executing it."""

        return self._generate_validated_sql(question)

    def run(self, question: str) -> PipelineResult:
        """Generate, validate, and execute SQL safely."""

        # Step 1: Generate and validate SQL.
        validated_sql = self._generate_validated_sql(question)

        # Step 2: Execute using the read-only Oracle account.
        query_result = self.sql_executor.execute(validated_sql)

        return PipelineResult(
            sql=validated_sql,
            query_result=query_result,
        )
