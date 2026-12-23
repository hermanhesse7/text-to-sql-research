
from unittest.mock import MagicMock, patch

import oracledb
import pytest

from text_to_sql.execution.sql_executor import (
    QueryResult,
    SQLExecutionError,
    SQLExecutor,
)


@patch("text_to_sql.execution.sql_executor.get_readonly_connection")
def test_execute_returns_structured_result(mock_connection):
    connection = MagicMock()
    cursor = MagicMock()

    mock_connection.return_value = connection
    connection.cursor.return_value.__enter__.return_value = cursor

    cursor.description = [
        ("PERSON_ID",),
        ("FIRST_NAME",),
    ]
    cursor.fetchmany.return_value = [
        (1, "Alice"),
        (2, "Daniel"),
    ]

    executor = SQLExecutor(max_rows=10)
    result = executor.execute("SELECT PERSON_ID, FIRST_NAME FROM PERSON")

    assert isinstance(result, QueryResult)
    assert result.columns == ["PERSON_ID", "FIRST_NAME"]
    assert result.rows == [(1, "Alice"), (2, "Daniel")]
    assert result.row_count == 2
    assert result.truncated is False

    connection.close.assert_called_once()


@patch("text_to_sql.execution.sql_executor.get_readonly_connection")
def test_execute_enforces_max_rows(mock_connection):
    connection = MagicMock()
    cursor = MagicMock()

    mock_connection.return_value = connection
    connection.cursor.return_value.__enter__.return_value = cursor

    cursor.description = [("PERSON_ID",)]
    cursor.fetchmany.return_value = [
        (1,),
        (2,),
        (3,),
    ]

    result = SQLExecutor(max_rows=2).execute(
        "SELECT PERSON_ID FROM PERSON"
    )

    assert result.rows == [(1,), (2,)]
    assert result.row_count == 2
    assert result.truncated is True


@pytest.mark.parametrize(
    "max_rows, timeout_ms",
    [
        (0, 1000),
        (-1, 1000),
        (10, 0),
        (10, -1),
    ],
)
def test_invalid_configuration(max_rows, timeout_ms):
    with pytest.raises(ValueError):
        SQLExecutor(
            max_rows=max_rows,
            timeout_ms=timeout_ms,
        )


@patch("text_to_sql.execution.sql_executor.get_readonly_connection")
def test_oracle_error_is_wrapped(mock_connection):
    connection = MagicMock()
    cursor = MagicMock()

    mock_connection.return_value = connection
    connection.cursor.return_value.__enter__.return_value = cursor

    cursor.execute.side_effect = oracledb.DatabaseError("Database error")

    with pytest.raises(SQLExecutionError):
        SQLExecutor().execute("SELECT * FROM PERSON")

    connection.close.assert_called_once()


@patch("text_to_sql.execution.sql_executor.get_readonly_connection")
def test_connection_is_closed_after_execution(mock_connection):
    connection = MagicMock()
    cursor = MagicMock()

    mock_connection.return_value = connection
    connection.cursor.return_value.__enter__.return_value = cursor

    cursor.execute.side_effect = RuntimeError("Unexpected error")

    with pytest.raises(RuntimeError):
        SQLExecutor().execute("SELECT * FROM PERSON")

    connection.close.assert_called_once()

