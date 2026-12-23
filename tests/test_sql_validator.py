
import pytest
from sqlglot import exp

from text_to_sql.validation.sql_validator import (
    SQLValidationError,
    SQLValidator,
)


@pytest.fixture
def validator(sample_schema):
    return SQLValidator(sample_schema)


def test_valid_select(validator):
    sql = """
        SELECT p.FIRST_NAME, p.LAST_NAME
        FROM PERSON p
    """

    validator.validate(sql)


def test_valid_join(validator):
    sql = """
        SELECT p.FIRST_NAME, t.DESTINATION_COUNTRY
        FROM PERSON p
        JOIN TRAVEL t ON p.PERSON_ID = t.PERSON_ID
    """

    validator.validate(sql)


def test_unknown_table(validator):
    sql = "SELECT * FROM UNKNOWN_TABLE"

    with pytest.raises(SQLValidationError, match="Unknown table"):
        validator.validate(sql)


def test_unknown_column(validator):
    sql = "SELECT p.UNKNOWN_COLUMN FROM PERSON p"

    with pytest.raises(SQLValidationError, match="Unknown column"):
        validator.validate(sql)


def test_delete_is_rejected(validator):
    sql = "DELETE FROM PERSON"

    with pytest.raises(SQLValidationError, match="Only SELECT"):
        validator.validate(sql)


def test_empty_query_is_rejected(validator):
    with pytest.raises(SQLValidationError, match="cannot be empty"):
        validator.validate("")


def test_invalid_select_is_rejected(validator):
    sql = "SELECT FROM PERSON"

    with pytest.raises(SQLValidationError):
        validator.validate(sql)


def test_multiple_statements_are_rejected(validator):
    sql = """
        SELECT PERSON_ID FROM PERSON;
        SELECT TRAVEL_ID FROM TRAVEL
    """

    with pytest.raises(SQLValidationError, match="Only one"):
        validator.validate(sql)


def test_unknown_alias_is_rejected(validator):
    sql = """
        SELECT x.FIRST_NAME
        FROM PERSON p
    """

    with pytest.raises(SQLValidationError, match="Unknown table or alias"):
        validator.validate(sql)



def test_column_from_wrong_table_is_rejected(validator):
    sql = """
        SELECT p.DESTINATION_COUNTRY
        FROM PERSON p
    """

    with pytest.raises(SQLValidationError, match="Unknown column"):
        validator.validate(sql)


def test_ambiguous_unqualified_column_is_rejected(validator):
    sql = """
        SELECT PERSON_ID
        FROM PERSON p
        JOIN TRAVEL t ON p.PERSON_ID = t.PERSON_ID
    """

    with pytest.raises(SQLValidationError, match="Ambiguous column"):
        validator.validate(sql)


def test_valid_qualified_column_in_join(validator):
    sql = """
        SELECT p.FIRST_NAME, t.DESTINATION_COUNTRY
        FROM PERSON p
        JOIN TRAVEL t ON p.PERSON_ID = t.PERSON_ID
    """

    validator.validate(sql)


def test_valid_cte(validator):
    sql = """
        WITH italy_travelers AS (
            SELECT PERSON_ID
            FROM TRAVEL
            WHERE DESTINATION_COUNTRY = 'Italy'
        )
        SELECT p.FIRST_NAME
        FROM PERSON p
        JOIN italy_travelers i
            ON p.PERSON_ID = i.PERSON_ID
    """

    validator.validate(sql)


def test_invalid_column_inside_subquery_is_rejected(validator):
    sql = """
        SELECT p.FIRST_NAME
        FROM PERSON p
        WHERE EXISTS (
            SELECT 1
            FROM TRAVEL t
            WHERE t.UNKNOWN_COLUMN = p.PERSON_ID
        )
    """

    with pytest.raises(SQLValidationError, match="Unknown column"):
        validator.validate(sql)

def test_valid_correlated_subquery(validator):
    sql = """
        SELECT p.FIRST_NAME
        FROM PERSON p
        WHERE EXISTS (
            SELECT 1
            FROM TRAVEL t
            WHERE t.PERSON_ID = p.PERSON_ID
        )
    """

    validator.validate(sql)
        
def test_valid_cte_with_explicit_column_alias(validator):
    sql = """
        WITH italy_travelers (TRAVELER_ID) AS (
            SELECT PERSON_ID
            FROM TRAVEL
            WHERE DESTINATION_COUNTRY = 'Italy'
        )
        SELECT p.FIRST_NAME
        FROM PERSON p
        JOIN italy_travelers i
            ON p.PERSON_ID = i.TRAVELER_ID
    """

    validator.validate(sql)

def test_invalid_cte_output_column_is_rejected(validator):
    sql = """
        WITH italy_travelers (TRAVELER_ID) AS (
            SELECT PERSON_ID
            FROM TRAVEL
            WHERE DESTINATION_COUNTRY = 'Italy'
        )
        SELECT p.FIRST_NAME
        FROM PERSON p
        JOIN italy_travelers i
            ON p.PERSON_ID = i.PERSON_ID
    """

    with pytest.raises(SQLValidationError, match="Unknown column"):
        validator.validate(sql)

