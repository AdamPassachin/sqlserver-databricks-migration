from pyspark import pipelines as dp
from pyspark.sql.functions import current_timestamp, col, lit

SOURCE_PATH = (
    "abfss://landing@stgmigrationdev01.dfs.core.windows.net/sales/"
)

@dp.table(name='customers', table_properties = {'delta.feature.timestampNtz' : 'supported'})
def customers_ingested():
    df= (
        spark.readStream
        .format('cloudFiles')
        .option('cloudFiles.format', 'parquet')
        .load(SOURCE_PATH)
    )

    df = df.withColumn("ingested_at", current_timestamp())
    df = df.withColumn("source_file", col("_metadata.file_path"))
    df = df.withColumn("source_system", lit('sql_server'))
    return df
