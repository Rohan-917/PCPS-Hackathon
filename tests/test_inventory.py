"""Inventory accounting and grouping tests."""

from donations import record_donation
from inventory import stock, view
from models import Records
from test_support import sample


def test_empty_inventory():
    assert stock(Records()) == {}
    assert view(Records(), out_of_stock=True) == []


def test_stock_separates_campaigns_and_units():
    records = sample()
    quantities = stock(records)
    assert quantities[("C01", "books", "pieces")] == {"received": 200, "distributed": 80, "available": 120}
    assert quantities[("C03", "blankets", "pieces")]["available"] == 48
    assert quantities[("C04", "blankets", "pieces")]["available"] == 84
    row = dict(records.transactions["item_donations"][4])
    row["item_donation_id"] = "ID21"
    row["unit"] = "kilograms"
    row["quantity"] = 4
    record_donation(records, "item_donations", row)
    quantities = stock(records)
    assert quantities[("C02", "rice", "kilograms")]["available"] == 4
    assert quantities[("C02", "rice", "grams")]["available"] == 24000
    assert len(view(records, campaign_id="C02", category="Rice")) == 2
