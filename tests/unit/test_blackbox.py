"""Practice 4 — Black-box techniques: EP, BVA, Decision Table, State Transition."""

from datetime import date, timedelta
from decimal import Decimal

import pytest

from app.services.booking_state import BookingStatus, can_transition
from app.services.pricing import BookingRuleError, PromoRule, calculate_price, validate_stay

pytestmark = [pytest.mark.unit, pytest.mark.blackbox]
TODAY = date(2027, 6, 1)


def _stay(nights: int) -> int:
    ci = TODAY + timedelta(days=10)
    return validate_stay(ci, ci + timedelta(days=nights), TODAY)


# ---------- Boundary Value Analysis: 0, 1, 2, 29, 30, 31 nights -----------
@pytest.mark.parametrize("nights", [1, 2, 29, 30])
def test_bva_valid_durations(nights: int) -> None:
    assert _stay(nights) == nights


@pytest.mark.parametrize(("nights", "code"), [(0, "INVALID_DATES"), (31, "STAY_TOO_LONG")])
def test_bva_invalid_durations(nights: int, code: str) -> None:
    with pytest.raises(BookingRuleError) as err:
        _stay(nights)
    assert err.value.code == code


# ---------- Equivalence Partitioning -------------------------------------
@pytest.mark.parametrize(
    ("partition", "nights", "valid"),
    [("EP1 negative/zero", -3, False), ("EP2 valid 1..30", 15, True), ("EP3 > 30", 45, False)],
)
def test_equivalence_partitions(partition: str, nights: int, valid: bool) -> None:
    if valid:
        assert _stay(nights) == nights, partition
    else:
        with pytest.raises(BookingRuleError):
            _stay(nights)


# ---------- Decision Table: long stay × promo valid × promo min nights ----
PROMO = PromoRule("NAURYZ15", 15, 3, TODAY, TODAY + timedelta(days=60))
DECISION_TABLE = [
    # rule, nights, promo, expected discount %, or error code
    ("R1 short, no promo", 2, None, 0),
    ("R2 short, promo ok", 3, PROMO, 15),
    ("R3 short, promo min nights fail", 2, PROMO, "PROMO_MIN_NIGHTS"),
    ("R4 7+ nights, no promo", 7, None, 5),
    ("R5 7+ nights, promo ok", 7, PROMO, 20),
    ("R6 14+ nights, no promo", 14, None, 10),
    ("R7 14+ nights, promo ok", 14, PROMO, 25),
    ("R8 14+ nights, promo 25% -> cap 30", 14, PromoRule("BIG", 25, 1, TODAY, TODAY), 30),
]


@pytest.mark.parametrize(("rule", "nights", "promo", "expected"), DECISION_TABLE, ids=[r[0] for r in DECISION_TABLE])
def test_decision_table(rule: str, nights: int, promo: PromoRule | None, expected: int | str) -> None:
    if isinstance(expected, str):
        with pytest.raises(BookingRuleError) as err:
            calculate_price(Decimal("10000"), nights, promo, TODAY)
        assert err.value.code == expected
    else:
        assert calculate_price(Decimal("10000"), nights, promo, TODAY).discount_percent == expected


# ---------- State Transition Testing (full 5x5 matrix) --------------------
VALID = {
    ("pending", "confirmed"),
    ("pending", "cancelled"),
    ("confirmed", "checked_in"),
    ("confirmed", "cancelled"),
    ("checked_in", "completed"),
}
ALL = [(a.value, b.value) for a in BookingStatus for b in BookingStatus]


@pytest.mark.parametrize(("src", "dst"), ALL, ids=[f"{a}->{b}" for a, b in ALL])
def test_state_transition_matrix(src: str, dst: str) -> None:
    assert can_transition(src, dst) is ((src, dst) in VALID)
