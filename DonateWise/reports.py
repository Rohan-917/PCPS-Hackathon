"""Prepare report sections for console, CSV and plain-text output."""

import csv

from analytics import inventory_summary, money_statistics
from beneficiaries import history as beneficiary_history
from campaigns import progress
from constants import REPORT_FOLDER
from donors import history as donor_history
from inventory import view
from requests import fulfillment, pending
from validation import decimal_text
from volunteers import participation

REPORTS = (
    ("contributions", "Donor contribution history"),
    ("deliveries", "Beneficiary distribution report"),
    ("progress", "Campaign progress"),
    ("inventory", "Inventory"),
    ("pending", "Pending requests"),
    ("participation", "Volunteer participation"),
    ("overall", "Overall charity report"),
)


def percentage(value):
    """Format an achievement percentage for a report."""
    if value is None:
        return "Not applicable"
    return decimal_text(int(value * 100 + 0.5)) + "%"


def profile(row):
    """Render a named record as field and value rows."""
    return [(key.replace("_", " "), value) for key, value in row.items()]


def donor_report(records, identifier):
    """Return linked donor contributions with campaign details."""
    donor, cash, goods = donor_history(records, identifier)
    campaigns = records.masters["campaigns"]
    cash_rows = [(r["donation_id"], r["date"], r["campaign_id"], campaigns[r["campaign_id"]]["campaign_name"],
                  decimal_text(r["amount"]), r["payment_mode"]) for r in cash]
    item_rows = [(r["item_donation_id"], r["date"], r["campaign_id"], campaigns[r["campaign_id"]]["campaign_name"],
                  r["item_category"], r["quantity"], r["unit"]) for r in goods]
    return [
        ("Donor", ("Field", "Value"), profile(donor)),
        ("Monetary donations", ("ID", "Date", "Campaign ID", "Campaign", "Amount (Rs.)", "Mode"), cash_rows),
        ("Item donations", ("ID", "Date", "Campaign ID", "Campaign", "Item", "Quantity", "Unit"), item_rows),
    ]


def request_rows(records, requests):
    """Format each request with its beneficiary and fulfillment totals."""
    rows = []
    for request in requests:
        delivered, remaining, status = fulfillment(records, request)
        beneficiary = records.masters["beneficiaries"][request["beneficiary_id"]]
        rows.append((request["request_id"], request["request_date"], request["beneficiary_id"],
                     beneficiary["name"], request["campaign_id"], request["item_category"], request["unit"],
                     request["quantity_required"], delivered, remaining, status))
    return rows


REQUEST_COLUMNS = ("Request ID", "Date", "Beneficiary ID", "Beneficiary", "Campaign", "Item", "Unit",
                   "Requested", "Delivered", "Remaining", "Status")


def beneficiary_report(records, identifier):
    """Return the beneficiary's requested, delivered and remaining goods."""
    person, requests, deliveries = beneficiary_history(records, identifier)
    rows = [(r["distribution_id"], r["date"], r["request_id"], r["campaign_id"], r["item_category"],
             r["quantity_distributed"], r["unit"], r["volunteer_id"]) for r in deliveries]
    return [
        ("Beneficiary", ("Field", "Value"), profile(person)),
        ("Requests", REQUEST_COLUMNS, request_rows(records, requests)),
        ("Delivery history", ("ID", "Date", "Request", "Campaign", "Item", "Quantity", "Unit", "Volunteer"), rows),
    ]


def campaign_report(records, identifier):
    """Return a campaign profile followed by money, item and service progress."""
    campaign, received, percent, items = progress(records, identifier)
    target = campaign["target_amount"]
    details = [(key, value) for key, value in profile(campaign) if key != "target amount"]
    assigned, active, hours = participation(records, campaign["campaign_id"])
    return [
        ("Campaign", ("Field", "Value"), details),
        ("Monetary progress", ("Target (Rs.)", "Received (Rs.)", "Achievement"),
         [(decimal_text(target), decimal_text(received), percentage(percent))]),
        ("Item progress", ("Item", "Unit", "Target", "Received", "Achievement"),
         [(item, unit, quantity, received_qty, percentage(pct)) for item, unit, quantity, received_qty, pct in items]),
        ("Volunteer participation", ("Assigned", "Participated", "Hours"), [(assigned, active, decimal_text(hours))]),
    ]


