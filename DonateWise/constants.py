"""Record fields, value choices and file locations."""

CATEGORIES = ("Education", "Food Support", "Clothing", "Healthcare Support", "Disaster Relief")
DONOR_CATEGORIES = ("Individual", "Corporate", "Organization")
STATUSES = ("Planned", "Active", "Completed")
AVAILABILITY = ("Available", "Unavailable")
PAYMENT_MODES = ("Cash", "UPI", "Bank Transfer", "Cheque")
UNITS = ("pieces", "grams", "millilitres", "kilograms", "litres", "kits")
MASTERS = {
    "donors": ("donor_id", "name", "contact_number", "email", "donor_category"),
    "campaigns": ("campaign_id", "campaign_name", "objective", "category", "start_date",
                  "end_date", "target_amount", "status"),
    "volunteers": ("volunteer_id", "name", "contact_number", "skill_category", "availability"),
    "beneficiaries": ("beneficiary_id", "name", "location", "contact_person", "support_category"),
}
TRANSACTIONS = {
    "monetary_donations": ("donation_id", "donor_id", "campaign_id", "amount", "date", "payment_mode"),
    "item_donations": ("item_donation_id", "donor_id", "campaign_id", "item_category", "quantity", "unit", "date"),
    "beneficiary_requests": ("request_id", "beneficiary_id", "campaign_id", "item_category", "quantity_required",
                             "unit", "request_date"),
    "volunteer_assignments": ("assignment_id", "volunteer_id", "campaign_id", "assignment_date"),
    "volunteer_hours": ("activity_id", "volunteer_id", "campaign_id", "date", "hours_worked"),
    "distributions": ("distribution_id", "beneficiary_id", "campaign_id", "request_id", "item_category",
                      "quantity_distributed", "unit", "date", "volunteer_id"),
    "campaign_item_targets": ("campaign_id", "item_category", "unit", "target_quantity"),
}
PREFIXES = {
    "monetary_donations": "MD", "item_donations": "ID", "beneficiary_requests": "REQ",
    "volunteer_assignments": "ASN", "volunteer_hours": "ACT", "distributions": "DST",
}
CHOICES = {
    "category": CATEGORIES, "support_category": CATEGORIES, "status": STATUSES,
    "donor_category": DONOR_CATEGORIES, "availability": AVAILABILITY,
    "payment_mode": PAYMENT_MODES, "unit": UNITS,
}
SCALED = ("amount", "target_amount", "hours_worked")
QUANTITIES = ("quantity", "quantity_required", "quantity_distributed", "target_quantity")
DATES = ("date", "start_date", "end_date", "assignment_date", "request_date")
REFERENCE_FIELDS = {
    "donors": "donor_id", "campaigns": "campaign_id", "volunteers": "volunteer_id",
    "beneficiaries": "beneficiary_id",
}
DATA_FOLDER = "data"
SAMPLE_FOLDER = "sample_data"
REPORT_FOLDER = "reports"
