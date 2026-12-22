"""Reusable monetary, donated goods, request and service analytics."""

from functools import reduce

from inventory import stock
from requests import fulfillment, pending


def totals(rows, group_field, value_field):
    """Sum one numeric field by a grouping field."""
    result = {}
    for row in rows:
        group = row[group_field]
        result[group] = result.get(group, 0) + row[value_field]
    return result


def money_statistics(records):
    """Return exact total and descriptive statistics in paise."""
    rows = records.transactions["monetary_donations"]
    amounts = list(map(lambda row: row["amount"], rows))
    total = reduce(lambda current, amount: current + amount, amounts, 0)
    minimum = maximum = average = None
    if amounts:
        # Core management and Python analytics remain usable without NumPy.
        try:
            import numpy as np
        except ImportError:
            minimum, maximum, average = min(amounts), max(amounts), total / len(amounts)
        else:
            values = np.array(amounts)
            minimum, maximum, average = int(np.min(values)), int(np.max(values)), float(np.mean(values))
    return {"total": total, "count": len(amounts), "minimum": minimum, "maximum": maximum, "average": average}


def monetary_breakdown(records):
    """Return monetary totals by campaign, donor and donor category."""
    rows = records.transactions["monetary_donations"]
    by_campaign = totals(rows, "campaign_id", "amount")
    by_donor = totals(rows, "donor_id", "amount")
    by_category = {}
    for donor_id, amount in by_donor.items():
        category = records.masters["donors"][donor_id]["donor_category"]
        by_category[category] = by_category.get(category, 0) + amount
    return by_campaign, by_donor, by_category


def ranking(grouped_totals):
    """Order contributors by descending amount with IDs breaking ties."""
    return sorted(grouped_totals.items(), key=lambda pair: (-pair[1], pair[0]))


def group_items(rows, field):
    """Group item quantities separately for each category and unit."""
    groups = {}
    for row in rows:
        key = (row["item_category"], row["unit"])
        if key not in groups:
            groups[key] = {}
        group = row[field]
        groups[key][group] = groups[key].get(group, 0) + row["quantity"]
    return groups


def campaign_rankings(records):
    """Return top three campaigns in money and in each compatible item group."""
    money = ranking(monetary_breakdown(records)[0])[:3]
    items = group_items(records.transactions["item_donations"], "campaign_id")
    return money, [(key, ranking(items[key])[:3]) for key in sorted(items)]


def inventory_summary(records):
    """Aggregate received, distributed and available goods by item and unit."""
    grouped = {}
    for key, counts in stock(records).items():
        pair = (key[1], key[2])
        if pair not in grouped:
            grouped[pair] = [0, 0, 0]
        grouped[pair][0] += counts["received"]
        grouped[pair][1] += counts["distributed"]
        grouped[pair][2] += counts["available"]
    return grouped


def request_summary(records):
    """Count fulfillment statuses and return open requests by campaign."""
    statuses = {"Pending": 0, "Partially Fulfilled": 0, "Fulfilled": 0}
    for row in records.transactions["beneficiary_requests"]:
        statuses[fulfillment(records, row)[2]] += 1
    groups = {}
    for row in pending(records):
        campaign = row["campaign_id"]
        if campaign not in groups:
            groups[campaign] = []
        groups[campaign].append(row)
    return statuses, groups


def trends(records):
    """Group money and quantities by month, category and month-category."""
    monthly, by_category, month_category = {}, {}, {}
    goods_monthly, goods_category, goods_month_category = {}, {}, {}
    for row in records.transactions["monetary_donations"]:
        month = row["date"][:7]
        category = records.masters["campaigns"][row["campaign_id"]]["category"]
        amount = row["amount"]
        monthly[month] = monthly.get(month, 0) + amount
        by_category[category] = by_category.get(category, 0) + amount
        key = (month, category)
        month_category[key] = month_category.get(key, 0) + amount
    for row in records.transactions["item_donations"]:
        month = row["date"][:7]
        category = records.masters["campaigns"][row["campaign_id"]]["category"]
        item, unit = row["item_category"], row["unit"]
        quantity = row["quantity"]
        for group, key in ((goods_monthly, (month, item, unit)), (goods_category, (category, item, unit)),
                           (goods_month_category, (month, category, item, unit))):
            group[key] = group.get(key, 0) + quantity
    return monthly, by_category, month_category, goods_monthly, goods_category, goods_month_category
