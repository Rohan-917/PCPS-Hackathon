"""Calculate received, distributed and available goods."""


def item_key(row):
    """Identify one stock balance by campaign, category and unit."""
    return row["campaign_id"], row["item_category"], row["unit"]


def stock(records):
    """Return stock totals keyed by campaign, item and unit."""
    balances = {}
    for row in records.transactions["item_donations"]:
        key = item_key(row)
        if key not in balances:
            balances[key] = {"received": 0, "distributed": 0, "available": 0}
        balances[key]["received"] += row["quantity"]
        balances[key]["available"] += row["quantity"]
    for row in records.transactions["distributions"]:
        key = item_key(row)
        balances[key]["distributed"] += row["quantity_distributed"]
        balances[key]["available"] -= row["quantity_distributed"]
    return balances


def view(records, campaign_id="", category="", out_of_stock=False):
    """Return inventory rows after applying optional filters."""
    if campaign_id:
        campaign_id = records.get_master("campaigns", campaign_id)["campaign_id"]
    rows = []
    balances = stock(records)
    for campaign, item, unit in sorted(balances):
        counts = balances[(campaign, item, unit)]
        if campaign_id and campaign != campaign_id:
            continue
        if category and item != category.strip().lower():
            continue
        if out_of_stock and counts["available"] != 0:
            continue
        rows.append((campaign, item, unit, counts["received"], counts["distributed"], counts["available"]))
    return rows
