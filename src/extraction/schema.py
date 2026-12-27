import pyarrow as pa

def build_select_query(table: str, metadata):
    schema_name, table_name = table.split('.')
    select_columns = []
    
    for column in metadata:
        column_name = column[0]
        data_type = column[1]
        if data_type != 'geography':
            select_columns.append(column_name)
        else:
            expression = column[0] + f'.STAsText() AS {column_name}'
            select_columns.append(expression)

    columns = ','.join(select_columns)
    complete_query = f'SELECT {columns} FROM {schema_name}.{table_name}'
    return complete_query

def get_table_metadata(table: str, cursor):
    schema_name, table_name = table.split('.')
    
    cursor.execute(
        """
        SELECT COLUMN_NAME, DATA_TYPE, NUMERIC_PRECISION, NUMERIC_SCALE
        FROM INFORMATION_SCHEMA.COLUMNS
        WHERE TABLE_NAME = ? 
        AND 
        TABLE_SCHEMA = ?
        ORDER BY ORDINAL_POSITION """,
        (table_name,schema_name)
    )
    metadata = cursor.fetchall()
    if not metadata:
        raise ValueError('No metadata extracted')

    return metadata


def sql_to_arrow_type(data_type, precision=None, scale=None):

    data_type = data_type.lower()

    if data_type == 'int':
        return pa.int32()

    elif data_type == 'bigint':
        return pa.int64()

    elif data_type == 'smallint':
        return pa.int16()

    elif data_type == 'tinyint':
        return pa.uint8()

    elif data_type in ('nvarchar', 'varchar', 'char', 'nchar'):
        return pa.string()

    elif data_type in ('decimal', 'numeric'):
        if precision is None or scale is None:
            raise ValueError('Decimal precision and scale are required')
        return pa.decimal128(int(precision), int(scale))

    elif data_type == 'bit':
        return pa.bool_()

    elif data_type == 'date':
        return pa.date32()

    elif data_type in ('datetime', 'datetime2', 'smalldatetime'):
        return pa.timestamp('us')

    elif data_type == 'geography':
        return pa.string()

    else:
        raise ValueError(f'Unsupported SQL Server data type: {data_type}')

def build_arrow_schema(metadata):
    fields = []

    for column in metadata:
        column_name = column[0]
        data_type = column[1]
        precision = column[2]
        scale = column[3]

        arrow_type = sql_to_arrow_type(data_type, precision, scale)

        field = pa.field(column_name, arrow_type)
        fields.append(field)
    return pa.schema(fields)

        

    