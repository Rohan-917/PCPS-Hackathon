"""Console menus, prompts and display for DonateWise."""

from analytics import (campaign_rankings, group_items, inventory_summary, monetary_breakdown,
                       money_statistics, ranking, request_summary, totals, trends)
from beneficiaries import add_beneficiary
from campaigns import add_campaign, set_item_target
from constants import CHOICES, MASTERS, PREFIXES, QUANTITIES, SCALED, TRANSACTIONS
from distribution import distribute, validate_distribution
from donations import record_donation
from donors import add_donor
from inventory import item_key, stock, view
from models import filter_master, search
from receipts import find_receipt, receipt_text, write_receipt
from reports import (REPORTS, REQUEST_COLUMNS, campaign_report, export_report, make_report, report_text,
                     request_rows)
from requests import add_request, fulfillment, request_by_id
from validation import decimal_text, record_id, scaled, text, whole
from visualization import CHARTS, generate_chart
from volunteers import add_volunteer, assign, log_hours, participation

MASTER_NAMES = {"donors": "Donor", "campaigns": "Campaign", "beneficiaries": "Beneficiary", "volunteers": "Volunteer"}
CREATORS = {"donors": add_donor, "campaigns": add_campaign, "beneficiaries": add_beneficiary,
            "volunteers": add_volunteer}
FILTERS = {"donors": ("donor_category",), "campaigns": ("category",),
           "volunteers": ("skill_category", "availability"), "beneficiaries": ("support_category",)}
LIST_INVENTORY = ("Campaign", "Item", "Unit", "Received", "Distributed", "Available")


def choose(title, options, back="Back"):
    """Prompt for a numbered choice and retry invalid entries."""
    print("\n" + title)
    print("=" * len(title))
    for index in range(len(options)):
        print(str(index + 1) + ". " + options[index])
    print("0. " + back)
    while True:
        entry = input("Choice: ").strip()
        if entry == "0":
            return 0
        for number in range(1, len(options) + 1):
            if entry == str(number):
                return number
        print("Choose one of the displayed numbers.")


def menu(title, actions, back="Back to main menu"):
    """Run selected operations and keep validation errors in the menu."""
    options = [name for name, action in actions]
    while True:
        selected = choose(title, options, back)
        if selected == 0:
            return
        try:
            actions[selected - 1][1]()
        except (ValueError, OSError) as error:
            print("Could not complete the operation. " + str(error))


def field_label(field):
    """Return a readable field label with applicable units."""
    label = field.replace("_", " ").capitalize()
    if field in ("amount", "target_amount"):
        return label + " (Rs.)"
    if field == "hours_worked":
        return "Hours worked"
    if field in ("date", "start_date", "end_date", "assignment_date", "request_date"):
        return label + " (YYYY-MM-DD)"
    return label


def prompt_record(fields, current=None, auto_id=False):
    """Read a record, with blank edits retaining previous values."""
    result = {}
    for field in fields:
        if current and field == fields[0]:
            result[field] = current[field]
            continue
        label = field_label(field)
        if field in CHOICES:
            label += " [" + " / ".join(CHOICES[field]) + "]"
        if current:
            value = current[field]
            if field in SCALED:
                value = decimal_text(value)
            label += " (keep " + str(value) + " with Enter)"
        elif auto_id and field == fields[0]:
            label += " (Enter to generate)"
        value = input(label + ": ").strip()
        if current and not value:
            result[field] = current[field]
        elif field in SCALED:
            result[field] = scaled(value, field_label(field), 0 if field == "target_amount" else 1)
        elif field in QUANTITIES:
            result[field] = whole(value, field_label(field))
        else:
            result[field] = value
    return result


def show_records(title, fields, rows):
    """Display ordinary records with monetary and hour fields scaled back."""
    table = []
    for row in rows:
        table.append([decimal_text(row[field]) if field in SCALED else row[field] for field in fields])
    print(report_text([(title, [field_label(field) for field in fields], table)]))


def add_master(records, table):
    """Prompt for and save a new master record."""
    row = CREATORS[table](records, prompt_record(MASTERS[table]))
    print("Saved " + row[MASTERS[table][0]] + ".")


