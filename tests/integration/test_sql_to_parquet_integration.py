from loading.parquet_writer import extract_to_parquet
from extraction.extract import connector
import pyarrow.parquet as pq
import pyarrow as pa

def test_sql_to_parquet_integration(local_env, tmp_path):

    table = 'Sales.Customers'
    output_path = tmp_path / 'customers_test.parquet'



    extract_to_parquet(table,output_path)

    assert output_path.exists()

    parquet_file = pq.ParquetFile(output_path)
    actual_count = parquet_file.metadata.num_rows

    cursor = None
    conn = None
    try: 
        conn = connector()
        cursor = conn.cursor()
        cursor.execute('SELECT COUNT(*) FROM Sales.Customers')
        expected_count = cursor.fetchone()[0]
    finally:
        if cursor is not None:
            cursor.close()
        if conn is not None:
            conn.close()

    assert actual_count == expected_count

    schema = parquet_file.schema_arrow

    assert schema.field("CustomerID").type == pa.int32()
    assert schema.field("CustomerName").type == pa.string()
    assert schema.field("CreditLimit").type == pa.decimal128(18,2)
    assert schema.field("ValidFrom").type == pa.timestamp('us')
    assert schema.field("DeliveryLocation").type == pa.string()





    
