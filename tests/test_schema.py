
import pytest
import pyarrow as pa

from extraction.schema import (
    get_table_metadata,
    build_select_query,
    sql_to_arrow_type,
    build_arrow_schema,
)


def test_get_table_metadata(mocker):
    cursor = mocker.Mock()
    metadata = [
        ("CustomerID", "int", None, None),
        ("CustomerName", "nvarchar", None, None),
    ]
    cursor.fetchall.return_value = metadata

    result = get_table_metadata("Sales.Customers", cursor)

    assert result == metadata
    cursor.execute.assert_called_once()
    assert cursor.execute.call_args.args[1] == ("Customers", "Sales")
    cursor.fetchall.assert_called_once()


def test_get_table_metadata_empty(mocker):
    cursor = mocker.Mock()
    cursor.fetchall.return_value = []

    with pytest.raises(ValueError, match="No metadata extracted"):
        get_table_metadata("Sales.Customers", cursor)


def test_build_select_query():
    metadata = [
        ("CustomerID", "int", None, None),
        ("CustomerName", "nvarchar", None, None),
        ("DeliveryLocation", "geography", None, None),
    ]

    result = build_select_query("Sales.Customers", metadata)

    assert result == (
        "SELECT CustomerID,CustomerName,"
        "DeliveryLocation.STAsText() AS DeliveryLocation "
        "FROM Sales.Customers"
    )


@pytest.mark.parametrize(
    "sql_type, expected_arrow_type",
    [
        ("int", pa.int32()),
        ("bigint", pa.int64()),
        ("smallint", pa.int16()),
        ("tinyint", pa.uint8()),
        ("nvarchar", pa.string()),
        ("varchar", pa.string()),
        ("char", pa.string()),
        ("nchar", pa.string()),
        ("bit", pa.bool_()),
        ("date", pa.date32()),
        ("datetime", pa.timestamp("us")),
        ("datetime2", pa.timestamp("us")),
        ("smalldatetime", pa.timestamp("us")),
        ("geography", pa.string()),
    ],
)
def test_sql_to_arrow_type(sql_type, expected_arrow_type):
    result = sql_to_arrow_type(sql_type)

    assert result == expected_arrow_type


@pytest.mark.parametrize("sql_type", ["decimal", "numeric"])
def test_decimal_mapping(sql_type):
    result = sql_to_arrow_type(sql_type, 18, 2)

    assert result == pa.decimal128(18, 2)


def test_decimal_missing_precision():
    with pytest.raises(ValueError, match="precision and scale"):
        sql_to_arrow_type("decimal", None, 2)


def test_decimal_missing_scale():
    with pytest.raises(ValueError, match="precision and scale"):
        sql_to_arrow_type("decimal", 18, None)


def test_unsupported_sql_type():
    with pytest.raises(ValueError, match="Unsupported SQL Server data type"):
        sql_to_arrow_type("xml")


def test_build_arrow_schema():
    metadata = [
        ("CustomerID", "int", None, None),
        ("CustomerName", "nvarchar", None, None),
        ("CreditLimit", "decimal", 18, 2),
        ("ValidFrom", "datetime2", None, None),
        ("DeliveryLocation", "geography", None, None),
    ]

    result = build_arrow_schema(metadata)

    expected = pa.schema([
        pa.field("CustomerID", pa.int32()),
        pa.field("CustomerName", pa.string()),
        pa.field("CreditLimit", pa.decimal128(18, 2)),
        pa.field("ValidFrom", pa.timestamp("us")),
        pa.field("DeliveryLocation", pa.string()),
    ])

    assert result == expected
