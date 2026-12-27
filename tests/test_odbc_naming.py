from utils.odbc_naming import escape_odbc_value

def test_escape_odbc_value():

    assert escape_odbc_value('hello;world') == '{hello;world}'

