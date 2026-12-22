"""Build and export eight course-supported Matplotlib views."""

from analytics import inventory_summary, monetary_breakdown, ranking, totals, trends
from constants import CATEGORIES, REPORT_FOLDER

CHARTS = (
    "Campaign monetary donations", "Monthly monetary donations", "Target and donations by campaign",
    "Top contributing donors", "Item donations and distributions", "Volunteer hours by campaign",
    "Monthly monetary trends by category", "Overall analytics summary",
)
BLUE, GREEN = "#1B365D", "#2E7D32"


def display_values(values):
    """Convert stored hundredths to rupees or hours for chart scales."""
    return [value / 100 for value in values]


def labels(plt, title, x_label, y_label):
    """Apply common titles and labels to the current plot."""
    plt.title(title)
    plt.xlabel(x_label)
    plt.ylabel(y_label)
    plt.grid(True, linestyle=":", alpha=0.4)


def draw_chart(plt, records, number, item=None):
    """Draw one chart using analytics results."""
    monetary = monetary_breakdown(records)
    by_campaign, by_donor = monetary[0], monetary[1]
    campaigns = sorted(records.masters["campaigns"])
    trends_data = trends(records)
    monthly, monthly_category = trends_data[0], trends_data[2]
    months = sorted(monthly)
    work = totals(records.transactions["volunteer_hours"], "campaign_id", "hours_worked")
    if number == 8:
        return draw_summary(plt, records, months, monthly)
    plt.subplots(1, 1, figsize=(12, 5))
    title = CHARTS[number - 1]
    if number == 1:
        plt.bar(campaigns, display_values([by_campaign.get(key, 0) for key in campaigns]), color=BLUE)
        labels(plt, title, "Campaign ID", "Amount (Rs.)")
    elif number == 2:
        plt.plot(months, display_values([monthly[key] for key in months]), color=BLUE, marker="o")
        labels(plt, title, "Month", "Amount (Rs.)")
    elif number == 3:
        targets = [records.masters["campaigns"][key]["target_amount"] for key in campaigns]
        received = [by_campaign.get(key, 0) for key in campaigns]
        # Alternate two labeled bars per campaign using the categorical bar API.
        bar_labels, target_values, received_values = [], [], []
        for key, pair in zip(campaigns, zip(targets, received)):
            bar_labels += [key + "\ntarget", key + "\nreceived"]
            target_values += [pair[0], 0]
            received_values += [0, pair[1]]
        plt.bar(bar_labels, display_values(target_values), color=GREEN, label="Target")
        plt.bar(bar_labels, display_values(received_values), color=BLUE, label="Received")
        labels(plt, title, "Campaign ID", "Amount (Rs.)")
        plt.legend()
    elif number == 4:
        ranked = ranking(by_donor)[:3]
        plt.bar([key for key, amount in ranked], display_values([amount for key, amount in ranked]), color=BLUE)
        labels(plt, title, "Donor ID", "Amount (Rs.)")
    elif number == 5:
        amounts = inventory_summary(records)[item]
        plt.bar(["Received"], [amounts[0]], color=BLUE)
        plt.bar(["Distributed"], [amounts[1]], color=GREEN)
        labels(plt, title + " - " + item[0], "Movement", "Quantity (" + item[1] + ")")
    elif number == 6:
        plt.bar(campaigns, display_values([work.get(key, 0) for key in campaigns]), color=BLUE)
        labels(plt, title, "Campaign ID", "Hours")
    elif number == 7:
        for category in CATEGORIES:
            values = [monthly_category.get((month, category), 0) for month in months]
            if sum(values):
                plt.plot(months, display_values(values), marker="o", label=category)
        labels(plt, title, "Month", "Amount (Rs.)")
        plt.legend()


def draw_summary(plt, records, months, monthly):
    """Summarize monetary donations and service hours in two monthly panels."""
    monthly_hours = {}
    for row in records.transactions["volunteer_hours"]:
        month = row["date"][:7]
        monthly_hours[month] = monthly_hours.get(month, 0) + row["hours_worked"]
    all_months = sorted(set(months) | set(monthly_hours))
    figure, (cash_axis, hours_axis) = plt.subplots(1, 2, figsize=(13, 5))
    cash_axis.plot(all_months, display_values([monthly.get(month, 0) for month in all_months]), color=BLUE, marker="o")
    cash_axis.set_title("Monthly monetary donations (Rs.)")
    cash_axis.grid(True, linestyle=":")
    hours_axis.plot(all_months, display_values([monthly_hours.get(month, 0) for month in all_months]), color=GREEN, marker="o")
    hours_axis.set_title("Monthly volunteer service (hours)")
    hours_axis.grid(True, linestyle=":")


def generate_chart(records, number, item=None, folder=REPORT_FOLDER + "/charts", show=True):
    """Export a PNG and normally open it in a Matplotlib window."""
    if not 1 <= number <= len(CHARTS):
        raise ValueError("Select a chart number from 1 to 8.")
    if number in (1, 3, 6) and not records.masters["campaigns"]:
        raise ValueError("Create a campaign before generating this chart.")
    if number in (2, 4, 7) and not records.transactions["monetary_donations"]:
        raise ValueError("Record a monetary donation before generating this chart.")
    if number == 5 and item not in inventory_summary(records):
        raise ValueError("Select an item and unit from received inventory.")
    if number == 8 and not (records.transactions["monetary_donations"] or records.transactions["volunteer_hours"]):
        raise ValueError("Record a donation or volunteer activity before generating this chart.")
    try:
        import matplotlib.pyplot as plt
    except ImportError:
        raise ValueError("Install NumPy and Matplotlib with python -m pip install -r requirements.txt.")
    draw_chart(plt, records, number, item)
    plt.tight_layout()
    prefix = "practice-" if records.practice else ""
    path = folder + "/" + prefix + "chart-" + str(number) + ".png"
    plt.savefig(path, dpi=150)
    if show:
        plt.show()
    return path
