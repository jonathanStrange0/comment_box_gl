import re


def sanitize_dollar_value(dollar_value):
    if dollar_value is None:
        return None
    # Remove all characters except digits, period, and comma
    sanitized_value = re.sub(r'[^0-9.,]', '', dollar_value)

    # Remove any leading or trailing commas or periods
    sanitized_value = sanitized_value.strip(',.')

    # Remove any commas followed by a period and replace with just a period
    sanitized_value = sanitized_value.replace(',', '').replace('.', '.', 1)

    return sanitized_value
