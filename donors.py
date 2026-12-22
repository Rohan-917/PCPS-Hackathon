"""Donor registration and contribution history."""


def add_donor(records, values):
    """Register a donor with a unique ID and validated contact details."""
    return records.change_master("donors", values)


def history(records, donor_id):
    """Return a donor's linked cash and item transactions."""
    donor = records.get_master("donors", donor_id)
    cash = [row for row in records.transactions["monetary_donations"] if row["donor_id"] == donor["donor_id"]]
    goods = [row for row in records.transactions["item_donations"] if row["donor_id"] == donor["donor_id"]]
    return donor, cash, goods