def update_master(records, table):
    """Edit a master record while keeping its ID."""
    current = records.get_master(table, input("ID: "))
    records.change_master(table, prompt_record(MASTERS[table], current), update=True)
    print("Record updated.")


def delete_master(records, table):
    """Remove a record after staff confirm."""
    identifier = input("ID to delete: ")
    records.get_master(table, identifier)
    if input("Delete this record? (y/N): ").strip().lower() == "y":
        records.delete_master(table, identifier)
        print("Record deleted.")
    else:
        print("Deletion cancelled.")


def master_filter(records, table):
    """Filter records by one of the supported master fields."""
    fields = FILTERS[table]
    field = fields[0]
    if len(fields) > 1:
        selected = choose("Filter field", [field_label(value) for value in fields])
        if not selected:
            return
        field = fields[selected - 1]
    prompt = field_label(field)
    if field in CHOICES:
        prompt += " [" + " / ".join(CHOICES[field]) + "]"
    rows = filter_master(records, table, field, input(prompt + ": "))
    show_records("Matching records", MASTERS[table], rows)


def change_campaign_terms(records, field):
    """Edit a campaign status or monetary target."""
    campaign = records.get_master("campaigns", input("Campaign ID: "))
    proposed = dict(campaign)
    label = field_label(field)
    if field == "status":
        label += " [" + " / ".join(CHOICES[field]) + "]"
    value = input(label + ": ").strip()
    proposed[field] = scaled(value, label, 0) if field == "target_amount" else value
    records.change_master("campaigns", proposed, update=True)
    print("Campaign updated.")


def item_target(records):
    """Save an item target for a campaign, replacing one with the same key."""
    table = "campaign_item_targets"
    set_item_target(records, prompt_record(TRANSACTIONS[table]))
    print("Item target saved.")


def masters_menu(records, table):
    """Open the create, display, search, edit, delete and filter actions."""
    fields = MASTERS[table]
    name = MASTER_NAMES[table]
    actions = [
        ("Create " + name.lower(), lambda: add_master(records, table)),
        ("Display all", lambda: show_records(name + " records", fields, records.masters[table].values())),
        ("Search by ID or name", lambda: show_records("Search results", fields, search(records, table, input("Search: ")))),
        ("Update", lambda: update_master(records, table)),
        ("Delete", lambda: delete_master(records, table)),
        ("Filter", lambda: master_filter(records, table)),
    ]
    if table == "campaigns":
        actions += [
            ("Change status", lambda: change_campaign_terms(records, "status")),
            ("Set monetary target", lambda: change_campaign_terms(records, "target_amount")),
            ("Set item target", lambda: item_target(records)),
            ("View campaign progress", lambda: print(report_text(campaign_report(records, input("Campaign ID: "))))),
        ]
    menu(name + " management", actions)


def receipt(records, table, row):
    """Show a receipt and report export failures independently from saving."""
    print(receipt_text(records, table, row))
    try:
        print("Receipt saved to " + write_receipt(records, table, row))
    except OSError as error:
        print("The transaction is saved. Receipt export failed. Use Reprint to retry. " + str(error))


def take_donation(records, table):
    """Accept a donation, display updated progress or stock, and issue a receipt."""
    row = record_donation(records, table, prompt_record(TRANSACTIONS[table], auto_id=True))
    print("Donation recorded.")
    if table == "monetary_donations":
        print(report_text(campaign_report(records, row["campaign_id"])))
    else:
        print("Available stock: " + str(stock(records)[item_key(row)]["available"]) + " " + row["unit"])
    receipt(records, table, row)


def reprint(records, table):
    """Regenerate the receipt for an already accepted transaction."""
    receipt(records, table, find_receipt(records, table, input("Transaction ID: ")))


def list_transactions(records, table, rows=None):
    """Display selected records or an entire transaction ledger."""
    if rows is None:
        rows = records.transactions[table]
    show_records(table.replace("_", " ").capitalize(), TRANSACTIONS[table], rows)


def donations_menu(records):
    """Open donation recording, history and acknowledgement actions."""
    money, goods = "monetary_donations", "item_donations"
    menu("Donation management", [
        ("Record monetary donation", lambda: take_donation(records, money)),
        ("Record item donation", lambda: take_donation(records, goods)),
        ("List monetary donations", lambda: list_transactions(records, money)),
        ("List item donations", lambda: list_transactions(records, goods)),
        ("Reprint monetary acknowledgement", lambda: reprint(records, money)),
        ("Reprint item acknowledgement", lambda: reprint(records, goods)),
    ])


