import re


def validate_name(value: str) -> bool:
    return bool(value.strip())


def validate_phone(value: str) -> bool:
    pattern = r"^\+7\d{10}$"
    return bool(re.match(pattern, value.replace(" ", "").replace("-", "").replace("(", "").replace(")", "")))


def normalize_phone(value: str) -> str:
    digits = re.sub(r"\D", "", value)
    if digits.startswith("8") and len(digits) == 11:
        digits = "7" + digits[1:]
    if not digits.startswith("+"):
        digits = "+" + digits
    return digits


def validate_email(value: str) -> bool:
    pattern = r"^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+$"
    return bool(re.match(pattern, value.strip()))
