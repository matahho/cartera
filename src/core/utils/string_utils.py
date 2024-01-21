import re


def camel_case_to_snake_case(string):
    return re.sub(r'(?<!^)(?=[A-Z])', '_', string).lower()