def display_inventory(records, campaign_id="", category="", out_of_stock=False):
    """Show inventory rows after applying the selected filter."""
    rows = view(records, campaign_id, category, out_of_stock)
    print(report_text([("Donated goods", LIST_INVENTORY, rows)]))


def inventory_menu(records):
    """Open available inventory views."""
    menu("Inventory management", [
        ("All inventory", lambda: display_inventory(records)),
        ("By campaign", lambda: display_inventory(records, campaign_id=record_id(input("Campaign ID: ")))),
        ("By item category", lambda: display_inventory(records, category=text(input("Item category: "), "Item category"))),
        ("Out of stock", lambda: display_inventory(records, out_of_stock=True)),
    ])


def requests_menu(records):
    """Record and review beneficiary requests and their fulfillment."""
    table = "beneficiary_requests"
    menu("Beneficiary requests", [
        ("Record request", lambda: save_activity(records, table, add_request)),
        ("List all with fulfillment", lambda: show_requests(records, records.transactions[table])),
        ("Find request by ID", lambda: show_requests(records, [request_by_id(records, record_id(input("Request ID: ")))])),
        ("List open requests", lambda: print(report_text(make_report(records, "pending")))),
    ])


def show_requests(records, rows):
    """Display requested, fulfilled and outstanding quantities."""
    print(report_text([("Beneficiary requests", REQUEST_COLUMNS, request_rows(records, rows))]))


def delivery(records):
    """Validate a proposed delivery, confirm with staff, then save and issue a receipt."""
    table = "distributions"
    row = validate_distribution(records, prompt_record(TRANSACTIONS[table], auto_id=True))
    print("Deliver " + str(row["quantity_distributed"]) + " " + row["unit"] + " of " + row["item_category"]
          + " for request " + row["request_id"] + ".")
    if input("Confirm delivery? (y/N): ").strip().lower() != "y":
        print("Delivery cancelled.")
        return
    saved = distribute(records, row)
    request = request_by_id(records, saved["request_id"])
    fulfilled, remaining, status = fulfillment(records, request)
    print("Delivery saved. Request is " + status + " with " + str(remaining) + " " + saved["unit"] + " remaining.")
    print("Available stock: " + str(stock(records)[item_key(saved)]["available"]) + " " + saved["unit"])
    receipt(records, table, saved)


def distribution_menu(records):
    """Open distribution recording, history and receipt actions."""
    menu("Resource distribution", [
        ("Record distribution", lambda: delivery(records)),
        ("List distributions", lambda: list_transactions(records, "distributions")),
        ("Reprint distribution receipt", lambda: reprint(records, "distributions")),
    ])


def save_activity(records, table, operation):
    """Read and save a request, assignment or volunteer activity."""
    row = operation(records, prompt_record(TRANSACTIONS[table], auto_id=table in PREFIXES))
    print("Saved " + row[TRANSACTIONS[table][0]] + ".")


def display_assignments(records):
    """Show assigned volunteers for a selected campaign."""
    campaign = records.get_master("campaigns", input("Campaign ID: "))
    ledger = records.transactions["volunteer_assignments"]
    rows = []
    for row in ledger:
        if row["campaign_id"] == campaign["campaign_id"]:
            volunteer = records.masters["volunteers"][row["volunteer_id"]]
            rows.append((row["assignment_id"], volunteer["volunteer_id"], volunteer["name"], row["assignment_date"]))
    print(report_text([("Campaign assignments", ("Assignment", "Volunteer ID", "Volunteer", "Assigned on"), rows)]))


def service_menu(records):
    """Open volunteer assignment, hours and participation actions."""
    menu("Volunteer assignments and hours", [
        ("Assign a volunteer", lambda: save_activity(records, "volunteer_assignments", assign)),
        ("Record volunteer hours", lambda: save_activity(records, "volunteer_hours", log_hours)),
        ("View volunteers assigned to a campaign", lambda: display_assignments(records)),
        ("View service activities", lambda: list_transactions(records, "volunteer_hours")),
        ("View volunteer participation", lambda: print(report_text(make_report(records, "participation")))),
        ("View campaign service totals", lambda: service_analytics(records)),
    ])


