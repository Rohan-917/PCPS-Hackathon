"""Distribution guards and resulting request and stock updates."""

from distribution import distribute
from inventory import stock, view
from requests import fulfillment, request_by_id
from test_support import expect_invalid, sample


def delivery():
    return {"distribution_id": "", "request_id": "REQ02", "beneficiary_id": "B02",
            "campaign_id": "C01", "volunteer_id": "V01", "date": "2026-06-20",
            "item_category": "books", "quantity_distributed": 60, "unit": "pieces"}


def test_distribution_saves_and_fulfills_remaining_request():
    records = sample()
    saved = distribute(records, delivery())
    assert saved["distribution_id"] == "DST16"
    assert stock(records)[("C01", "books", "pieces")]["available"] == 60
    assert fulfillment(records, request_by_id(records, "REQ02")) == (100, 0, "Fulfilled")


def test_distribution_rejections_preserve_stock_and_history():
    records = sample()
    before_stock = stock(records)
    before_history = records.transactions["distributions"][:]
    scenarios = (
        ("quantity_distributed", 125, "stock"), ("quantity_distributed", 61, "outstanding"),
        ("quantity_distributed", 0, "quantity"), ("beneficiary_id", "B99", "beneficiary"),
        ("beneficiary_id", "B01", "match"), ("volunteer_id", "V99", "volunteer"),
        ("volunteer_id", "V03", "assign"), ("request_id", "REQ99", "request"),
        ("unit", "grams", "match"), ("campaign_id", "C02", "match"), ("date", "2026-03-14", "request date"),
    )
    for field, invalid, message in scenarios:
        proposed = delivery()
        proposed[field] = invalid
        expect_invalid(lambda: distribute(records, proposed), message)
    assert stock(records) == before_stock
    assert records.transactions["distributions"] == before_history


def test_depleted_item_appears_out_of_stock():
    records = sample()
    distribute(records, delivery())
    second = delivery()
    second["request_id"] = "REQ03"
    second["beneficiary_id"] = "B01"
    distribute(records, second)
    assert view(records, out_of_stock=True) == [("C01", "books", "pieces", 200, 200, 0)]
