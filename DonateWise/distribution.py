"""Validate and record the release of donated goods."""

from inventory import item_key, stock
from requests import fulfillment, request_by_id
from volunteers import require_assignment


def validate_distribution(records, values):
    """Check all links, chronology, available stock and outstanding need."""
    row = records.transaction("distributions", values)
    records.get_master("beneficiaries", row["beneficiary_id"])
    records.get_master("campaigns", row["campaign_id"])
    request = request_by_id(records, row["request_id"])
    if row["beneficiary_id"] != request["beneficiary_id"] or item_key(row) != item_key(request):
        raise ValueError("Beneficiary, campaign, item and unit must match the request.")
    if row["date"] < request["request_date"]:
        raise ValueError("Distribution cannot precede the request date.")
    require_assignment(records, row)
    balances = stock(records)
    key = item_key(row)
    quantity = row["quantity_distributed"]
    if key not in balances or quantity > balances[key]["available"]:
        raise ValueError("Insufficient stock in this campaign, item category and unit.")
    if quantity > fulfillment(records, request)[1]:
        raise ValueError("Quantity exceeds the outstanding request.")
    return row


def distribute(records, values):
    """Save a validated delivery and return its record."""
    row = validate_distribution(records, values)
    return records.add_transaction("distributions", row)