def money_analytics(records):
    """Display totals and summary statistics for monetary donations."""
    stats = money_statistics(records)
    rows = [("Total", decimal_text(stats["total"])), ("Transactions", stats["count"])]
    for label in ("average", "minimum", "maximum"):
        value = stats[label]
        display = "Not applicable" if value is None else decimal_text(int(value + 0.5))
        rows.append((label.capitalize(), display))
    groups = monetary_breakdown(records)
    sections = [("Monetary donations", ("Metric", "Count or Rs."), rows)]
    for label, values in zip(("Campaign", "Donor", "Donor category"), groups):
        sections.append(("By " + label.lower(), (label, "Amount (Rs.)"),
                         [(key, decimal_text(amount)) for key, amount in sorted(values.items())]))
    print(report_text(sections))


def ranking_analytics(records):
    """Display monetary and compatible item rankings."""
    money, goods = campaign_rankings(records)
    sections = [("Campaigns by monetary contributions", ("Campaign", "Rs."),
                 [(key, decimal_text(amount)) for key, amount in money])]
    for (category, unit), ranks in goods:
        sections.append(("Top campaigns for " + category, ("Campaign", "Quantity (" + unit + ")"), ranks))
    print(report_text(sections))


def donor_analytics(records):
    """Display donor money rankings and item-group rankings."""
    ranks = ranking(monetary_breakdown(records)[1])
    goods = group_items(records.transactions["item_donations"], "donor_id")
    sections = [("Top contributing donors", ("Donor", "Rs."),
                 [(donor, decimal_text(amount)) for donor, amount in ranks])]
    for category, unit in sorted(goods):
        sections.append(("Donations of " + category, ("Donor", "Quantity (" + unit + ")"),
                         ranking(goods[(category, unit)])))
    print(report_text(sections))


def stock_analytics(records):
    """Show inventory balances by item/unit and by campaign."""
    grouped = inventory_summary(records)
    summary = [(key[0], key[1], grouped[key][0], grouped[key][1], grouped[key][2]) for key in sorted(grouped)]
    print(report_text([("Goods by item and unit", LIST_INVENTORY[1:], summary),
                       ("Stock by campaign", LIST_INVENTORY, view(records))]))


def request_analytics(records):
    """Show request counts, open requests and beneficiaries by campaign."""
    counts, groups = request_summary(records)
    sections = [("Request statuses", ("Status", "Requests"), list(counts.items()))]
    for campaign_id in sorted(groups):
        sections.append(("Open requests for " + campaign_id, REQUEST_COLUMNS, request_rows(records, groups[campaign_id])))
    print(report_text(sections))


def service_analytics(records):
    """Display unique volunteers assigned or active and totals by campaign and volunteer."""
    assigned, active, hours = participation(records)
    rows = [("All campaigns", assigned, active, decimal_text(hours))]
    for campaign in sorted(records.masters["campaigns"]):
        assigned, active, hours = participation(records, campaign)
        rows.append((campaign, assigned, active, decimal_text(hours)))
    by_volunteer = totals(records.transactions["volunteer_hours"], "volunteer_id", "hours_worked")
    print(report_text([
        ("Campaign service", ("Campaign", "Assigned", "Participated", "Hours"), rows),
        ("Volunteer service", ("Volunteer", "Hours"), [(key, decimal_text(by_volunteer[key])) for key in sorted(by_volunteer)]),
    ]))


def trend_analytics(records):
    """Show monthly and campaign-category trends for money and goods."""
    monthly, category, combined, goods_month, goods_category, goods_combined = trends(records)
    sections = [
        ("Monetary donations by month", ("Month", "Rs."),
         [(key, decimal_text(monthly[key])) for key in sorted(monthly)]),
        ("Monetary donations by category", ("Campaign category", "Rs."),
         [(key, decimal_text(category[key])) for key in sorted(category)]),
        ("Monthly monetary donations by category", ("Month", "Campaign category", "Rs."),
         [(month, cat, decimal_text(combined[(month, cat)])) for month, cat in sorted(combined)]),
        ("Item donations by month", ("Month", "Item", "Unit", "Quantity"),
         [(month, item, unit, goods_month[(month, item, unit)]) for month, item, unit in sorted(goods_month)]),
        ("Item donations by category", ("Campaign category", "Item", "Unit", "Quantity"),
         [(cat, item, unit, goods_category[(cat, item, unit)]) for cat, item, unit in sorted(goods_category)]),
        ("Monthly item donations by category", ("Month", "Campaign category", "Item", "Unit", "Quantity"),
         [(month, cat, item, unit, goods_combined[(month, cat, item, unit)])
          for month, cat, item, unit in sorted(goods_combined)]),
    ]
    print(report_text(sections))


