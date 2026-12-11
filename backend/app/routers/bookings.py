"""User bookings: create, list, view, modify, cancel, pay (test mode), PDF."""

from __future__ import annotations

from datetime import date

from fastapi import APIRouter, HTTPException, Request, Response, status
from sqlalchemy import select

from app.audit import audit
from app.models import Booking, Payment, User
from app.pdf import booking_confirmation_pdf
from app.routers.params import DbId
from app.schemas import BookingCreate, BookingOut, BookingUpdate, PaymentIn, PaymentOut
from app.security import CurrentUser, DbSession
from app.serializers import booking_out
from app.services import booking_service
from app.services.booking_service import ConflictError, NotFoundError
from app.services.booking_state import BookingStatus, InvalidTransitionError
from app.services.pricing import BookingRuleError

router = APIRouter(prefix="/api/bookings", tags=["bookings"])


def _rule_error(err: BookingRuleError) -> HTTPException:
    return HTTPException(status.HTTP_422_UNPROCESSABLE_CONTENT, {"code": err.code, "message": err.message})


def get_owned_booking(db: DbSession, booking_id: int, user: User) -> Booking:
    """Return the booking if it belongs to the user (admins may see all).

    A foreign booking returns 404 (not 403) so that IDs cannot be enumerated (IDOR).
    """
    booking = db.get(Booking, booking_id)
    if booking is None or (booking.user_id != user.id and user.role.name != "admin"):
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Booking not found")
    return booking


@router.post("", response_model=BookingOut, status_code=status.HTTP_201_CREATED)
def create(payload: BookingCreate, user: CurrentUser, db: DbSession, request: Request) -> BookingOut:
    if not user.email_verified:
        raise HTTPException(status.HTTP_403_FORBIDDEN, "Please verify your e-mail before booking")
    try:
        booking = booking_service.create_booking(
            db,
            user_id=user.id,
            room_id=payload.room_id,
            check_in=payload.check_in,
            check_out=payload.check_out,
            guests=payload.guests,
            promo_code=payload.promo_code,
            special_requests=payload.special_requests,
            today=date.today(),
        )
        audit(
            db,
            "booking.create",
            user_id=user.id,
            entity="booking",
            entity_id=booking.id,
            details={"room_id": payload.room_id, "total": str(booking.total_amount)},
            request=request,
        )
        db.commit()
    except BookingRuleError as err:
        db.rollback()
        raise _rule_error(err) from err
    except ConflictError as err:
        db.rollback()
        raise HTTPException(status.HTTP_409_CONFLICT, str(err)) from err
    except NotFoundError as err:
        db.rollback()
        raise HTTPException(status.HTTP_404_NOT_FOUND, str(err)) from err
    db.refresh(booking)
    return booking_out(booking)


@router.get("", response_model=list[BookingOut])
def my_bookings(user: CurrentUser, db: DbSession, scope: str = "all") -> list[BookingOut]:
    query = select(Booking).where(Booking.user_id == user.id).order_by(Booking.check_in.desc())
    if scope == "active":
        query = query.where(Booking.status.in_(booking_service.ACTIVE))
    elif scope == "history":
        query = query.where(Booking.status.in_(["completed", "cancelled"]))
    return [booking_out(b) for b in db.scalars(query)]


@router.get("/{booking_id}", response_model=BookingOut)
def get_booking(booking_id: DbId, user: CurrentUser, db: DbSession) -> BookingOut:
    return booking_out(get_owned_booking(db, booking_id, user))


@router.put("/{booking_id}", response_model=BookingOut)
def modify(booking_id: DbId, payload: BookingUpdate, user: CurrentUser, db: DbSession, request: Request) -> BookingOut:
    booking = get_owned_booking(db, booking_id, user)
    old = {"check_in": str(booking.check_in), "check_out": str(booking.check_out), "guests": booking.guests}
    try:
        booking_service.modify_booking(
            db,
            booking,
            check_in=payload.check_in,
            check_out=payload.check_out,
            guests=payload.guests,
            special_requests=payload.special_requests,
            today=date.today(),
        )
        audit(
            db,
            "booking.modify",
            user_id=user.id,
            entity="booking",
            entity_id=booking.id,
            details={"old": old},
            request=request,
        )
        db.commit()
    except BookingRuleError as err:
        db.rollback()
        raise _rule_error(err) from err
    except ConflictError as err:
        db.rollback()
        raise HTTPException(status.HTTP_409_CONFLICT, str(err)) from err
    db.refresh(booking)
    return booking_out(booking)


@router.post("/{booking_id}/cancel", response_model=BookingOut)
def cancel(booking_id: DbId, user: CurrentUser, db: DbSession, request: Request) -> BookingOut:
    booking = get_owned_booking(db, booking_id, user)
    try:
        was_confirmed = booking.status == BookingStatus.CONFIRMED.value
        booking_service.change_status(db, booking, BookingStatus.CANCELLED.value)
    except InvalidTransitionError as err:
        db.rollback()
        raise HTTPException(status.HTTP_409_CONFLICT, str(err)) from err
    if was_confirmed:
        paid = [p for p in booking.payments if p.status == "succeeded"]
        for payment in paid:
            db.add(
                Payment(
                    booking_id=booking.id,
                    amount=payment.amount,
                    method="test_mode",
                    status="refunded",
                    transaction_ref=payment.transaction_ref + "-R",
                )
            )
    audit(db, "booking.cancel", user_id=user.id, entity="booking", entity_id=booking.id, request=request)
    db.commit()
    db.refresh(booking)
    return booking_out(booking)


@router.post("/{booking_id}/pay", response_model=PaymentOut)
def pay(booking_id: DbId, payload: PaymentIn, user: CurrentUser, db: DbSession, request: Request) -> Payment:
    booking = get_owned_booking(db, booking_id, user)
    try:
        payment = booking_service.pay_booking(db, booking, payload.scenario)
    except BookingRuleError as err:
        db.rollback()
        raise HTTPException(status.HTTP_409_CONFLICT, {"code": err.code, "message": err.message}) from err
    audit(
        db,
        "payment." + payment.status,
        user_id=user.id,
        entity="booking",
        entity_id=booking.id,
        details={"amount": str(payment.amount), "mode": "test"},
        request=request,
    )
    db.commit()
    if payment.status == "failed":
        raise HTTPException(status.HTTP_402_PAYMENT_REQUIRED, "Test payment declined")
    return payment


@router.get("/{booking_id}/payments", response_model=list[PaymentOut])
def payments(booking_id: DbId, user: CurrentUser, db: DbSession) -> list[Payment]:
    return list(get_owned_booking(db, booking_id, user).payments)


@router.get("/{booking_id}/confirmation.pdf", response_class=Response)
def confirmation_pdf(booking_id: DbId, user: CurrentUser, db: DbSession) -> Response:
    booking = get_owned_booking(db, booking_id, user)
    if booking.status not in ("confirmed", "checked_in", "completed"):
        raise HTTPException(status.HTTP_409_CONFLICT, "Confirmation is available after payment")
    return Response(
        booking_confirmation_pdf(booking),
        media_type="application/pdf",
        headers={"Content-Disposition": f'attachment; filename="{booking.reference}.pdf"'},
    )
