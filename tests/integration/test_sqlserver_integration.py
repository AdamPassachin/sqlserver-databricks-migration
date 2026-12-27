from extraction.sqlserver_connector import connector

def test_sqlserver_integration(local_env):

    conn = None
    cursor = None
    try: 
        conn = connector()
        cursor = conn.cursor()
        cursor.execute('SELECT 1')
        result = cursor.fetchone()[0]

        assert result == 1

    finally:
        if cursor is not None:
            cursor.close()
        if conn is not None:
            conn.close()
