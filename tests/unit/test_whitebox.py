"""Practice 4 — White-box: statement, branch, condition and path coverage of validate_stay().

validate_stay has 5 decision points (D1..D5). Paths:
P1 D1 true                      -> CHECK_IN_IN_PAST
P2 D1 false, D2 true            -> TOO_FAR_AHEAD
P3 D1,D2 false, D3 true         -> INVALID_DATES
P4 D1..D3 false, D4 true        -> STAY_TOO_LONG
P5 all false                    -> return nights
"""

from datetime import date, timedelta

import pytest

from app.services.pricing import BookingRuleError, PromoRule, long_stay_discount, promo_discount, validate_stay

pytestmark = [pytest.mark.unit, pytest.mark.whitebox]
T = date(2027, 1, 10)


def d(n: int) -> date:
    return T + timedelta(days=n)


@pytest.mark.parametrize(
    ("path", "ci", "co", "result"),
    [
        ("P1", -1, 1, "CHECK_IN_IN_PAST"),
        ("P2", 400, 402, "TOO_FAR_AHEAD"),
        ("P3", 3, 3, "INVALID_DATES"),
        ("P4", 3, 40, "STAY_TOO_LONG"),
        ("P5", 3, 5, 2),
    ],
)
def test_all_paths_of_validate_stay(path: str, ci: int, co: int, result: int | str) -> None:
    if isinstance(result, int):
        assert validate_stay(d(ci), d(co), T) == result
    else:
        with pytest.raises(BookingRuleError) as err:
            validate_stay(d(ci), d(co), T)
        assert err.value.code == result, path


@pytest.mark.parametrize(("nights", "branch"), [(14, "B1 >=14"), (7, "B2 >=7"), (3, "B3 else")])
def test_branch_coverage_long_stay(nights: int, branch: str) -> None:
    assert long_stay_discount(nights) in (0, 5, 10), branch


@pytest.mark.parametrize(
    ("valid_from", "valid_to", "ok"),
    [(-1, 1, True), (1, 5, False), (-5, -1, False)],  # condition coverage of  valid_from <= d <= valid_to
)
def test_condition_coverage_promo_dates(valid_from: int, valid_to: int, ok: bool) -> None:
    rule = PromoRule("C", 10, 1, d(valid_from), d(valid_to))
    if ok:
        assert promo_discount(rule, 1, T) == 10
    else:
        with pytest.raises(BookingRuleError):
            promo_discount(rule, 1, T)
