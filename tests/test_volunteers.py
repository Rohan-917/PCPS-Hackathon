"""Assignment availability and service reporting tests."""

from models import filter_master
from volunteers import add_volunteer, assign, log_hours, participation
from test_support import expect_invalid, sample


def assignment_values():
    return {"assignment_id": "", "volunteer_id": "V11", "campaign_id": "C01", "assignment_date": "2026-06-02"}


def test_register_assign_and_log_service():
    records = sample()
    row = dict(records.get_master("volunteers", "V01"))
    row["volunteer_id"] = "V11"
    assert add_volunteer(records, row)["volunteer_id"] == "V11"
    assert len(filter_master(records, "volunteers", "availability", "available")) == 10
    assert assign(records, assignment_values())["assignment_id"] == "ASN11"
    expect_invalid(lambda: assign(records, assignment_values()), "already assigned")
    hours = {"activity_id": "", "volunteer_id": "V11", "campaign_id": "C01", "date": "2026-06-05", "hours_worked": 150}
    assert log_hours(records, hours)["hours_worked"] == 150
    assigned, active, total = participation(records, "C01")
    assert (assigned, active, total) == (3, 3, 950)
    hours["hours_worked"] = -50
    expect_invalid(lambda: log_hours(records, hours), "hours")
    expect_invalid(lambda: records.delete_master("volunteers", "V11"), "history")


def test_unavailable_or_unassigned_volunteer():
    records = sample()
    row = assignment_values()
    row["volunteer_id"] = "V10"
    expect_invalid(lambda: assign(records, row), "unavailable")
    hours = {"activity_id": "", "volunteer_id": "V10", "campaign_id": "C01", "date": "2026-06-05", "hours_worked": 100}
    expect_invalid(lambda: log_hours(records, hours), "assign")
