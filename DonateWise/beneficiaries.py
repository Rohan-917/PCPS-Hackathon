"""Beneficiary registration and distribution history."""


def add_beneficiary(records, values):
    """Register a beneficiary with a unique ID."""
    return records.change_master("beneficiaries", values)


def history(records, beneficiary_id):
    """Return the beneficiary and their requests and deliveries."""
    person = records.get_master("beneficiaries", beneficiary_id)
    identifier = person["beneficiary_id"]
    requests = [row for row in records.transactions["beneficiary_requests"] if row["beneficiary_id"] == identifier]
    deliveries = [row for row in records.transactions["distributions"] if row["beneficiary_id"] == identifier]
    return person, requests, deliveries
