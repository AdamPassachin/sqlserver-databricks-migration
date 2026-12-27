from extraction.schema import build_select_query

def test_schema(mocker):

    # Arrange
    mock_cursor = mocker.Mock()

    table = 'Sales.Customers'

    expected_metadata = [
        ("CustomerID", "int"),
        ("CustomerName", "nvarchar"),
        ("DeliveryLocation", "geography")
    ]

    mock_cursor.fetchall.return_value = expected_metadata

    # Act
    result = build_select_query(table, mock_cursor)

    # Assert
    mock_cursor.fetchall.assert_called_once()
    mock_cursor.execute.assert_called_once()

    assert mock_cursor.execute.call_args.args[1] == ('Customers', 'Sales')
    assert result == 'SELECT CustomerID,CustomerName,DeliveryLocation.STAsText() AS DeliveryLocation FROM Sales.Customers'
