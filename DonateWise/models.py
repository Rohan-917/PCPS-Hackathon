"""In-memory master records and transaction ledgers."""

from constants import MASTERS, PREFIXES, REFERENCE_FIELDS, TRANSACTIONS
from validation import record_id, record_values, text


class Records:
    """Keep one dataset and publish changes through an optional save callback."""

    def __init__(self):
        self.masters = {}
        self.transactions = {}
        self.save = None
        self.practice = False
        for table in MASTERS:
            self.masters[table] = {}
        for table in TRANSACTIONS:
            self.transactions[table] = []

    def get_master(self, table, identifier):
        """Find an existing master record or report the missing ID."""
        identifier = record_id(identifier)
        if identifier not in self.masters[table]:
            raise ValueError("Unknown " + REFERENCE_FIELDS[table].replace("_id", "") + " ID: " + identifier)
        return self.masters[table][identifier]

    def change_master(self, table, values, update=False):
        """Validate and stage a new or edited master record."""
        record = record_values(MASTERS[table], values)
        identifier = record[MASTERS[table][0]]
        previous = self.masters[table]
        if update:
            self.get_master(table, identifier)
        elif identifier in previous:
            raise ValueError("Duplicate ID: " + identifier)
        if table == "campaigns" and record["start_date"] > record["end_date"]:
            raise ValueError("Campaign end date must be on or after its start date.")
        proposed = dict(previous)
        proposed[identifier] = record
        self.publish_master(table, proposed)
        return record

    def publish_master(self, table, proposed):
        """Save a staged master snapshot before replacing the live data."""
        if self.save:
            self.save(table, proposed)
        self.masters[table] = proposed

    def delete_master(self, table, identifier):
        """Delete a master whose ID is absent from transaction history."""
        record = self.get_master(table, identifier)
        field = REFERENCE_FIELDS[table]
        identifier = record[field]
        for rows in self.transactions.values():
            for row in rows:
                if row.get(field) == identifier:
                    raise ValueError("This record has transaction history and cannot be deleted.")
        proposed = dict(self.masters[table])
        del proposed[identifier]
        self.publish_master(table, proposed)

    def transaction(self, table, values):
        """Normalize a new transaction and reject duplicate IDs."""
        fields = TRANSACTIONS[table]
        values = dict(values)
        if table in PREFIXES:
            field = fields[0]
            used = set([row[field] for row in self.transactions[table]])
            if values.get(field) == "":
                number = len(used) + 1
                identifier = PREFIXES[table] + str(number)
                while identifier in used:
                    number += 1
                    identifier = PREFIXES[table] + str(number)
                values[field] = identifier
            record = record_values(fields, values)
            if record[field] in used:
                raise ValueError("Duplicate transaction ID: " + record[field])
            return record
        return record_values(fields, values)

    def publish_transactions(self, table, rows):
        """Save the staged JSON ledger before updating the live data."""
        proposed = dict(self.transactions)
        proposed[table] = rows
        if self.save:
            self.save("transactions", proposed)
        self.transactions = proposed

    def add_transaction(self, table, record):
        """Append an already validated transaction to its history."""
        self.publish_transactions(table, self.transactions[table] + [record])
        return record


def search(records, table, query):
    """Find an exact ID or a case-insensitive fragment of a name."""
    query = text(query, "Search").lower()
    id_field = MASTERS[table][0]
    name = "campaign_name" if table == "campaigns" else "name"
    return [row for row in records.masters[table].values()
            if row[id_field].lower() == query or query in row[name].lower()]


def filter_master(records, table, field, query):
    """Filter a master dataset by an exact case-insensitive field value."""
    query = text(query, "Filter").lower()
    return [row for row in records.masters[table].values() if row[field].lower() == query]
