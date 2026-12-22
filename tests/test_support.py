"""Shared test data and basic assertion helpers."""

from constants import DATA_FOLDER
from storage import load


def sample():
    """Read seeded records without saving test changes to the database."""
    records, store = load(DATA_FOLDER)
    records.save = None
    return records


def expect_invalid(operation, message):
    """Assert that an operation raises a useful validation error."""
    try:
        operation()
    except ValueError as error:
        assert message.lower() in str(error).lower()
    else:
        assert False, "Expected ValueError containing " + message
