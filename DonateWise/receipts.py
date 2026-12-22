"""Create console acknowledgements and plain-text receipt files."""

from constants import REPORT_FOLDER
from validation import decimal_text, record_id


def receipt_text(records, table, row):
    """Return the acknowledgement for an accepted donation or delivery."""
    campaign = records.masters["campaigns"][row["campaign_id"]]
    heading = "DISTRIBUTION RECEIPT" if table == "distributions" else "DONATION ACKNOWLEDGEMENT"
    lines = ["DONATEWISE", heading, "Application-generated record", ""]
    if records.practice:
        lines.append("Practice dataset")
    if table == "distributions":
        person = records.masters["beneficiaries"][row["beneficiary_id"]]
        volunteer = records.masters["volunteers"][row["volunteer_id"]]
        lines += [
            "Distribution ID: " + row["distribution_id"], "Request ID: " + row["request_id"],
            "Beneficiary: " + person["name"] + " (" + person["beneficiary_id"] + ")",
            "Location: " + person["location"], "Contact person: " + person["contact_person"],
            "Volunteer: " + volunteer["name"] + " (" + volunteer["volunteer_id"] + ")",
            "Delivered: " + str(row["quantity_distributed"]) + " " + row["unit"] + " of " + row["item_category"],
        ]
    else:
        donor = records.masters["donors"][row["donor_id"]]
        lines.append("Donor: " + donor["name"] + " (" + donor["donor_id"] + ")")
        if table == "monetary_donations":
            lines += ["Donation ID: " + row["donation_id"], "Type: Monetary",
                      "Amount: Rs. " + decimal_text(row["amount"]), "Recorded mode: " + row["payment_mode"]]
        else:
            lines += ["Donation ID: " + row["item_donation_id"], "Type: Goods",
                      "Received: " + str(row["quantity"]) + " " + row["unit"] + " of " + row["item_category"]]
    lines += ["Campaign: " + campaign["campaign_name"] + " (" + row["campaign_id"] + ")", "Date: " + row["date"]]
    if table != "distributions":
        lines += ["", "Thank you for your contribution.", "For charity records only. No payment or tax certification."]
    return "\n".join(lines) + "\n"


def find_receipt(records, table, identifier):
    """Find the transaction for a receipt reprint."""
    field = receipt_id_field(table)
    identifier = record_id(identifier)
    for row in records.transactions[table]:
        if row[field] == identifier:
            return row
    raise ValueError("No receipt transaction with ID " + identifier + ".")


def receipt_id_field(table):
    """Return the identifying field used by the selected receipt type."""
    return {"distributions": "distribution_id", "monetary_donations": "donation_id",
            "item_donations": "item_donation_id"}[table]


def write_receipt(records, table, row, folder=REPORT_FOLDER + "/receipts"):
    """Save a receipt and return its relative filename."""
    field = receipt_id_field(table)
    prefix = "practice-" if records.practice else ""
    path = folder + "/" + prefix + table + "-" + row[field] + ".txt"
    with open(path, "w", encoding="utf-8") as file:
        file.write(receipt_text(records, table, row))
    return path
