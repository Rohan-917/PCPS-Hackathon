"""Monetary and item donation recording."""


def record_donation(records, table, values):
    """Record a positive donation against an existing donor and campaign."""
    if table not in ("monetary_donations", "item_donations"):
        raise ValueError("Choose monetary or item donations.")
    row = records.transaction(table, values)
    records.get_master("donors", row["donor_id"])
    records.get_master("campaigns", row["campaign_id"])
    return records.add_transaction(table, row)
