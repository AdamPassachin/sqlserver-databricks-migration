from extraction.sqlserver_connector import connector
from extraction.schema import get_table_metadata, build_select_query, build_arrow_schema
from dotenv import load_dotenv

allowed_tables = [
    'Sales.Customers',
    'Sales.Orders',
    'Warehouse.StockItems',
    'Sales.OrderLines'
]

def extract_table(table: str, batch_size: int = 2500):

    if table not in allowed_tables:
        raise ValueError(f'{table} is not a valid entry')

    if batch_size <= 0:
        raise ValueError(f'{batch_size} is not a valid entry')
    

    conn = None
    cursor = None

    try:
        conn = connector()
        cursor = conn.cursor()

        metadata = get_table_metadata(table, cursor)
        extract_query = build_select_query(table, metadata)
        arrow_schema = build_arrow_schema(metadata)
        query = cursor.execute(extract_query)
        
        while True:
            batch = query.fetchmany(batch_size)
            if not batch:
                break
            yield arrow_schema, batch

    finally:
        if cursor is not None:
            cursor.close()
        if conn is not None:
            conn.close()

if __name__ == "__main__":
    load_dotenv(override=True)

        


