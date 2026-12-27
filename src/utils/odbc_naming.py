def escape_odbc_value(name: str):
    """
        This is a helper function that applies ODBC rules to connection-string values.
        Args:
            - connection string value
    """
    new_name = name.replace('}', '}}')
    return f'{{{new_name}}}'

