"""Campaign fields and monetary and item achievement."""

from campaigns import achievement, add_campaign, progress, set_item_target
from models import Records
from test_support import expect_invalid, sample


def test_campaign_validation():
    records = Records()
    values = dict(sample().get_master("campaigns", "C01"))
    assert add_campaign(records, values)["campaign_id"] == "C01"
    for field, bad, message in (("end_date", "2025-01-01", "end date"),
                                ("category", "Other", "category"),
                                ("target_amount", -10, "target amount")):
        different = dict(values)
        different["campaign_id"] = "C06"
        different[field] = bad
        expect_invalid(lambda: add_campaign(records, different), message)


def test_achievement_uncapped_and_zero_target():
    assert achievement(25, 100) == 25
    assert achievement(150, 100) == 150
    assert achievement(0, 0) is None
    assert achievement(20, None) is None
    records = sample()
    assert progress(records, "C01")[2] > 100
    assert progress(records, "C05")[2] is None
    assert progress(records, "C01")[3][0][4] == 125


def test_set_item_target_and_preserve_goods_progress():
    records = sample()
    values = {"campaign_id": "C01", "item_category": "Books", "unit": "pieces", "target_quantity": 400}
    set_item_target(records, values)
    assert progress(records, "C01")[3] == [("books", "pieces", 400, 200, 50)]
    expect_invalid(lambda: records.delete_master("campaigns", "C01"), "history")
