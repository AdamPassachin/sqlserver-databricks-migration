import pyodbc
import os
from dotenv import load_dotenv
from utils.odbc_naming import escape_odbc_value

def connector():
    """
        This function creates a ODBC connector to SQL server and returns it.
    """

    # Fetch application environment
    app_env = os.getenv('APP_ENV')
    if not app_env:
        raise ValueError('Missing application environment')

    if app_env not in ('local', 'dev', 'qa','prod'):
        raise ValueError('Invalid application environment')

    if app_env == 'local':
        load_dotenv()

    config = {}

    for env in ('SERVER', 'DATABASE','UID','PWD'):       
        env_value = os.getenv(env)
        if not env_value:
            raise ValueError(f'Missing required environment variable: {env}')
        config[env] = env_value

    cert = os.getenv('TRUST_SERVER_CERTIFICATE','no')
    if cert not in ('yes', 'no'):
        raise ValueError('Missing valid certificate configuration')
    if app_env != 'local' and cert == 'yes':
        raise ValueError('Certificate verification cannot be disabled outside local')

    # Establish ODBC cconnector
    conn = pyodbc.connect(
    "DRIVER={ODBC Driver 18 for SQL Server};"
    f"SERVER={escape_odbc_value(config['SERVER'])};"
    f"DATABASE={escape_odbc_value(config['DATABASE'])};"
    f"UID={escape_odbc_value(config['UID'])};"
    f"PWD={escape_odbc_value(config['PWD'])};"
    f"TrustServerCertificate={cert};"
    "ENCRYPT=yes;",
    timeout=10
    )
        
    return conn