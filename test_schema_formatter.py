
from dotenv import load_dotenv

from text_to_sql.database.connection import get_oracle_connection
from text_to_sql.database.formatter import format_schema
from text_to_sql.database.schema import get_schema


def main() -> None:
    load_dotenv()

    connection = get_oracle_connection()

    try:
        schema = get_schema(connection)
        schema_text = format_schema(schema)

        print(schema_text)

        # Basic checks
        assert "TABLE: PERSON" in schema_text
        assert "TABLE: TRAVEL" in schema_text
        assert "PRIMARY KEY: PERSON_ID" in schema_text
        assert "REFERENCES PERSON (PERSON_ID)" in schema_text

        print("\nSchema formatting successful!")

    finally:
        connection.close()


if __name__ == "__main__":
    main()