def volunteer_report(records, identifier=""):
    """Show each volunteer and their assignments and recorded activities."""
    volunteers = records.masters["volunteers"]
    selected = volunteers.values()
    if identifier:
        selected = [records.get_master("volunteers", identifier)]
    assignments, activities, summary = [], [], []
    for volunteer in selected:
        volunteer_id = volunteer["volunteer_id"]
        hours = 0
        for row in records.transactions["volunteer_assignments"]:
            if row["volunteer_id"] == volunteer_id:
                assignments.append((volunteer_id, row["assignment_id"], row["campaign_id"], row["assignment_date"]))
        for row in records.transactions["volunteer_hours"]:
            if row["volunteer_id"] == volunteer_id:
                hours += row["hours_worked"]
                activities.append((volunteer_id, row["activity_id"], row["campaign_id"],
                                   row["date"], decimal_text(row["hours_worked"])))
        summary.append((volunteer_id, volunteer["name"], volunteer["skill_category"],
                        volunteer["availability"], decimal_text(hours)))
    return [
        ("Volunteers", ("ID", "Name", "Skill", "Availability", "Total hours"), summary),
        ("Assignments", ("Volunteer", "Assignment", "Campaign", "Date"), assignments),
        ("Service activity", ("Volunteer", "Activity", "Campaign", "Date", "Hours"), activities),
    ]


def overall_report(records):
    """Summarize all charity activities while preserving item units."""
    campaigns = records.masters["campaigns"].values()
    active = [row for row in campaigns if row["status"] == "Active"]
    assigned, participated, hours = participation(records)
    metrics = [
        ("Registered donors", len(records.masters["donors"])),
        ("Campaigns", len(campaigns)), ("Active campaigns", len(active)),
        ("Monetary donations (Rs.)", decimal_text(money_statistics(records)["total"])),
        ("Distribution transactions", len(records.transactions["distributions"])),
        ("Open requests", len(pending(records))),
        ("Registered volunteers", len(records.masters["volunteers"])),
        ("Assigned volunteers", assigned), ("Volunteers who participated", participated),
        ("Volunteer service hours", decimal_text(hours)),
    ]
    grouped = inventory_summary(records)
    return [
        ("Charity totals", ("Metric", "Value"), metrics),
        ("Campaigns", ("ID", "Name", "Category", "Status"),
         [(r["campaign_id"], r["campaign_name"], r["category"], r["status"]) for r in campaigns]),
        ("Goods", ("Item", "Unit", "Received", "Distributed", "Available"),
         [(key[0], key[1], grouped[key][0], grouped[key][1], grouped[key][2]) for key in sorted(grouped)]),
    ]


def make_report(records, name, identifier=""):
    """Build one of the seven management reports."""
    if name == "contributions":
        return donor_report(records, identifier)
    if name == "deliveries":
        return beneficiary_report(records, identifier)
    if name == "progress":
        return campaign_report(records, identifier)
    if name == "inventory":
        return [("Inventory", ("Campaign", "Item", "Unit", "Received", "Distributed", "Available"), view(records))]
    if name == "pending":
        return [("Open requests", REQUEST_COLUMNS, request_rows(records, pending(records)))]
    if name == "participation":
        return volunteer_report(records, identifier)
    if name == "overall":
        return overall_report(records)
    raise ValueError("Unknown report.")


def report_text(sections):
    """Render report sections as readable text for the console and text export."""
    lines = []
    for title, headers, rows in sections:
        lines += ["", title, "=" * len(title), " | ".join(headers)]
        if rows:
            for row in rows:
                lines.append(" | ".join([str(value) for value in row]))
        else:
            lines.append("No records.")
    return "\n".join(lines) + "\n"


def export_report(sections, filename, folder=REPORT_FOLDER + "/exports"):
    """Write a text report and one rectangular CSV per section."""
    stem = folder + "/" + filename
    paths = [stem + ".txt"]
    with open(paths[0], "w", encoding="utf-8") as file:
        file.write(report_text(sections))
    for index in range(len(sections)):
        section_title, headers, rows = sections[index]
        path = stem + "-" + str(index + 1) + ".csv"
        with open(path, "w", newline="", encoding="utf-8") as file:
            writer = csv.writer(file)
            writer.writerow(headers)
            for row in rows:
                writer.writerow(row)
        paths.append(path)
    return paths
