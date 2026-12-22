"""Input validation and exact formatting tests."""

from validation import date_value, decimal_text, email, phone, record_id, scaled, whole
from test_support import expect_invalid


def test_exact_paise_and_hours():
    assert scaled("250.50", "Donation") == 25050
    assert scaled("1.1", "Hours") == 110
    assert decimal_text(1) == "0.01"
    assert decimal_text(25050) == "250.50"


def test_reject_invalid_numbers():
    for value in ("0", "-1", "1.001", "nothing", "1e2", "NaN"):
        expect_invalid(lambda: scaled(value, "Amount"), "Amount")
    for value in ("-1", "0", "2.5"):
        expect_invalid(lambda: whole(value, "Quantity"), "Quantity")


def test_calendar_boundaries():
    assert date_value("2024-02-29") == "2024-02-29"
    for value in ("1900-02-29", "2026-02-29", "2026-04-31", "0000-01-01", "2026-1-01", "2026-13-01"):
        expect_invalid(lambda: date_value(value), "date")


def test_valid_id_phone_and_email():
    assert phone("+001234567") == "+001234567"
    assert email("donor+label@example.org") == "donor+label@example.org"
    assert record_id(" d-12 ") == "D-12"
    expect_invalid(lambda: record_id("../ABC"), "ID")
