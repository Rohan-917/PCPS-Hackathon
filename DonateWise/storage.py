"""Read, validate and save local CSV and JSON snapshots."""

import csv
import json

from beneficiaries import add_beneficiary
from campaigns import add_campaign, set_item_target
from constants import MASTERS, TRANSACTIONS
from distribution import distribute
from donations import record_donation
from donors import add_donor
from models import Records
from requests import add_request
from validation import record_values, whole
from volunteers import add_volunteer, assign, log_hours


def read_text(path):
    """Read a UTF-8 file or report an actionable path error."""
    try:
        with open(path, "r", encoding="utf-8") as file:
            return file.read()
    except FileNotFoundError:
        raise ValueError(path + " is missing. Restore the dataset or check the project folder.")
    except (OSError, UnicodeError) as error:
        raise ValueError("Cannot read " + path + ": " + str(error))


def check_csv_line(line):
    """Check quote placement in a single-line CSV record."""
    state = "start"
    for character in line:
        if state == "quoted":
            if character == '"':
                state = "closed"
        elif state == "closed":
            if character == '"':
                state = "quoted"
            elif character == ",":
                state = "start"
            else:
                raise ValueError("Unexpected character after a closing CSV quote.")
        elif character == ",":
            state = "start"
        elif character == '"':
            if state != "start":
                raise ValueError("Unexpected quote inside an unquoted CSV field.")
            state = "quoted"
        else:
            state = "plain"
    if state == "quoted":
        raise ValueError("Missing closing CSV quote.")


def read_master(source, table):
    """Parse CSV rows and convert monetary targets from paise text."""
    fields = MASTERS[table]
    lines = source.split("\n")
    for line in lines:
        check_csv_line(line)
    rows = list(csv.reader(lines))
    if not rows or tuple(rows[0]) != fields:
        raise ValueError("Expected CSV header: " + ",".join(fields))
    result = []
    for row in rows[1:]:
        if not row:
            continue
        if len(row) != len(fields):
            raise ValueError("CSV row has the wrong number of fields.")
        record = dict(zip(fields, row))
        if table == "campaigns":
            record["target_amount"] = whole(record["target_amount"], "Target amount in paise", 0)
        result.append(record)
    return result


def write_master(file, table, values):
    """Write one master table to an open file."""
    writer = csv.DictWriter(file, fieldnames=MASTERS[table])
    writer.writeheader()
    writer.writerows(values.values())


def write_transactions(file, table, values):
    """Write the transaction ledger to an open file."""
    json.dump(values, file, indent=2)


class FileStore:
    """Track loaded file text and publish one change at a time."""

    def __init__(self, folder):
        self.folder = folder
        self.sources = {}

    def path(self, table):
        """Return the path for a master CSV or the JSON ledger."""
        extension = ".json" if table == "transactions" else ".csv"
        return self.folder + "/" + table + extension

    def verify(self, table):
        """Refuse to overwrite edits made since the last load or save."""
        path = self.path(table)
        if read_text(path) != self.sources[table]:
            raise ValueError(path + " changed outside this session. Restart before editing.")

    def verify_all(self):
        """Confirm that already-saved files still match the session."""
        for table in self.sources:
            self.verify(table)

    def persist(self, table, values):
        """Write staged records and attempt recovery if file output fails."""
        self.verify(table)
        path = self.path(table)
        original = self.sources[table]
        writer = write_transactions if table == "transactions" else write_master
        started = False
        try:
            with open(path, "w", encoding="utf-8", newline="") as file:
                started = True
                writer(file, table, values)
            new_source = read_text(path)
        except (OSError, UnicodeError, ValueError, csv.Error) as error:
            if started:
                try:
                    with open(path, "w", encoding="utf-8", newline="") as file:
                        file.write(original)
                except (OSError, UnicodeError) as recovery_error:
                    raise ValueError("Save and recovery failed for " + path + ". Restore your backup. "
                                     + str(recovery_error))
            raise ValueError("Could not save " + path + ": " + str(error))
        self.sources[table] = new_source


def replay(records, table, values):
    """Validate one saved transaction against masters and earlier records."""
    row = record_values(TRANSACTIONS[table], values)
    if table in ("monetary_donations", "item_donations"):
        record_donation(records, table, row)
    elif table == "volunteer_assignments":
        assign(records, row, check_availability=False)
    elif table == "campaign_item_targets":
        set_item_target(records, row, replace=False)
    else:
        operations = {"beneficiary_requests": add_request, "volunteer_hours": log_hours, "distributions": distribute}
        operations[table](records, row)


def load(folder, practice=False):
    """Load and verify every file before making a dataset available."""
    records = Records()
    records.practice = practice
    store = FileStore(folder)
    creators = {
        "donors": add_donor, "campaigns": add_campaign,
        "volunteers": add_volunteer, "beneficiaries": add_beneficiary,
    }
    for table in MASTERS:
        path = store.path(table)
        store.sources[table] = read_text(path)
        location = path
        try:
            rows = read_master(store.sources[table], table)
            number = 1
            for row in rows:
                number += 1
                location = path + " / row " + str(number)
                creators[table](records, row)
        except (ValueError, csv.Error) as error:
            raise ValueError(location + ": " + str(error))
    path = store.path("transactions")
    store.sources["transactions"] = read_text(path)
    location = path
    try:
        with open(path, "r", encoding="utf-8") as file:
            ledger = json.load(file)
        if type(ledger) != dict or set(ledger) != set(TRANSACTIONS):
            raise ValueError("Invalid transaction sections. Expected " + ", ".join(TRANSACTIONS) + ".")
        for table in TRANSACTIONS:
            location = path + " / " + table
            if type(ledger[table]) != list:
                raise ValueError("Expected a list of records.")
            number = 0
            for row in ledger[table]:
                number += 1
                location = path + " / " + table + " / record " + str(number)
                replay(records, table, row)
    except (OSError, ValueError) as error:
        raise ValueError(location + ": " + str(error))
    if not practice:
        records.save = store.persist
    return records, store
