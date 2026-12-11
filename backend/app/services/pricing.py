"""Pure booking business rules: stay validation, nights, discounts and price.

All functions here are side-effect free so they are ideal targets for unit,
black-box (EP/BVA/decision table) and white-box (coverage) testing.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from decimal import ROUND_HALF_UP, Decimal

MIN_NIGHTS = 1
MAX_NIGHTS = 30
MAX_ADVANCE_DAYS = 365
LONG_STAY_7_PERCENT = 5
LONG_STAY_14_PERCENT = 10
MAX_TOTAL_DISCOUNT = 30


class BookingRuleError(ValueError):
    """Raised when a booking violates a business rule."""

    def __init__(self, code: str, message: str) -> None:
        super().__init__(message)
        self.code = code
        self.message = message


@dataclass(frozen=True)
class PromoRule:
    """Minimal promo-code data needed for pricing (decoupled from ORM)."""

    code: str
    discount_percent: int
    min_nights: int
    valid_from: date
    valid_to: date
    is_active: bool = True
    used_count: int = 0
    max_uses: int = 1000


@dataclass(frozen=True)
class PriceQuote:
    nights: int
    price_per_night: Decimal
    base_amount: Decimal
    long_stay_percent: int
    promo_percent: int
    discount_percent: int
    discount_amount: Decimal
    total_amount: Decimal


def calculate_nights(check_in: date, check_out: date) -> int:
    """Return the number of nights between two dates (check_out exclusive)."""
    return (check_out - check_in).days


def validate_stay(check_in: date, check_out: date, today: date) -> int:
    """Validate the requested dates and return the number of nights.

    Rules: check-in not in the past, not more than 365 days ahead,
    check-out after check-in, 1..30 nights.
    """
    if check_in < today:
        raise BookingRuleError("CHECK_IN_IN_PAST", "Check-in date cannot be in the past")
    if (check_in - today).days > MAX_ADVANCE_DAYS:
        raise BookingRuleError("TOO_FAR_AHEAD", "Bookings are accepted up to 365 days ahead")
    nights = calculate_nights(check_in, check_out)
    if nights < MIN_NIGHTS:
        raise BookingRuleError("INVALID_DATES", "Check-out must be after check-in")
    if nights > MAX_NIGHTS:
        raise BookingRuleError("STAY_TOO_LONG", f"Maximum stay is {MAX_NIGHTS} nights")
    return nights


def validate_guests(guests: int, capacity: int) -> None:
    """Guests must be at least 1 and not exceed the room capacity."""
    if guests < 1:
        raise BookingRuleError("INVALID_GUESTS", "At least one guest is required")
    if guests > capacity:
        raise BookingRuleError("CAPACITY_EXCEEDED", f"Room capacity is {capacity} guests")


def long_stay_discount(nights: int) -> int:
    """Long-stay discount percentage: 7–13 nights → 5 %, 14+ nights → 10 %."""
    if nights >= 14:
        return LONG_STAY_14_PERCENT
    if nights >= 7:
        return LONG_STAY_7_PERCENT
    return 0


def promo_discount(promo: PromoRule | None, nights: int, on_date: date) -> int:
    """Return the promo percentage or raise if the code cannot be applied."""
    if promo is None:
        return 0
    if not promo.is_active:
        raise BookingRuleError("PROMO_INACTIVE", "Promo code is not active")
    if not promo.valid_from <= on_date <= promo.valid_to:
        raise BookingRuleError("PROMO_EXPIRED", "Promo code is not valid for this date")
    if promo.used_count >= promo.max_uses:
        raise BookingRuleError("PROMO_EXHAUSTED", "Promo code usage limit reached")
    if nights < promo.min_nights:
        raise BookingRuleError(
            "PROMO_MIN_NIGHTS", f"Promo code requires at least {promo.min_nights} nights"
        )
    return promo.discount_percent


def _money(value: Decimal) -> Decimal:
    return value.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def calculate_price(
    price_per_night: Decimal,
    nights: int,
    promo: PromoRule | None = None,
    on_date: date | None = None,
) -> PriceQuote:
    """Compute the full price quote. Total discount is capped at 30 %."""
    if price_per_night <= 0:
        raise BookingRuleError("INVALID_PRICE", "Price per night must be positive")
    if not MIN_NIGHTS <= nights <= MAX_NIGHTS:
        raise BookingRuleError("STAY_TOO_LONG", f"Nights must be between 1 and {MAX_NIGHTS}")
    base = _money(price_per_night * nights)
    ls_pct = long_stay_discount(nights)
    pr_pct = promo_discount(promo, nights, on_date or date.today())
    total_pct = min(ls_pct + pr_pct, MAX_TOTAL_DISCOUNT)
    discount = _money(base * total_pct / Decimal(100))
    return PriceQuote(
        nights=nights,
        price_per_night=_money(price_per_night),
        base_amount=base,
        long_stay_percent=ls_pct,
        promo_percent=pr_pct,
        discount_percent=total_pct,
        discount_amount=discount,
        total_amount=base - discount,
    )


def ranges_overlap(a_start: date, a_end: date, b_start: date, b_end: date) -> bool:
    """Half-open interval overlap: [a_start, a_end) ∩ [b_start, b_end) ≠ ∅."""
    return a_start < b_end and b_start < a_end
