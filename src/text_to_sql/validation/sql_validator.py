from sqlglot import exp, parse
from sqlglot.errors import ParseError
from sqlglot.optimizer.scope import Scope, traverse_scope

from text_to_sql.database.schema import TableInfo


class SQLValidationError(ValueError):
    """Raised when generated SQL fails validation."""


class SQLValidator:
    def __init__(
        self,
        schema: list[TableInfo],
        schema_name: str = "TEXT2SQL",
    ) -> None:
        self.schema_name = schema_name.upper()

        self.tables = {
            table.name.upper(): {
                column.name.upper() for column in table.columns
            }
            for table in schema
        }

    def validate(self, sql: str) -> None:
        """Validate a single Oracle SELECT statement."""

        if not sql or not sql.strip():
            raise SQLValidationError("SQL query cannot be empty.")

        try:
            statements = [
                statement
                for statement in parse(sql, read="oracle")
                if statement is not None
            ]
        except ParseError as exc:
            raise SQLValidationError(
                f"Invalid Oracle SQL syntax: {exc}"
            ) from exc

        if len(statements) != 1:
            raise SQLValidationError(
                "Only one SQL statement is allowed."
            )

        statement = statements[0]

        if not isinstance(statement, exp.Select):
            raise SQLValidationError(
                "Only SELECT queries are allowed."
            )

        if not statement.expressions:
            raise SQLValidationError(
                "SELECT query must contain at least one column or expression."
            )

        if statement.args.get("into") is not None:
            raise SQLValidationError("SELECT INTO is not allowed.")

        for node in statement.walk():
            if isinstance(node, exp.Select) and node.args.get("locks"):
                raise SQLValidationError(
                    "SELECT FOR UPDATE is not allowed."
                )
        
        self._validate_read_only(statement)

        self._validate_scopes(statement)

    def _validate_table_reference(self, table: exp.Table) -> None:
        """Validate the schema and name of a physical table."""

        if not isinstance(table.this, exp.Identifier):
            raise SQLValidationError(
                "Table-valued functions are not allowed"
            )

        schema_name = table.db.upper()
        table_name = table.name.upper()

        if "@" in table_name:
            raise SQLValidationError(
                "Database links are not allowed"
            )

        if schema_name and schema_name != self.schema_name:
            raise SQLValidationError(
                f"Unknown schema: {schema_name}"
            )

        if table_name != "DUAL" and table_name not in self.tables:
            raise SQLValidationError(
                f"Unknown table: {table_name}"
            )

    def _source_columns(self, source: exp.Table | Scope) -> set[str]:
        """Return the columns exposed by a table or derived query."""

        if isinstance(source, exp.Table):
            self._validate_table_reference(source)

            table_name = source.name.upper()

            if table_name == "DUAL":
                return set()
            
            if table_name not in self.tables:
                raise SQLValidationError(
                    f"Unknown table: {table_name}"
                )
            return self.tables[table_name]

  
        if isinstance(source, Scope):
            # Explicit column names declared by a CTE or derived table.
            if source.outer_columns:
                return {
                    name.upper()
                    for name in source.outer_columns
                }

            # Otherwise, use the SELECT output column names.
            return {
                name.upper()
                for name in source.expression.named_selects
                if name != "*"
            }

        raise SQLValidationError(
            "Unsupported SQL source encountered."
        )

    def _find_column_sources(
        self,
        scope: Scope,
        column_name: str,
    ) -> list[exp.Table | Scope]:
        """Find the nearest scope containing the requested column."""

        current_scope = scope

        while current_scope is not None:
            matches = []

            for source in current_scope.sources.values():
                columns = self._source_columns(source)

                if column_name in columns:
                    matches.append(source)

            # SQL resolves the column in the nearest scope first.
            if matches:
                return matches

            # No local match: search the parent scope.
            current_scope = current_scope.parent

        return []


    def _validate_scopes(self, statement: exp.Select) -> None:
        """Validate tables and columns within their individual query scopes."""

        scopes = list(traverse_scope(statement))

        for scope in scopes:
            # Validate all physical tables in this scope.
            for source in scope.sources.values():
                if isinstance(source, exp.Table):
                    self._validate_table_reference(source)

            # Validate qualified wildcards in SELECT projections.
            for projection in scope.expression.expressions:
                if (
                    isinstance(projection, exp.Column)
                    and isinstance(projection.this, exp.Star)
                ):
                    qualifier = projection.table.upper()

                    if (
                        qualifier
                        and self._get_source(scope, qualifier) is None
                    ):
                        raise SQLValidationError(
                            f"Unknown table or alias in column reference: "
                            f"{qualifier}"
                        )

            # Validate columns used in this scope.
            for column in scope.columns:
                column_name = column.name.upper()
                qualifier = column.table.upper()

                # Ignore unqualified wildcards.
                if isinstance(column.this, exp.Star):
                    continue

                if qualifier:
                    source = self._get_source(scope, qualifier)

                    if source is None:
                        raise SQLValidationError(
                            f"Unknown table or alias in column reference: "
                            f"{qualifier}"
                        )

                    available_columns = self._source_columns(source)

                    if column_name not in available_columns:
                        raise SQLValidationError(
                            f"Unknown column: {qualifier}.{column_name}"
                        )

                else:
                    matches = self._find_column_sources(
                        scope,
                        column_name,
                    )

                    if not matches:
                        raise SQLValidationError(
                            f"Unknown column: {column_name}"
                        )

                    if len(matches) > 1:
                        raise SQLValidationError(
                            f"Ambiguous column: {column_name}"
                        )

    def _get_source(
        self,
        scope: Scope,
        qualifier: str,
    ) -> exp.Table | Scope | None:
        """Find a source in the current scope or an outer scope."""

        current_scope = scope

        while current_scope is not None:
            for alias, source in current_scope.sources.items():
                if alias.upper() == qualifier.upper():
                    return source

            current_scope = current_scope.parent

        return None

    def _validate_read_only(self, statement: exp.Expression) -> None:
        """Reject data-modifying and DDL operations anywhere in the AST."""

        forbidden_expressions = (
            exp.Insert,
            exp.Update,
            exp.Delete,
            exp.Merge,
            exp.Create,
            exp.Drop,
            exp.Alter,
            exp.Command,
        )

        for node in statement.walk():
            if isinstance(node, forbidden_expressions):
                raise SQLValidationError(
                    f"Unsafe SQL operation is not allowed: "
                    f"{type(node).__name__}"
                ) 


   