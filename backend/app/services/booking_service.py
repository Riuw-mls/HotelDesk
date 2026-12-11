"""DB-aware booking service: availability, creation, modification, cancellation.

Double-booking protection has two layers:
1. Application layer — the room row is locked with SELECT ... FOR UPDATE, so
   concurrent requests for the same room are serialized, then an overlap query
   checks active bookings.
2. Database layer — a PostgreSQL EXCLUDE constraint (btree_gist) rejects any
   overlapping active booking for the same room even if application code is
   bypassed. IntegrityError from it is translated into HTTP 409.
"""

from __future__ import annotations

import secrets
from datetime import date
from decimal import Decimal

from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models import Booking, Payment, PromoCode, Room
from app.services.booking_state import (
    ACTIVE_STATUSES,
    MODIFIABLE_STATUSES,
    BookingStatus,
    transition,
)
from app.services.pricing import (
    BookingRuleError,
    PriceQuote,
    PromoRule,
    calculate_price,
    validate_guests,
    validate_stay,
)


class ConflictError(Exception):
    """The room is already booked for (part of) the requested period."""


class NotFoundError(Exception):
    pass


ACTIVE = [s.value for s in ACTIVE_STATUSES]


def _promo_rule(promo: PromoCode) -> PromoRule:
    return PromoRule(
        code=promo.code,
        discount_percent=promo.discount_percent,
        min_nights=promo.min_nights,
        valid_from=promo.valid_from,
        valid_to=promo.valid_to,
        is_active=promo.is_active,
        used_count=promo.used_count,
        max_uses=promo.max_uses,
    )


def find_promo(db: Session, code: str | None) -> PromoCode | None:
    if not code:
        return None
    promo = db.scalar(select(PromoCode).where(func.upper(PromoCode.code) == code.strip().upper()))
    if promo is None:
        raise BookingRuleError("PROMO_NOT_FOUND", "Promo code not found")
    return promo


def is_room_available(
    db: Session, room_id: int, check_in: date, check_out: date, exclude_booking: int | None = None
) -> bool:
    query = select(func.count(Booking.id)).where(
        Booking.room_id == room_id,
        Booking.status.in_(ACTIVE),
        Booking.check_in < check_out,
        Booking.check_out > check_in,
    )
    if exclude_booking is not None:
        query = query.where(Booking.id != exclude_booking)
    return (db.scalar(query) or 0) == 0


def booked_room_ids(db: Session, check_in: date, check_out: date) -> set[int]:
    rows = db.scalars(
        select(Booking.room_id).where(
            Booking.status.in_(ACTIVE),
            Booking.check_in < check_out,
            Booking.check_out > check_in,
        )
    )
    return set(rows)


def quote(
    db: Session,
    room: Room,
    *,
    check_in: date,
    check_out: date,
    guests: int,
    promo_code: str | None,
    today: date,
) -> PriceQuote:
    nights = validate_stay(check_in, check_out, today)
    validate_guests(guests, room.capacity)
    promo = find_promo(db, promo_code)
    return calculate_price(Decimal(room.price_per_night), nights, _promo_rule(promo) if promo else None, today)


def _new_reference() -> str:
    return "QH-" + secrets.token_hex(4).upper()


def create_booking(
    db: Session,
    *,
    user_id: int,
    room_id: int,
    check_in: date,
    check_out: date,
    guests: int,
    promo_code: str | None,
    special_requests: str,
    today: date,
) -> Booking:
    """Create a pending booking atomically. Caller handles commit/rollback."""
    room = db.scalar(select(Room).where(Room.id == room_id, Room.is_active.is_(True)).with_for_update(of=Room))
    if room is None:
        raise NotFoundError("Room not found")
    price = quote(db, room, check_in=check_in, check_out=check_out, guests=guests, promo_code=promo_code, today=today)
    if not is_room_available(db, room.id, check_in, check_out):
        raise ConflictError("Room is already booked for the selected dates")
    promo = find_promo(db, promo_code)
    booking = Booking(
        reference=_new_reference(),
        user_id=user_id,
        room_id=room.id,
        hotel_id=room.hotel_id,
        promo_code_id=promo.id if promo else None,
        check_in=check_in,
        check_out=check_out,
        guests=guests,
        nights=price.nights,
        base_amount=price.base_amount,
        discount_percent=price.discount_percent,
        discount_amount=price.discount_amount,
        total_amount=price.total_amount,
        status=BookingStatus.PENDING.value,
        special_requests=special_requests,
    )
    db.add(booking)
    if promo is not None:
        promo.used_count += 1
    try:
        db.flush()
    except IntegrityError as exc:  # exclusion constraint = last line of defence
        raise ConflictError("Room is already booked for the selected dates") from exc
    return booking


def modify_booking(
    db: Session,
    booking: Booking,
    *,
    check_in: date,
    check_out: date,
    guests: int,
    special_requests: str | None,
    today: date,
) -> Booking:
    if BookingStatus(booking.status) not in MODIFIABLE_STATUSES:
        raise BookingRuleError("NOT_MODIFIABLE", f"Booking in status {booking.status} cannot be changed")
    room = db.scalar(select(Room).where(Room.id == booking.room_id).with_for_update(of=Room))
    if room is None:  # FK guarantees the room exists; explicit guard instead of assert (Bandit B101)
        raise BookingRuleError("ROOM_NOT_FOUND", "Room not found")
    nights = validate_stay(check_in, check_out, today)
    validate_guests(guests, room.capacity)
    if not is_room_available(db, room.id, check_in, check_out, exclude_booking=booking.id):
        raise ConflictError("Room is already booked for the selected dates")
    price = calculate_price(Decimal(room.price_per_night), nights)
    if booking.promo_code_id:
        promo = db.get(PromoCode, booking.promo_code_id)
        if promo is not None:
            try:
                price = calculate_price(Decimal(room.price_per_night), nights, _promo_rule(promo), today)
            except BookingRuleError:
                booking.promo_code_id = None
    booking.check_in, booking.check_out, booking.guests = check_in, check_out, guests
    booking.nights = price.nights
    booking.base_amount = price.base_amount
    booking.discount_percent = price.discount_percent
    booking.discount_amount = price.discount_amount
    booking.total_amount = price.total_amount
    if special_requests is not None:
        booking.special_requests = special_requests
    try:
        db.flush()
    except IntegrityError as exc:
        raise ConflictError("Room is already booked for the selected dates") from exc
    return booking


def change_status(db: Session, booking: Booking, target: str) -> Booking:
    booking.status = transition(booking.status, target).value
    db.flush()
    return booking


def pay_booking(db: Session, booking: Booking, scenario: str) -> Payment:
    """Simulated payment in test mode: no real card data, no real money."""
    if booking.status != BookingStatus.PENDING.value:
        raise BookingRuleError("NOT_PAYABLE", "Only pending bookings can be paid")
    ok = scenario == "success"
    payment = Payment(
        booking_id=booking.id,
        amount=booking.total_amount,
        method="test_mode",
        status="succeeded" if ok else "failed",
        transaction_ref="TEST-" + secrets.token_hex(8).upper(),
    )
    db.add(payment)
    if ok:
        change_status(db, booking, BookingStatus.CONFIRMED.value)
    db.flush()
    return payment
