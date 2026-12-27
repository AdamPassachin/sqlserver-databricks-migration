import pyodbc



def extractor():
    ## Creates a ODBC connection object
    conn = pyodbc.connect(
        "DRIVER={ODBC Driver 18 for SQL Server};"
        "SERVER=localhost;"
        "PORT=1433"
        "DATABASE=WideWorldImporters;"
        "UID=svc_lakeflow_ingestion;"
        "PWD=mypassword;"
    )
    if not conn:
        return

    



