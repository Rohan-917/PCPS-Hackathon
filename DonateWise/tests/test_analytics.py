"""Cross-check analytics against known sample and empty cases."""

from analytics import (campaign_rankings, inventory_summary, monetary_breakdown, money_statistics,
                       ranking, request_summary, trends)
from models import Records
from test_support import sample


def test_monetary_totals_and_rankings():
    records = sample()
    assert money_statistics(records) == {"total": 5776500, "count": 30, "minimum": 90050,
                                         "maximum": 295050, "average": 192550}
    campaign, donor, categories = monetary_breakdown(records)
    assert campaign["C01"] == 825300
    assert sum(categories.values()) == 5776500
    assert ranking(donor)[:2] == [("D15", 505600), ("D14", 467600)]
    money, goods = campaign_rankings(records)
    assert [key for key, amount in money] == ["C05", "C04", "C03"]
    assert dict(goods)[("blankets", "pieces")] == [("C04", 140), ("C03", 80)]


def test_monthly_and_category_trends_and_inventory():
    records = sample()
    monthly, categories, combined, item_monthly, item_categories, item_pairs = trends(records)
    assert sorted(monthly) == ["2026-0" + str(month) for month in range(1, 7)]
    assert monthly["2026-02"] == 820250
    assert categories["Food Support"] == 990300
    assert combined[("2026-01", "Education")] == 90050
    assert item_monthly[("2026-01", "blankets", "pieces")] == 22
    assert item_categories[("Food Support", "rice", "grams")] == 40000
    assert item_pairs[("2026-01", "Food Support", "rice", "grams")] == 4000
    assert inventory_summary(records)[("blankets", "pieces")] == [220, 88, 132]


def test_pending_and_empty_analytics():
    counts, groups = request_summary(sample())
    assert counts == {"Pending": 5, "Partially Fulfilled": 5, "Fulfilled": 5}
    assert [row["request_id"] for row in groups["C01"]] == ["REQ02", "REQ03"]
    empty = Records()
    assert money_statistics(empty)["total"] == 0
    assert money_statistics(empty)["average"] is None
    assert campaign_rankings(empty) == ([], [])
    assert trends(empty) == ({}, {}, {}, {}, {}, {})


def test_campaign_ranking_handles_fewer_than_three():
    records = sample()
    records.transactions["monetary_donations"] = records.transactions["monetary_donations"][:2]
    assert campaign_rankings(records)[0] == [("C01", 199100)]
