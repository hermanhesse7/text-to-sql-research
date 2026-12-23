
import pytest

from text_to_sql.database.schema import ColumnInfo, TableInfo


@pytest.fixture
def sample_schema() -> list[TableInfo]:
    person = TableInfo(
        name="PERSON",
        columns=(
            ColumnInfo(
                name="PERSON_ID",
                data_type="NUMBER",
                nullable=False,
                data_length=22,
                data_precision=None,
                data_scale=None,
                position=1,
            ),
            ColumnInfo(
                name="FIRST_NAME",
                data_type="VARCHAR2",
                nullable=False,
                data_length=100,
                data_precision=None,
                data_scale=None,
                position=2,
            ),
            ColumnInfo(
                name="LAST_NAME",
                data_type="VARCHAR2",
                nullable=False,
                data_length=100,
                data_precision=None,
                data_scale=None,
                position=3,
            ),
        ),
        primary_key=("PERSON_ID",),
        foreign_keys=(),
    )

    travel = TableInfo(
        name="TRAVEL",
        columns=(
            ColumnInfo(
                name="TRAVEL_ID",
                data_type="NUMBER",
                nullable=False,
                data_length=22,
                data_precision=None,
                data_scale=None,
                position=1,
            ),
            ColumnInfo(
                name="PERSON_ID",
                data_type="NUMBER",
                nullable=False,
                data_length=22,
                data_precision=None,
                data_scale=None,
                position=2,
            ),
            ColumnInfo(
                name="DESTINATION_COUNTRY",
                data_type="VARCHAR2",
                nullable=False,
                data_length=100,
                data_precision=None,
                data_scale=None,
                position=3,
            ),
        ),
        primary_key=("TRAVEL_ID",),
        foreign_keys=(),
    )

    return [person, travel]
