
from dataclasses import dataclass
from typing import Any

import oracledb

from text_to_sql.database.connection import get_readonly_connection


@dataclass
class QueryResult:
    """Structured result returned by SQL execution."""

    columns: list[str]
    rows: list[tuple[Any, ...]]
    row_count: int
    truncated: bool


class SQLExecutionError(Exception):
    """Raised when SQL execution fails."""


class SQLExecutor:
    """Safely execute validated SQL using a read-only Oracle account."""

    def __init__(
        self,
        max_rows: int = 100,
        timeout_ms: int = 10_000,
    ) -> None:
        if max_rows < 1:
            raise ValueError("max_rows must be greater than zero")

        if timeout_ms < 1:
            raise ValueError("timeout_ms must be greater than zero")

        self.max_rows = max_rows
        self.timeout_ms = timeout_ms

    def execute(self, sql: str) -> QueryResult:
        """Execute SQL and return a structured, row-limited result."""

        connection = None

        try:
            connection = get_readonly_connection()
            connection.call_timeout = self.timeout_ms

            with connection.cursor() as cursor:
                cursor.execute(sql)

                if cursor.description is None:
                    raise SQLExecutionError(
                        "The SQL statement did not return a result set"
                    )

                columns = [
                    column[0]
                    for column in cursor.description
                ]

                fetched_rows = cursor.fetchmany(self.max_rows + 1)

                truncated = len(fetched_rows) > self.max_rows
                rows = fetched_rows[:self.max_rows]

                return QueryResult(
                    columns=columns,
                    rows=rows,
                    row_count=len(rows),
                    truncated=truncated,
                )

        except SQLExecutionError:
            raise

        except oracledb.Error as exc:
            raise SQLExecutionError(
                "Oracle query execution failed"
            ) from exc

        finally:
            if connection is not None:
                connection.close()
