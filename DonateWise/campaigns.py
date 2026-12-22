"""Campaign registration, targets and separate progress figures."""

from inventory import item_key
from validation import record_id


def add_campaign(records, values):
    """Create a campaign and validate its dates and monetary target."""
    return records.change_master("campaigns", values)


def set_item_target(records, values, replace=True):
    """Set a positive target for one item and unit in a campaign."""
    table = "campaign_item_targets"
    target = records.transaction(table, values)
    records.get_master("campaigns", target["campaign_id"])
    rows = records.transactions[table][:]
    for index in range(len(rows)):
        if item_key(rows[index]) == item_key(target):
            if not replace:
                raise ValueError("Duplicate item target.")
            rows[index] = target
            records.publish_transactions(table, rows)
            return target
    return records.add_transaction(table, target)


def achievement(received, target):
    """Return an uncapped percentage or None when no target applies."""
    if not target:
        return None
    return received * 100 / target


def progress(records, campaign_id):
    """Return monetary and item progress for one campaign."""
    campaign = records.get_master("campaigns", record_id(campaign_id))
    campaign_id = campaign["campaign_id"]
    money = filter(lambda row: row["campaign_id"] == campaign_id, records.transactions["monetary_donations"])
    received = sum(map(lambda row: row["amount"], money))
    items = {}
    for row in records.transactions["item_donations"]:
        if row["campaign_id"] == campaign_id:
            key = (row["item_category"], row["unit"])
            items[key] = items.get(key, 0) + row["quantity"]
    targets = {}
    for row in records.transactions["campaign_item_targets"]:
        if row["campaign_id"] == campaign_id:
            targets[(row["item_category"], row["unit"])] = row["target_quantity"]
    item_progress = []
    for category, unit in sorted(set(items) | set(targets)):
        amount = items.get((category, unit), 0)
        target = targets.get((category, unit), 0)
        item_progress.append((category, unit, target, amount, achievement(amount, target)))
    target = campaign["target_amount"]
    return campaign, received, achievement(received, target), item_progress