def chart_menu(records):
    """Choose a chart and an item-unit group when applicable."""
    while True:
        number = choose("Analytics charts", CHARTS)
        if not number:
            return
        item = None
        try:
            if number == 5:
                items = sorted(inventory_summary(records))
                if not items:
                    raise ValueError("Record an item donation before generating this chart.")
                selected = choose("Item and unit", [category + " (" + unit + ")" for category, unit in items])
                if not selected:
                    continue
                item = items[selected - 1]
            print("Chart saved to " + generate_chart(records, number, item))
        except (ValueError, OSError) as error:
            print("Could not create chart. " + str(error))


def analytics_menu(records):
    """Open all eight analytics views and chart choices."""
    menu("Campaign and donation analytics", [
        ("Monetary totals and statistics", lambda: money_analytics(records)),
        ("Campaign rankings", lambda: ranking_analytics(records)),
        ("Campaign target achievement", lambda: print(report_text(campaign_report(records, input("Campaign ID: "))))),
        ("Donor rankings and goods", lambda: donor_analytics(records)),
        ("Inventory analytics", lambda: stock_analytics(records)),
        ("Pending request analytics", lambda: request_analytics(records)),
        ("Volunteer analytics", lambda: service_analytics(records)),
        ("Monthly and campaign-category trends", lambda: trend_analytics(records)),
        ("Generate charts", lambda: chart_menu(records)),
    ])


def reports_menu(records):
    """Display management reports and optionally export their sections."""
    while True:
        number = choose("Management reports", [title for name, title in REPORTS], "Back to main menu")
        if not number:
            return
        name = REPORTS[number - 1][0]
        try:
            identifier = ""
            if name in ("contributions", "deliveries", "progress"):
                label = {"contributions": "Donor ID", "deliveries": "Beneficiary ID", "progress": "Campaign ID"}
                identifier = record_id(input(label[name] + ": "))
            elif name == "participation":
                entered = input("Volunteer ID (Enter for everyone): ").strip()
                if entered:
                    identifier = record_id(entered)
            sections = make_report(records, name, identifier)
            print(report_text(sections))
            if input("Export as text and CSV? (y/N): ").strip().lower() == "y":
                stem = ("practice-" if records.practice else "") + name
                if identifier:
                    stem += "-" + identifier
                for path in export_report(sections, stem):
                    print("Saved " + path)
        except (ValueError, OSError) as error:
            print("Could not complete report. " + str(error))


def verify_save(records, store):
    """Confirm automatic saving or explain practice-session persistence."""
    if records.practice:
        print("Practice changes are kept until you exit. Original sample files are preserved.")
    else:
        store.verify_all()
        print("All changes are saved.")


def main_menu(records, store):
    """Run the numbered console application for a loaded dataset."""
    title = "DONATEWISE - Charity and Volunteer Management"
    if records.practice:
        title += " (practice)"
    menu(title, [
        ("Donor management", lambda: masters_menu(records, "donors")),
        ("Campaign management", lambda: masters_menu(records, "campaigns")),
        ("Volunteer management", lambda: masters_menu(records, "volunteers")),
        ("Beneficiary management", lambda: masters_menu(records, "beneficiaries")),
        ("Donation management", lambda: donations_menu(records)),
        ("Inventory management", lambda: inventory_menu(records)),
        ("Beneficiary requests", lambda: requests_menu(records)),
        ("Resource distribution", lambda: distribution_menu(records)),
        ("Volunteer assignments and hours", lambda: service_menu(records)),
        ("Campaign and donation analytics", lambda: analytics_menu(records)),
        ("Generate reports", lambda: reports_menu(records)),
        ("Save data", lambda: verify_save(records, store)),
    ], "Exit")
