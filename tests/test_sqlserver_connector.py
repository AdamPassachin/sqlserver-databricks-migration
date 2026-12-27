from extraction.sqlserver_connector import connector
import pytest


def test_missing_app_env(monkeypatch):
    monkeypatch.delenv('APP_ENV', raising=False)
    with pytest.raises(ValueError):
        connector()

def test_invalid_app_env(monkeypatch):
    monkeypatch.setenv('APP_ENV', 'locall')
    with pytest.raises(ValueError):
        connector()

def test_missing_sql_env(monkeypatch):
    monkeypatch.setenv('APP_ENV', 'prod')
    monkeypatch.setenv('SERVER', 'dummy')
    monkeypatch.setenv('DATABASE', 'dummy')
    monkeypatch.setenv('UID', 'DUMMY')
    monkeypatch.delenv('PWD', raising=False)
    with pytest.raises(ValueError, match='Missing required environment variable: PWD'):
        connector()

def test_invalid_cert_env(monkeypatch):
    monkeypatch.setenv('APP_ENV', 'prod')
    monkeypatch.setenv('SERVER', 'dummy')
    monkeypatch.setenv('DATABASE', 'dummy')
    monkeypatch.setenv('UID', 'dummy')
    monkeypatch.setenv('PWD','dummy')
    monkeypatch.setenv('TRUST_SERVER_CERTIFICATE','maybe')
    with pytest.raises(ValueError, match='Missing valid certificate configuration'):
        connector()

def test_wrong_cert_env(monkeypatch,mocker):
    monkeypatch.setenv('APP_ENV', 'prod')
    monkeypatch.setenv('SERVER', 'dummy')
    monkeypatch.setenv('DATABASE', 'dummy')
    monkeypatch.setenv('UID', 'dummy')
    monkeypatch.setenv('PWD','dummy')
    monkeypatch.setenv('TRUST_SERVER_CERTIFICATE','yes')
    mock_connect = mocker.patch('pyodbc.connect')
    with pytest.raises(ValueError, match='Certificate verification cannot be disabled outside local'):
        connector()
    mock_connect.assert_not_called()

def test_succesful_connection(monkeypatch,mocker):
    monkeypatch.setenv('APP_ENV', 'prod')
    monkeypatch.setenv('SERVER', 'dummy')
    monkeypatch.setenv('DATABASE', 'dummy')
    monkeypatch.setenv('UID', 'dummy')
    monkeypatch.setenv('PWD','dummy')
    monkeypatch.setenv('TRUST_SERVER_CERTIFICATE','no')

    mock_connect = mocker.patch('pyodbc.connect')
    conn = connector()
    assert mock_connect.return_value is conn
    mock_connect.assert_called_once()
    assert mock_connect.call_args.kwargs['timeout'] == 10
    expected_connection_string = (
        "DRIVER={ODBC Driver 18 for SQL Server};"
        "SERVER={dummy};"
        "DATABASE={dummy};"
        "UID={dummy};"
        "PWD={dummy};"
        "TrustServerCertificate=no;"
        "ENCRYPT=yes;"
    )
    assert mock_connect.call_args.args[0] == expected_connection_string

    


    