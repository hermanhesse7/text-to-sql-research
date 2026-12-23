from dotenv import load_dotenv

from text_to_sql.database.connection import get_oracle_connection
from text_to_sql.database.schema import get_schema
from text_to_sql.validation.sql_validator import (
    SQLValidationError,
    SQLValidator,
)


def main() -> None:
    load_dotenv()

    connection = get_oracle_connection()

    try:
        schema = get_schema(connection)
    finally:
        connection.close()

    validator = SQLValidator(schema)

    # Valid query.
    valid_sql = """
        SELECT p.FIRST_NAME, p.LAST_NAME
        FROM PERSON p
        JOIN TRAVEL t ON p.PERSON_ID = t.PERSON_ID
        WHERE t.DESTINATION_COUNTRY = 'Italy'
    """

    # Invalid table.
    invalid_table_sql = """
        SELECT *
        FROM UNKNOWN_TABLE
    """

    # Invalid column.
    invalid_column_sql = """
        SELECT p.UNKNOWN_COLUMN
        FROM PERSON p
    """

    # Forbidden statement.
    forbidden_sql = """
        DELETE FROM PERSON
    """

    # Invalid syntax.
    invalid_syntax_sql = """
        SELECT FROM PERSON
    """

    test_cases = [
        ("Valid SELECT", valid_sql, True),
        ("Unknown table", invalid_table_sql, False),
        ("Unknown column", invalid_column_sql, False),
        ("DELETE statement", forbidden_sql, False),
        ("Invalid syntax", invalid_syntax_sql, False),
    ]

    failures = 0

    print("\nSQL VALIDATION TESTS\n")

    for name, sql, expected in test_cases:
        try:
            validator.validate(sql)
            passed = True
            message = "Accepted"

        except SQLValidationError as exc:
            passed = False
            message = str(exc)

        if passed == expected:
            print(f"PASS: {name} — {message}")
        else:
            print(f"FAIL: {name} — {message}")
            failures += 1

    print(f"\n{len(test_cases) - failures}/{len(test_cases)} tests passed.")

    if failures:
        raise AssertionError(f"{failures} validation test(s) failed.")

if __name__ == "__main__":
    main()