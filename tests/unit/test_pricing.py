"""Practice 3 & 6 — unit tests of pricing rules (AAA, positive/negative, boundary, exceptions)."""

from datetime import date, timedelta
from decimal import Decimal

import pytest

from app.services.pricing import (
    BookingRuleError,
    PromoRule,
    calculate_nights,
    calculate_price,
    long_stay_discount,
    promo_discount,
    ranges_overlap,
    validate_guests,
    validate_stay,
)

pytestmark = pytest.mark.unit
TODAY = date(2027, 3, 1)


@pytest.fixture
def promo() -> PromoRule:
    """Fixture: a valid 10 % promo code."""
    return PromoRule("QONAQ10", 10, 1, TODAY - timedelta(days=1), TODAY + timedelta(days=30))


def test_calculate_nights_aaa() -> None:
    # Arrange
    check_in, check_out = date(2027, 3, 10), date(2027, 3, 13)
    # Act
    nights = calculate_nights(check_in, check_out)
    # Assert
    assert nights == 3


def test_price_without_discount_positive() -> None:
    quote = calculate_price(Decimal("25000"), 3, on_date=TODAY)
    assert quote.base_amount == Decimal("75000.00")
    assert quote.discount_percent == 0
    assert quote.total_amount == Decimal("75000.00")


def test_price_with_promo(promo: PromoRule) -> None:
    quote = calculate_price(Decimal("20000"), 2, promo, TODAY)
    assert quote.promo_percent == 10
    assert quote.discount_amount == Decimal("4000.00")
    assert quote.total_amount == Decimal("36000.00")


def test_long_stay_and_promo_are_summed(promo: PromoRule) -> None:
    quote = calculate_price(Decimal("10000"), 14, promo, TODAY)
    assert (quote.long_stay_percent, quote.promo_percent, quote.discount_percent) == (10, 10, 20)
    assert quote.total_amount == Decimal("112000.00")


def test_total_discount_is_capped_at_30_percent() -> None:
    big = PromoRule("BIG", 25, 1, TODAY, TODAY)
    quote = calculate_price(Decimal("10000"), 14, big, TODAY)
    assert quote.discount_percent == 30


def test_price_rounding_half_up() -> None:
    quote = calculate_price(Decimal("33333.335"), 1, on_date=TODAY)
    assert quote.price_per_night == Decimal("33333.34")


@pytest.mark.parametrize(("nights", "expected"), [(1, 0), (6, 0), (7, 5), (13, 5), (14, 10), (30, 10)])
def test_long_stay_discount_boundaries(nights: int, expected: int) -> None:
    assert long_stay_discount(nights) == expected


def test_negative_price_raises() -> None:
    with pytest.raises(BookingRuleError) as err:
        calculate_price(Decimal("0"), 2, on_date=TODAY)
    assert err.value.code == "INVALID_PRICE"


@pytest.mark.parametrize("nights", [0, 31, -1])
def test_calculate_price_rejects_invalid_nights(nights: int) -> None:
    with pytest.raises(BookingRuleError, match="between 1 and 30"):
        calculate_price(Decimal("1000"), nights, on_date=TODAY)


def test_validate_stay_ok() -> None:
    assert validate_stay(TODAY + timedelta(days=5), TODAY + timedelta(days=8), TODAY) == 3


@pytest.mark.parametrize(
    ("ci_offset", "co_offset", "code"),
    [
        (-1, 2, "CHECK_IN_IN_PAST"),
        (366, 368, "TOO_FAR_AHEAD"),
        (5, 5, "INVALID_DATES"),
        (5, 4, "INVALID_DATES"),
        (5, 36, "STAY_TOO_LONG"),
    ],
)
def test_validate_stay_negative(ci_offset: int, co_offset: int, code: str) -> None:
    with pytest.raises(BookingRuleError) as err:
        validate_stay(TODAY + timedelta(days=ci_offset), TODAY + timedelta(days=co_offset), TODAY)
    assert err.value.code == code


def test_check_in_today_is_allowed() -> None:
    assert validate_stay(TODAY, TODAY + timedelta(days=1), TODAY) == 1


@pytest.mark.parametrize(("guests", "capacity"), [(1, 1), (2, 2), (1, 4)])
def test_validate_guests_ok(guests: int, capacity: int) -> None:
    validate_guests(guests, capacity)


@pytest.mark.parametrize(("guests", "capacity", "code"), [(0, 2, "INVALID_GUESTS"), (3, 2, "CAPACITY_EXCEEDED")])
def test_validate_guests_negative(guests: int, capacity: int, code: str) -> None:
    with pytest.raises(BookingRuleError) as err:
        validate_guests(guests, capacity)
    assert err.value.code == code


@pytest.mark.parametrize(
    ("rule", "nights", "code"),
    [
        (PromoRule("X", 10, 1, TODAY, TODAY, is_active=False), 1, "PROMO_INACTIVE"),
        (PromoRule("X", 10, 1, TODAY - timedelta(days=9), TODAY - timedelta(days=1)), 1, "PROMO_EXPIRED"),
        (PromoRule("X", 10, 1, TODAY, TODAY, used_count=5, max_uses=5), 1, "PROMO_EXHAUSTED"),
        (PromoRule("X", 15, 3, TODAY, TODAY), 2, "PROMO_MIN_NIGHTS"),
    ],
)
def test_promo_rejections(rule: PromoRule, nights: int, code: str) -> None:
    with pytest.raises(BookingRuleError) as err:
        promo_discount(rule, nights, TODAY)
    assert err.value.code == code


def test_no_promo_means_zero() -> None:
    assert promo_discount(None, 3, TODAY) == 0


@pytest.mark.parametrize(
    ("a", "b", "expected"),
    [
        ((1, 3), (3, 5), False),  # back-to-back stays are allowed
        ((1, 4), (3, 5), True),
        ((3, 5), (1, 4), True),
        ((1, 10), (2, 3), True),
        ((5, 6), (1, 2), False),
    ],
)
def test_ranges_overlap(a: tuple[int, int], b: tuple[int, int], expected: bool) -> None:
    def d(n: int) -> date:
        return TODAY + timedelta(days=n)

    assert ranges_overlap(d(a[0]), d(a[1]), d(b[0]), d(b[1])) is expected
