"""Volunteer registration, assignment and service records."""


def add_volunteer(records, values):
    """Register a volunteer with a unique ID."""
    return records.change_master("volunteers", values)


def assignment(records, volunteer_id, campaign_id):
    """Find an assignment for a volunteer-campaign pair."""
    for row in records.transactions["volunteer_assignments"]:
        if row["volunteer_id"] == volunteer_id and row["campaign_id"] == campaign_id:
            return row
    return None


def require_assignment(records, row):
    """Require a registered and assigned volunteer on the recorded date."""
    records.get_master("volunteers", row["volunteer_id"])
    linked = assignment(records, row["volunteer_id"], row["campaign_id"])
    if linked is None:
        raise ValueError("Assign the volunteer to this campaign first.")
    if row["date"] < linked["assignment_date"]:
        raise ValueError("The activity date cannot precede the volunteer assignment.")
    return linked


def assign(records, values, check_availability=True):
    """Assign an available volunteer once per campaign."""
    table = "volunteer_assignments"
    row = records.transaction(table, values)
    volunteer = records.get_master("volunteers", row["volunteer_id"])
    records.get_master("campaigns", row["campaign_id"])
    if check_availability and volunteer["availability"] != "Available":
        raise ValueError("This volunteer is currently unavailable.")
    if assignment(records, row["volunteer_id"], row["campaign_id"]):
        raise ValueError("This volunteer is already assigned to the campaign.")
    return records.add_transaction(table, row)


def log_hours(records, values):
    """Record positive service hours after checking the assignment."""
    table = "volunteer_hours"
    row = records.transaction(table, values)
    require_assignment(records, row)
    return records.add_transaction(table, row)


def participation(records, campaign_id=""):
    """Count assigned and participating volunteers and sum service hours."""
    assigned = set()
    active = set()
    hours = 0
    for row in records.transactions["volunteer_assignments"]:
        if not campaign_id or row["campaign_id"] == campaign_id:
            assigned.add(row["volunteer_id"])
    for row in records.transactions["volunteer_hours"]:
        if not campaign_id or row["campaign_id"] == campaign_id:
            active.add(row["volunteer_id"])
            hours += row["hours_worked"]
    for row in records.transactions["distributions"]:
        if not campaign_id or row["campaign_id"] == campaign_id:
            active.add(row["volunteer_id"])
    return len(assigned), len(active), hours
