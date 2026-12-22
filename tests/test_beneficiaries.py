"""Beneficiary registration, editing and history."""

from beneficiaries import add_beneficiary, history
from models import Records, filter_master, search
from test_support import expect_invalid, sample


def test_beneficiary_register_search_update_filter_delete():
    records = Records()
    values = dict(sample().get_master("beneficiaries", "B01"))
    row = add_beneficiary(records, values)
    assert search(records, "beneficiaries", "b01") == [row]
    assert filter_master(records, "beneficiaries", "support_category", "education") == [row]
    values["location"] = "Fiction Lane"
    records.change_master("beneficiaries", values, update=True)
    assert records.get_master("beneficiaries", "B01")["location"] == "Fiction Lane"
    records.delete_master("beneficiaries", "B01")
    assert not records.masters["beneficiaries"]


def test_beneficiary_history_blocks_deletion():
    records = sample()
    person, requests, deliveries = history(records, "B01")
    assert person["beneficiary_id"] == "B01"
    assert len(requests) == 2
    assert len(deliveries) == 1
    expect_invalid(lambda: records.delete_master("beneficiaries", "B01"), "history")
