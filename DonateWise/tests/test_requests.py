"""Beneficiary request recording and fulfillment."""

from requests import add_request, fulfillment, pending, request_by_id
from test_support import sample


def test_request_fulfillment_states():
    records = sample()
    assert fulfillment(records, request_by_id(records, "REQ01")) == (40, 0, "Fulfilled")
    assert fulfillment(records, request_by_id(records, "REQ02")) == (40, 60, "Partially Fulfilled")
    assert fulfillment(records, request_by_id(records, "REQ03")) == (0, 80, "Pending")
    assert len(pending(records)) == 10


def test_accept_a_new_request():
    records = sample()
    new = dict(request_by_id(records, "REQ01"))
    new["request_id"] = ""
    row = add_request(records, new)
    assert row["request_id"] == "REQ16"
    assert fulfillment(records, row) == (0, 40, "Pending")
