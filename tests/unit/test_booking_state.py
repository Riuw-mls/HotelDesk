"""Practice 3/4 — unit tests of the booking state machine."""

import pytest

from app.services.booking_state import (
    ALLOWED_TRANSITIONS,
    BookingStatus,
    InvalidTransitionError,
    can_transition,
    is_terminal,
    transition,
)

pytestmark = pytest.mark.unit


def test_pending_to_confirmed() -> None:
    assert transition("pending", "confirmed") is BookingStatus.CONFIRMED


def test_invalid_transition_raises_exception() -> None:
    with pytest.raises(InvalidTransitionError) as err:
        transition("completed", "pending")
    assert err.value.current == "completed"


def test_unknown_status_is_rejected() -> None:
    assert can_transition("pending", "teleported") is False
    assert can_transition("ghost", "pending") is False


@pytest.mark.parametrize("status", ["completed", "cancelled"])
def test_terminal_states(status: str) -> None:
    assert is_terminal(status)


def test_transition_table_has_all_states() -> None:
    assert set(ALLOWED_TRANSITIONS) == set(BookingStatus)
