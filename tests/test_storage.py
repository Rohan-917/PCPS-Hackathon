"""Isolated file I/O and saved data consistency tests."""

from constants import DATA_FOLDER, MASTERS
from donations import record_donation
from donors import add_donor
from storage import load, read_text
from test_support import expect_invalid, sample

FOLDER = "tests/work"


def write_file(name, contents):
    """Write only within the dedicated test folder."""
    with open(FOLDER + "/" + name, "w", encoding="utf-8") as file:
        file.write(contents)


def seed_files():
    """Reset isolated test files from the seeded database in a clean checkout."""
    for table in MASTERS:
        name = table + ".csv"
        write_file(name, read_text(DATA_FOLDER + "/" + name))
    write_file("transactions.json", read_text(DATA_FOLDER + "/transactions.json"))


def test_csv_json_save_and_load_after_restart():
    seed_files()
    records, store = load(FOLDER)
    row = {"donor_id": "D16", "name": 'East, "Learning" Trust', "contact_number": "0000000040",
           "email": "east@example.org", "donor_category": "Organization"}
    add_donor(records, row)
    record_donation(records, "monetary_donations", {"donation_id": "MD31", "donor_id": "D16", "campaign_id": "C01",
                                                   "amount": 25050, "date": "2026-06-30", "payment_mode": "Cash"})
    store.verify_all()
    reopened, store = load(FOLDER)
    assert reopened.get_master("donors", "D16") == row
    assert type(reopened.get_master("campaigns", "C01")["target_amount"]) == int
    assert len(reopened.masters["donors"]) == 16
    assert len(reopened.transactions["monetary_donations"]) == 31
    assert reopened.transactions["monetary_donations"][-1]["amount"] == 25050


def test_reject_empty_missing_and_corrupt_files():
    seed_files()
    filename = "transactions.json"
    for contents in ("", "{bad json", "[]", '{"monetary_donations": []}'):
        write_file(filename, contents)
        expect_invalid(lambda: load(FOLDER), filename)
        assert read_text(FOLDER + "/" + filename) == contents
    expect_invalid(lambda: load("tests/absent-data"), "missing")


def test_reject_bad_csv_header_and_quotes_without_rewriting():
    seed_files()
    for contents in ("", "incorrect,fields\n", FOLDER + ',"unfinished\n'):
        write_file("donors.csv", contents)
        expect_invalid(lambda: load(FOLDER), "donors.csv")
        assert read_text(FOLDER + "/donors.csv") == contents


def test_saved_transaction_integrity_and_duplicate_ids():
    seed_files()
    original = read_text(FOLDER + "/transactions.json")
    for before, after, message in (('"MD02"', '"MD01"', "duplicate"),
                                    ('"D01"', '"D99"', "donor"),
                                    ('"quantity_distributed": 40', '"quantity_distributed": 400', "stock")):
        invalid = original.replace(before, after, 1)
        write_file("transactions.json", invalid)
        expect_invalid(lambda: load(FOLDER), message)
        assert read_text(FOLDER + "/transactions.json") == invalid


def test_external_modification_blocks_write_and_leaves_memory_unchanged():
    seed_files()
    records, store = load(FOLDER)
    row = dict(records.get_master("donors", "D01"))
    row["name"] = "Changed"
    external = read_text(FOLDER + "/donors.csv") + "\n"
    write_file("donors.csv", external)
    expect_invalid(lambda: records.change_master("donors", row, update=True), "changed outside")
    assert records.get_master("donors", "D01")["name"] != "Changed"
    assert read_text(FOLDER + "/donors.csv") == external


def test_failed_save_keeps_transaction_in_memory_unchanged():
    records = sample()
    previous = list(records.transactions["monetary_donations"])

    def failed_write(table, values):
        raise ValueError("Could not save: test write failure")

    records.save = failed_write
    row = dict(previous[0])
    row["donation_id"] = "MD31"
    expect_invalid(lambda: record_donation(records, "monetary_donations", row), "write failure")
    assert records.transactions["monetary_donations"] == previous
