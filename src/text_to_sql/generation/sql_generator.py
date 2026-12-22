import re

from text_to_sql.llm.client import LLMClient


SYSTEM_PROMPT = """
You are an expert Oracle SQL developer.

Your task is to convert natural-language questions into Oracle SQL queries.

Rules:
1. Generate only SELECT statements.
2. Use only tables and columns provided in the database schema.
3. Follow the primary-key and foreign-key relationships.
4. Use Oracle SQL syntax.
5. Do not invent tables, columns, or relationships.
6. Use table aliases when joining tables.
7. Return only the SQL query, without explanations or Markdown.
8. If the question cannot be answered using the schema, state that clearly.
"""


class SQLGenerator:
    def __init__(self, llm_client: LLMClient) -> None:
        self.llm_client = llm_client

    def generate(self, question: str, schema_text: str) -> str:
        if not question.strip():
            raise ValueError("Question cannot be empty.")

        messages = [
            {
                "role": "system",
                "content": f"{SYSTEM_PROMPT}\n\nDATABASE SCHEMA:\n{schema_text}",
            },
            {
                "role": "user",
                "content": question,
            },
        ]

        response = self.llm_client.generate(
            messages=messages,
            temperature=0.0,
            max_tokens=512,
        )

        return self._clean_sql(response)

    @staticmethod
    def _clean_sql(response: str) -> str:
        sql = response.strip()

        # Remove Markdown code fences if the model produces them.
        sql = re.sub(r"^```(?:sql)?\s*", "", sql, flags=re.IGNORECASE)
        sql = re.sub(r"\s*```$", "", sql)

        return sql.strip()