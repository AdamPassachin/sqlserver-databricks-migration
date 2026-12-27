from extraction.extract import extract_table
import pytest


def test_invalid_extract_table(mocker):
    test_query = 'Sales.Customers; DROP TABLE Sales.Orders'
    mock_connect = mocker.patch('extraction.extract.connector')

    with pytest.raises(ValueError):
        list(extract_table(test_query))

    mock_connect.assert_not_called()


def test_valid_extract_table(mocker):
    # Arrange
    test_table = 'Sales.Customers'
    expected_query = 'SELECT CustomerID,CustomerName FROM Sales.Customers'

    mock_connect = mocker.patch('extraction.extract.connector')
    mock_schema = mocker.patch('extraction.extract.build_select_query')

    mock_conn = mock_connect.return_value
    mock_cursor = mock_conn.cursor.return_value

    mock_schema.return_value = expected_query

    mock_cursor.execute.return_value = mock_cursor
    mock_cursor.fetchmany.side_effect = [
        [(1, 'Customer A'), (2, 'Customer B')],
        [(3, 'Customer C')],
        []
    ]

    # Act
    result = list(extract_table(test_table, batch_size=2))

    # Assert
    mock_connect.assert_called_once()
    mock_schema.assert_called_once_with(test_table, mock_cursor)

    mock_cursor.execute.assert_called_once_with(expected_query)

    assert len(result) == 2
    assert sum(len(batch) for batch in result) == 3

    assert mock_cursor.fetchmany.call_count == 3
    mock_cursor.close.assert_called_once()
    mock_conn.close.assert_called_once()