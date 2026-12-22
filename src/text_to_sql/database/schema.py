
from dataclasses import dataclass

import oracledb


@dataclass(frozen=True)
class ColumnInfo:
    name: str
    data_type: str
    nullable: bool
    data_length: int
    data_precision: int | None
    data_scale: int | None
    position: int


@dataclass(frozen=True)
class ForeignKeyInfo:
    name: str
    columns: tuple[str, ...]
    referenced_table: str
    referenced_columns: tuple[str, ...]


@dataclass(frozen=True)
class TableInfo:
    name: str
    columns: tuple[ColumnInfo, ...]
    primary_key: tuple[str, ...]
    foreign_keys: tuple[ForeignKeyInfo, ...]


def get_schema(connection: oracledb.Connection) -> list[TableInfo]:
    """Retrieve tables, columns, primary keys and foreign keys."""

    tables: dict[str, dict] = {}

    with connection.cursor() as cursor:
        # 1. Retrieve tables.
        cursor.execute("""
            SELECT table_name
            FROM user_tables
            ORDER BY table_name
        """)

        for (table_name,) in cursor.fetchall():
            tables[table_name] = {
                "columns": [],
                "primary_key": [],
                "foreign_keys": {},
            }

        # 2. Retrieve columns and their data types.
        cursor.execute("""
            SELECT
                table_name,
                column_name,
                data_type,
                nullable,
                data_length,
                data_precision,
                data_scale,
                column_id
            FROM user_tab_columns
            ORDER BY table_name, column_id
        """)

        for row in cursor.fetchall():
            (
                table_name,
                column_name,
                data_type,
                nullable,
                data_length,
                data_precision,
                data_scale,
                position,
            ) = row

            tables[table_name]["columns"].append(
                ColumnInfo(
                    name=column_name,
                    data_type=data_type,
                    nullable=nullable == "Y",
                    data_length=data_length,
                    data_precision=data_precision,
                    data_scale=data_scale,
                    position=position,
                )
            )

        # 3. Retrieve primary keys and foreign keys.
        cursor.execute("""
            SELECT
                c.constraint_name,
                c.constraint_type,
                c.table_name,
                cc.column_name,
                cc.position,
                rc.table_name AS referenced_table,
                rcc.column_name AS referenced_column
            FROM user_constraints c
            JOIN user_cons_columns cc
                ON cc.constraint_name = c.constraint_name
            LEFT JOIN user_constraints rc
                ON rc.constraint_name = c.r_constraint_name
            LEFT JOIN user_cons_columns rcc
                ON rcc.constraint_name = rc.constraint_name
                AND rcc.position = cc.position
            WHERE c.constraint_type IN ('P', 'R')
            ORDER BY c.table_name, c.constraint_name, cc.position
        """)

        for row in cursor.fetchall():
            (
                constraint_name,
                constraint_type,
                table_name,
                column_name,
                position,
                referenced_table,
                referenced_column,
            ) = row

            if constraint_type == "P":
                tables[table_name]["primary_key"].append(
                    (position, column_name)
                )

            elif constraint_type == "R":
                foreign_keys = tables[table_name]["foreign_keys"]

                if constraint_name not in foreign_keys:
                    foreign_keys[constraint_name] = {
                        "columns": [],
                        "referenced_table": referenced_table,
                        "referenced_columns": [],
                    }

                foreign_keys[constraint_name]["columns"].append(
                    (position, column_name)
                )
                foreign_keys[constraint_name]["referenced_columns"].append(
                    (position, referenced_column)
                )

    # 4. Build structured schema objects.
    result = []

    for table_name, table_data in tables.items():
        primary_key = tuple(
            column
            for _, column in sorted(table_data["primary_key"])
        )

        foreign_keys = []

        for fk_name, fk_data in table_data["foreign_keys"].items():
            foreign_keys.append(
                ForeignKeyInfo(
                    name=fk_name,
                    columns=tuple(
                        column
                        for _, column in sorted(fk_data["columns"])
                    ),
                    referenced_table=fk_data["referenced_table"],
                    referenced_columns=tuple(
                        column
                        for _, column in sorted(
                            fk_data["referenced_columns"]
                        )
                    ),
                )
            )

        result.append(
            TableInfo(
                name=table_name,
                columns=tuple(table_data["columns"]),
                primary_key=primary_key,
                foreign_keys=tuple(foreign_keys),
            )
        )

    return result
