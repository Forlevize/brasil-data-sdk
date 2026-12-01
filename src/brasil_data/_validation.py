import re
from datetime import date


def cnpj_code(value):
    if not isinstance(value, str):
        raise ValueError("CNPJ must be a string to preserve leading zeros")
    code = value.upper().translate(str.maketrans("", "", "./-"))
    if not re.fullmatch(r"[A-Z0-9]{12}[0-9]{2}", code):
        raise ValueError("CNPJ must contain 14 characters, with two final digits")
    return code


def cep_code(value):
    if not isinstance(value, str):
        raise ValueError("CEP must be a string to preserve leading zeros")
    if not re.fullmatch(r"[0-9]{5}-?[0-9]{3}", value):
        raise ValueError("CEP must contain eight digits")
    return value.replace("-", "")


def positive(value, name):
    if type(value) is not int or value < 1:
        raise ValueError(f"{name} must be a positive integer")
    return value


def iso_date(value):
    if not isinstance(value, str) or not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", value):
        raise ValueError("date must be YYYY-MM-DD")
    return date.fromisoformat(value)