def test_select_for_update_is_rejected(validator):
    sql = """
        SELECT PERSON_ID
        FROM PERSON
        FOR UPDATE
    """

    with pytest.raises(SQLValidationError, match="FOR UPDATE"):
        validator.validate(sql)

def test_nested_delete_is_rejected(validator):
    sql = """
        SELECT PERSON_ID
        FROM PERSON
        WHERE PERSON_ID IN (
            DELETE FROM TRAVEL
            WHERE DESTINATION_COUNTRY = 'Italy'
            RETURNING PERSON_ID
        )
    """

    with pytest.raises(SQLValidationError):
        validator.validate(sql)


def test_ddl_statement_is_rejected(validator):
    sql = """
        CREATE TABLE TEST_TABLE (
            ID NUMBER
        )
    """

    with pytest.raises(SQLValidationError):
        validator.validate(sql)


def test_nested_update_is_rejected(validator):
    sql = """
        SELECT PERSON_ID
        FROM PERSON
        WHERE EXISTS (
            UPDATE TRAVEL
            SET DESTINATION_COUNTRY = 'France'
            WHERE PERSON_ID = 1
        )
    """

    with pytest.raises(SQLValidationError):
        validator.validate(sql)        


def test_read_only_check_rejects_nested_dml(validator):
    statement = exp.select("*").from_("PERSON")

    nested_delete = exp.Delete(
        this=exp.to_table("TRAVEL")
    )

    statement.set(
        "where",
        exp.Where(
            this=exp.Exists(
                this=exp.Subquery(
                    this=nested_delete
                )
            )
        )
    )

    with pytest.raises(
        SQLValidationError,
        match="Delete",
    ):
        validator._validate_read_only(statement)        


def test_valid_unqualified_correlated_column(validator):
    sql = """
        SELECT p.FIRST_NAME
        FROM PERSON p
        WHERE EXISTS (
            SELECT 1
            FROM TRAVEL t
            WHERE LAST_NAME = 'Smith'
        )
    """

    validator.validate(sql)


def test_local_column_takes_precedence_over_outer_column(validator):
    sql = """
        SELECT p.FIRST_NAME
        FROM PERSON p
        WHERE EXISTS (
            SELECT 1
            FROM TRAVEL t
            WHERE PERSON_ID = 1
        )
    """
    validator.validate(sql)


def test_ambiguous_correlated_column_is_rejected(validator):
    sql = """
        SELECT p.FIRST_NAME
        FROM PERSON p
        JOIN TRAVEL t
            ON p.PERSON_ID = t.PERSON_ID
        WHERE EXISTS (
            SELECT 1
            FROM (
                SELECT FIRST_NAME AS X
                FROM PERSON
            ) q
            WHERE PERSON_ID = 1
        )
    """

    with pytest.raises(
        SQLValidationError,
        match="Ambiguous column: PERSON_ID",
    ):
        validator.validate(sql)


def test_nested_select_for_update_is_rejected(validator):
    sql = """
        SELECT p.FIRST_NAME
        FROM PERSON p
        WHERE EXISTS (
            SELECT 1
            FROM TRAVEL t
            WHERE t.PERSON_ID = p.PERSON_ID
            FOR UPDATE
        )
    """

    with pytest.raises(
        SQLValidationError,
        match="SELECT FOR UPDATE is not allowed",
    ):
        validator.validate(sql)




def test_valid_select_all(validator):
    sql = "SELECT * FROM PERSON"
    validator.validate(sql)


def test_valid_qualified_wildcard(validator):
    sql = "SELECT p.* FROM PERSON p"
    validator.validate(sql)


def test_unknown_alias_in_qualified_wildcard_is_rejected(validator):
    sql = "SELECT x.* FROM PERSON p"

    with pytest.raises(
        SQLValidationError,
        match="Unknown table or alias",
    ):
        validator.validate(sql)

def test_oracle_dual_table_is_allowed(validator):
    sql = "SELECT 1 FROM DUAL"
    validator.validate(sql)


def test_schema_qualified_table_is_allowed(validator):
    sql = """
        SELECT p.FIRST_NAME
        FROM TEXT2SQL.PERSON p
    """
    validator.validate(sql)

def test_unknown_schema_is_rejected(validator):
    sql = """
        SELECT p.FIRST_NAME
        FROM OTHER_SCHEMA.PERSON p
    """

    with pytest.raises(
        SQLValidationError,
        match="Unknown schema",
    ):
        validator.validate(sql)


def test_oracle_database_link_is_rejected(validator):
    sql = """
        SELECT p.FIRST_NAME
        FROM PERSON@REMOTE_DB p
    """

    with pytest.raises(
        SQLValidationError,
        match="Database links are not allowed",
    ):
        validator.validate(sql)        
def test_table_function_is_rejected(validator):
    sql = """
        SELECT *
        FROM TABLE(GET_EXTERNAL_DATA())
    """

    with pytest.raises(
        SQLValidationError,
        match="Table-valued functions are not allowed",
    ):
        validator.validate(sql)




