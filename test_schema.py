
from dotenv import load_dotenv

from text_to_sql.database.connection import get_oracle_connection
from text_to_sql.database.schema import get_schema


def main() -> None:
    load_dotenv()

    connection = get_oracle_connection()

    try:
        schema = get_schema(connection)

        foreign_key_count = sum(
            len(table.foreign_keys) for table in schema
        )

        print(f"\nTables retrieved: {len(schema)}")
        print(f"Foreign keys retrieved: {foreign_key_count}")

        for table in schema:
            print(f"\n{'=' * 60}")
            print(f"TABLE: {table.name}")

            print("\nColumns:")
            for column in table.columns:
                nullable = "NULL" if column.nullable else "NOT NULL"
                print(
                    f"  {column.name:<25} "
                    f"{column.data_type:<20} {nullable}"
                )

            print(f"\nPrimary key: {table.primary_key}")

            print("\nForeign keys:")
            if not table.foreign_keys:
                print("  None")

            for fk in table.foreign_keys:
                print(
                    f"  {fk.name}: "
                    f"{fk.columns} -> "
                    f"{fk.referenced_table}{fk.referenced_columns}"
                )

        assert len(schema) == 13, (
            f"Expected 13 tables, found {len(schema)}"
        )
        assert foreign_key_count > 0, "No foreign keys were retrieved."

        print("\nSchema introspection successful!")

    finally:
        connection.close()


if __name__ == "__main__":
    main()
