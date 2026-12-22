"""Validate staff input and values saved on disk."""

import re

from constants import CHOICES, DATES, QUANTITIES, SCALED


def text(value, label):
    """Return a nonblank single-line string."""
    if type(value) != str or not value.strip() or re.search(r"[\x00-\x1f\x7f]", value):
        raise ValueError(label + " must contain single-line text.")
    return value.strip()


def record_id(value):
    """Return a case-insensitive identifier, safe for use in receipt names."""
    value = text(value, "ID").upper()
    if not re.search(r"^[A-Z0-9][A-Z0-9_-]{0,23}$", value):
        raise ValueError("Use 1 to 24 letters, digits, hyphens or underscores for IDs.")
    return value


def phone(value):
    """Validate a phone number while preserving its leading digits."""
    value = text(value, "Phone number")
    if not re.search(r"^[+]?[0-9]{7,15}$", value):
        raise ValueError("Enter 7 to 15 phone digits with an optional leading plus.")
    return value


def email(value):
    """Check the basic shape of an email address."""
    value = text(value, "Email")
    pattern = r"^[A-Za-z0-9_+%-]+([.][A-Za-z0-9_+%-]+)*@[A-Za-z0-9]+([.-][A-Za-z0-9]+)*[.][A-Za-z]{2,}$"
    if not re.search(pattern, value):
        raise ValueError("Enter an email address such as name@example.org.")
    return value


def date_value(value):
    """Validate a YYYY-MM-DD date with Gregorian leap-year arithmetic."""
    value = text(value, "Date")
    if not re.search(r"^[0-9]{4}-[0-9]{2}-[0-9]{2}$", value):
        raise ValueError("Use YYYY-MM-DD for dates.")
    year, month, day = int(value[:4]), int(value[5:7]), int(value[8:])
    if year < 1 or month < 1 or month > 12:
        raise ValueError("Enter a valid calendar date.")
    days = [31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]
    if year % 400 == 0 or (year % 4 == 0 and year % 100 != 0):
        days[1] = 29
    if not 1 <= day <= days[month - 1]:
        raise ValueError("Enter a valid calendar date.")
    return value


def saved_number(value, label, minimum):
    """Require an integer in the supported numeric range."""
    if type(value) != int or not minimum <= value <= 99999999999999:
        raise ValueError(label + " must be a whole number between " + str(minimum) + " and 99999999999999.")
    return value


def whole(value, label, minimum=1):
    """Convert an entered whole number to an integer."""
    value = text(value, label)
    if not re.search(r"^[0-9]{1,14}$", value):
        raise ValueError(label + " must contain 1 to 14 digits.")
    return saved_number(int(value), label, minimum)


def scaled(value, label, minimum=1):
    """Convert a decimal amount to paise or hundredths of an hour.

    >>> scaled("250.50", "Donation")
    25050
    >>> scaled("12.5", "Hours")
    1250
    >>> scaled("0", "Target", 0)
    0
    """
    value = text(value, label)
    if not re.search(r"^[0-9]{1,12}([.][0-9]{1,2})?$", value):
        raise ValueError(label + " needs up to 12 whole digits and at most two decimal places.")
    parts = value.split(".")
    result = int(parts[0]) * 100
    if len(parts) == 2:
        result += int((parts[1] + "00")[:2])
    if result < minimum:
        raise ValueError(label + " must be positive.")
    return result


def decimal_text(value):
    """Format exact stored hundredths without floating-point conversion."""
    return str(value // 100) + "." + ("0" + str(value % 100))[-2:]


def choice(value, options, label):
    """Return the canonical spelling of a permitted choice."""
    value = text(value, label)
    for option in options:
        if value.lower() == option.lower():
            return option
    raise ValueError(label + " must be one of " + ", ".join(options) + ".")


def field_value(field, value):
    """Validate and normalize one field in its internal representation."""
    label = field.replace("_", " ").capitalize()
    if field in CHOICES:
        return choice(value, CHOICES[field], label)
    if field in DATES:
        return date_value(value)
    if field in SCALED or field in QUANTITIES:
        minimum = 0 if field == "target_amount" else 1
        return saved_number(value, label, minimum)
    if field[-3:] == "_id":
        return record_id(value)
    if field == "contact_number":
        return phone(value)
    if field == "email":
        return email(value)
    if field == "item_category":
        return text(value, label).lower()
    return text(value, label)


def record_values(fields, values):
    """Validate a complete record against its expected fields."""
    if type(values) != dict or set(values) != set(fields):
        raise ValueError("Expected these record fields: " + ", ".join(fields) + ".")
    record = {}
    for field in fields:
        record[field] = field_value(field, values[field])
    return record
