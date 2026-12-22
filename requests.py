"""Beneficiary requests and derived fulfillment."""


def add_request(records, values):
    """Record a positive request linked to a beneficiary and campaign."""
    table = "beneficiary_requests"
    row = records.transaction(table, values)
    records.get_master("beneficiaries", row["beneficiary_id"])
    records.get_master("campaigns", row["campaign_id"])
    return records.add_transaction(table, row)


def request_by_id(records, request_id):
    """Return a stored request by ID."""
    for row in records.transactions["beneficiary_requests"]:
        if request_id == row["request_id"]:
            return row
    raise ValueError("Unknown request ID: " + request_id)


def fulfillment(records, row):
    """Return fulfilled quantity, remaining quantity and request status."""
    delivered = 0
    for delivery in records.transactions["distributions"]:
        if delivery["request_id"] == row["request_id"]:
            delivered += delivery["quantity_distributed"]
    remaining = row["quantity_required"] - delivered
    if remaining == 0:
        status = "Fulfilled"
    elif delivered == 0:
        status = "Pending"
    else:
        status = "Partially Fulfilled"
    return delivered, remaining, status


def pending(records):
    """Return requests that still need goods."""
    return list(filter(lambda row: fulfillment(records, row)[1] > 0,
                       records.transactions["beneficiary_requests"]))
