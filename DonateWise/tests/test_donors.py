"""Donor master management tests."""

from donors import add_donor
from models import Records, filter_master, search
from test_support import expect_invalid, sample


def example():
    return {"donor_id": "D01", "name": "Case Study Trust", "contact_number": "0000000001",
            "email": "case@example.org", "donor_category": "Organization"}


def test_register_search_filter_update_and_delete_donor():
    records = Records()
    saved = add_donor(records, example())
    assert search(records, "donors", "d01") == [saved]
    assert search(records, "donors", "study") == [saved]
    assert search(records, "donors", "unlisted") == []
    assert filter_master(records, "donors", "donor_category", "organization") == [saved]
    changed = dict(saved)
    changed["name"] = "Updated Trust"
    records.change_master("donors", changed, update=True)
    assert records.get_master("donors", "D01")["name"] == "Updated Trust"
    records.delete_master("donors", "d01")
    assert records.masters["donors"] == {}


def test_reject_duplicate_and_invalid_contact_details():
    records = Records()
    add_donor(records, example())
    expect_invalid(lambda: add_donor(records, example()), "duplicate")
    for field, value, error in (("email", "missing-domain", "email"), ("contact_number", "000ABC", "phone")):
        values = example()
        values["donor_id"] = "D02"
        values[field] = value
        expect_invalid(lambda: add_donor(records, values), error)


def test_referenced_donor_and_history_are_preserved():
    records = sample()
    expect_invalid(lambda: records.delete_master("donors", "D01"), "history")
    row = dict(records.get_master("donors", "D01"))
    row["name"] = "New donor name"
    records.change_master("donors", row, update=True)
    assert records.transactions["monetary_donations"][0]["donor_id"] == "D01"
