
from extraction.extract import extract_table
from extraction.sqlserver_connector import connector


def test_extract_integration(local_env):
    test_table = "Sales.Customers"

    # Act - Extract actual rows
    batches = extract_table(test_table)
    actual = sum(len(batch) for schema, batch in batches)

    # Arrange - Get expected row count from SQL Server
    conn = None
    cursor = None

    try:
        conn = connector()
        cursor = conn.cursor()

        cursor.execute("SELECT COUNT(*) FROM Sales.Customers")
        expected = cursor.fetchone()[0]

        # Assert
        assert actual == expected

    finally:
        if cursor is not None:
            cursor.close()
        if conn is not None:
            conn.close()
