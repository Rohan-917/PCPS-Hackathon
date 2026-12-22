"""Donation validation and exact recorded values."""

from donations import record_donation
from test_support import expect_invalid, sample


def test_monetary_donation_and_auto_id():
    records = sample()
    row = {"donation_id": "", "donor_id": "D01", "campaign_id": "C01",
           "amount": 25050, "date": "2026-06-30", "payment_mode": "UPI"}
    saved = record_donation(records, "monetary_donations", row)
    assert saved["donation_id"] == "MD31"
    assert records.transactions["monetary_donations"][-1]["amount"] == 25050
    row["donation_id"] = "md31"
    expect_invalid(lambda: record_donation(records, "monetary_donations", row), "duplicate")


def test_invalid_monetary_references_and_values_leave_history_unchanged():
    records = sample()
    table = "monetary_donations"
    original = records.transactions[table][:]
    values = dict(original[0])
    values["donation_id"] = "MD31"
    for field, invalid, error in (("amount", 0, "amount"), ("amount", -50, "amount"),
                                  ("donor_id", "D99", "donor"), ("campaign_id", "C99", "campaign")):
        proposed = dict(values)
        proposed[field] = invalid
        expect_invalid(lambda: record_donation(records, table, proposed), error)
    assert records.transactions[table] == original


def test_item_donation_quantity_must_be_positive():
    records = sample()
    table = "item_donations"
    values = dict(records.transactions[table][0])
    values["item_donation_id"] = "ID21"
    values["quantity"] = 0
    expect_invalid(lambda: record_donation(records, table, values), "quantity")
    values["quantity"] = 7
    assert record_donation(records, table, values)["quantity"] == 7
