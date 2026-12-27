import pyarrow as pa
import pyarrow.parquet as pq
from extraction.extract import extract_table

def convert_batch_to_arrow(columns, batch, schema=None):
    data = dict(zip(columns, zip(*batch)))
    arrow_table = pa.table(data,schema=schema)

    return arrow_table


def extract_to_parquet(table_name, output_path, batch_size = 2500):
    writer = None

    try: 
        for arrow_schema, batch in extract_table(table_name,batch_size=batch_size):
            arrow_table = convert_batch_to_arrow(arrow_schema.names, batch, schema=arrow_schema)

            if writer is None:
                writer = pq.ParquetWriter(output_path, schema=arrow_schema)

            writer.write_table(arrow_table)

    finally:
        if writer is not None:
            writer.close()


if __name__ == "__main__":
    from dotenv import load_dotenv
    load_dotenv(override=True)
    output_path = "customers.parquet"
    extract_to_parquet('Sales.Customers', output_path)
