
from text_to_sql.database.schema import TableInfo


def format_schema(schema: list[TableInfo]) -> str:
    """Convert database metadata into a compact text representation."""

    sections = ["DATABASE SCHEMA: TEXT2SQL"]

    for table in schema:
        sections.append(f"\nTABLE: {table.name}")

        sections.append("COLUMNS:")
        for column in table.columns:
            nullable = "NULL" if column.nullable else "NOT NULL"

            sections.append(
                f"  - {column.name}: {column.data_type} ({nullable})"
            )

        if table.primary_key:
            sections.append(
                f"PRIMARY KEY: {', '.join(table.primary_key)}"
            )

        if table.foreign_keys:
            sections.append("FOREIGN KEYS:")

            for fk in table.foreign_keys:
                local_columns = ", ".join(fk.columns)
                referenced_columns = ", ".join(
                    fk.referenced_columns
                )

                sections.append(
                    f"  - ({local_columns}) REFERENCES "
                    f"{fk.referenced_table} ({referenced_columns})"
                )

    return "\n".join(sections)
