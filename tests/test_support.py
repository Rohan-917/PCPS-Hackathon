"""Shared test data and basic assertion helpers."""

from storage import load


def sample():
    """Open a fresh in-memory copy of the fictional dataset."""
    return load("sample_data", practice=True)[0]


def expect_invalid(operation, message):
    """Assert that an operation raises a useful validation error."""
    try:
        operation()
    except ValueError as error:
        assert message.lower() in str(error).lower()
    else:
        assert False, "Expected ValueError containing " + message
