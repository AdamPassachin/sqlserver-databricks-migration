
import pytest
import pyarrow as pa

from extraction.extract import extract_table


def test_invalid_extract_table(mocker):
    mock_connect = mocker.patch("extraction.extract.connector")

    with pytest.raises(ValueError):
        list(extract_table("Sales.Customers; DROP TABLE Sales.Orders"))

    mock_connect.assert_not_called()


@pytest.mark.parametrize("batch_size", [0, -1, -100])
def test_invalid_batch_size(mocker, batch_size):
    mock_connect = mocker.patch("extraction.extract.connector")

    with pytest.raises(ValueError, match="not a valid entry"):
        list(extract_table("Sales.Customers", batch_size=batch_size))

    mock_connect.assert_not_called()


def test_valid_extract_table(mocker):
    # Arrange
    table = "Sales.Customers"
    expected_query = "SELECT CustomerID,CustomerName FROM Sales.Customers"

    metadata = [
        ("CustomerID", "int", None, None),
        ("CustomerName", "nvarchar", None, None),
    ]

    expected_schema = pa.schema([
        pa.field("CustomerID", pa.int32()),
        pa.field("CustomerName", pa.string()),
    ])

    mock_connect = mocker.patch("extraction.extract.connector")
    mock_metadata = mocker.patch("extraction.extract.get_table_metadata")
    mock_select = mocker.patch("extraction.extract.build_select_query")
    mock_arrow = mocker.patch("extraction.extract.build_arrow_schema")

    mock_conn = mock_connect.return_value
    mock_cursor = mock_conn.cursor.return_value

    mock_metadata.return_value = metadata
    mock_select.return_value = expected_query
    mock_arrow.return_value = expected_schema

    mock_cursor.execute.return_value = mock_cursor
    mock_cursor.fetchmany.side_effect = [
        [(1, "Customer A"), (2, "Customer B")],
        [(3, "Customer C")],
        [],
    ]

    # Act
    result = list(extract_table(table, batch_size=2))

    # Assert - dependencies
    mock_connect.assert_called_once()
    mock_metadata.assert_called_once_with(table, mock_cursor)
    mock_select.assert_called_once_with(table, metadata)
    mock_arrow.assert_called_once_with(metadata)

    mock_cursor.execute.assert_called_once_with(expected_query)

    # Assert - batches and schema
    assert len(result) == 2

    assert result[0] == (
        expected_schema,
        [(1, "Customer A"), (2, "Customer B")],
    )

    assert result[1] == (
        expected_schema,
        [(3, "Customer C")],
    )

    assert sum(len(batch) for schema, batch in result) == 3

    assert mock_cursor.fetchmany.call_count == 3
    mock_cursor.fetchmany.assert_has_calls([
        mocker.call(2),
        mocker.call(2),
        mocker.call(2),
    ])

    mock_cursor.close.assert_called_once()
    mock_conn.close.assert_called_once()


def test_connection_closed_on_fetch_error(mocker):
    # Arrange
    mock_connect = mocker.patch("extraction.extract.connector")
    mocker.patch(
        "extraction.extract.get_table_metadata",
        return_value=[("CustomerID", "int", None, None)],
    )
    mocker.patch(
        "extraction.extract.build_select_query",
        return_value="SELECT CustomerID FROM Sales.Customers",
    )
    mocker.patch(
        "extraction.extract.build_arrow_schema",
        return_value=pa.schema([pa.field("CustomerID", pa.int32())]),
    )

    mock_conn = mock_connect.return_value
    mock_cursor = mock_conn.cursor.return_value

    mock_cursor.execute.return_value = mock_cursor
    mock_cursor.fetchmany.side_effect = RuntimeError("Database read failed")

    # Act
    with pytest.raises(RuntimeError, match="Database read failed"):
        list(extract_table("Sales.Customers"))

    # Assert
    mock_cursor.close.assert_called_once()
    mock_conn.close.assert_called_once()


def test_empty_table(mocker):
    # Arrange
    mock_connect = mocker.patch("extraction.extract.connector")

    mocker.patch(
        "extraction.extract.get_table_metadata",
        return_value=[("CustomerID", "int", None, None)],
    )
    mocker.patch(
        "extraction.extract.build_select_query",
        return_value="SELECT CustomerID FROM Sales.Customers",
    )
    mocker.patch(
        "extraction.extract.build_arrow_schema",
        return_value=pa.schema([pa.field("CustomerID", pa.int32())]),
    )

    mock_conn = mock_connect.return_value
    mock_cursor = mock_conn.cursor.return_value

    mock_cursor.execute.return_value = mock_cursor
    mock_cursor.fetchmany.return_value = []

    # Act
    result = list(extract_table("Sales.Customers"))

    # Assert
    assert result == []
    mock_cursor.fetchmany.assert_called_once_with(2500)
    mock_cursor.close.assert_called_once()
    mock_conn.close.assert_called_once()
