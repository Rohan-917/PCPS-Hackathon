"""Verify report, chart and receipt generation with fictional data."""

from analytics import inventory_summary
from constants import MASTERS, TRANSACTIONS
from receipts import find_receipt, receipt_text, write_receipt
from reports import REPORTS, export_report, make_report, report_text
from storage import read_text
from test_support import sample
from visualization import CHARTS, generate_chart


def test_all_reports_display_and_export():
    records = sample()
    identifiers = {"contributions": "D01", "deliveries": "B01", "progress": "C01"}
    for name, title in REPORTS:
        sections = make_report(records, name, identifiers.get(name, ""))
        text = report_text(sections)
        assert sections[0][0] in text
        paths = export_report(sections, name, "tests/work")
        assert read_text(paths[0]) == text
        assert len(paths) == len(sections) + 1
        for path in paths[1:]:
            assert "," in read_text(path)
    assert "57765.00" in report_text(make_report(records, "overall"))
    assert "Pending" in report_text(make_report(records, "pending"))


def test_all_receipt_types():
    records = sample()
    for table, identifier, phrase in (("monetary_donations", "MD01", "900.50"),
                                      ("item_donations", "ID01", "20 pieces of books"),
                                      ("distributions", "DST01", "40 pieces of books")):
        row = find_receipt(records, table, identifier)
        text = receipt_text(records, table, row)
        assert identifier in text and phrase in text and "Application-generated record" in text
        assert read_text(write_receipt(records, table, row, "tests/work")) == text


def test_all_eight_chart_exports():
    records = sample()
    item = sorted(inventory_summary(records))[0]
    for index in range(1, len(CHARTS) + 1):
        path = generate_chart(records, index, item, "tests/work", show=False)
        with open(path, "rb") as file:
            assert file.read(8) == b"\x89PNG\r\n\x1a\n"


def test_fictional_sample_contains_all_required_counts():
    records = sample()
    assert [len(records.masters[table]) for table in MASTERS] == [15, 5, 10, 10]
    minimums = {"monetary_donations": 30, "item_donations": 20, "beneficiary_requests": 15,
                "distributions": 15, "volunteer_assignments": 1, "volunteer_hours": 1, "campaign_item_targets": 1}
    for table in TRANSACTIONS:
        assert len(records.transactions[table]) >= minimums[table]
