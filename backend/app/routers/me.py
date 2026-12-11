"""Favorites and reviews of the signed-in user."""

from __future__ import annotations

from datetime import date
from decimal import ROUND_HALF_UP, Decimal

from fastapi import APIRouter, HTTPException, Request, status
from sqlalchemy import and_, func, or_, select

from app.audit import audit
from app.models import Booking, Favorite, Hotel, Review
from app.routers.params import DbId
from app.schemas import HotelCard, ReviewIn, ReviewOut
from app.security import CurrentUser, DbSession
from app.serializers import hotel_card, review_out

router = APIRouter(prefix="/api", tags=["profile"])


@router.get("/favorites", response_model=list[HotelCard])
def list_favorites(user: CurrentUser, db: DbSession) -> list[HotelCard]:
    favs = db.scalars(select(Favorite).where(Favorite.user_id == user.id).order_by(Favorite.created_at.desc()))
    return [hotel_card(f.hotel) for f in favs]


@router.post("/favorites/{hotel_id}", status_code=status.HTTP_201_CREATED)
def add_favorite(hotel_id: DbId, user: CurrentUser, db: DbSession) -> dict[str, int]:
    if db.get(Hotel, hotel_id) is None:
        raise HTTPException(404, "Hotel not found")
    if db.get(Favorite, (user.id, hotel_id)) is None:
        db.add(Favorite(user_id=user.id, hotel_id=hotel_id))
        db.commit()
    return {"hotel_id": hotel_id}


@router.delete("/favorites/{hotel_id}", status_code=status.HTTP_204_NO_CONTENT)
def remove_favorite(hotel_id: DbId, user: CurrentUser, db: DbSession) -> None:
    fav = db.get(Favorite, (user.id, hotel_id))
    if fav is None:
        raise HTTPException(404, "Not in favorites")
    db.delete(fav)
    db.commit()


def recalc_rating(db: DbSession, hotel: Hotel) -> None:
    avg, count = db.execute(
        select(func.avg(Review.rating), func.count(Review.id)).where(
            Review.hotel_id == hotel.id, Review.is_visible.is_(True)
        )
    ).one()
    hotel.rating = Decimal(str(avg or 0)).quantize(Decimal("0.1"), rounding=ROUND_HALF_UP)
    hotel.reviews_count = count


@router.post("/hotels/{hotel_id}/reviews", response_model=ReviewOut, status_code=201)
def add_review(hotel_id: DbId, payload: ReviewIn, user: CurrentUser, db: DbSession, request: Request) -> ReviewOut:
    hotel = db.get(Hotel, hotel_id)
    if hotel is None:
        raise HTTPException(404, "Hotel not found")
    stayed = db.scalar(
        select(func.count(Booking.id)).where(
            Booking.user_id == user.id,
            Booking.hotel_id == hotel_id,
            # BUG-004 (found in exploratory testing): a future confirmed booking used to be enough.
            # FR-14: only guests who have actually stayed (checked in / completed, or confirmed and arrived).
            or_(
                Booking.status.in_(["checked_in", "completed"]),
                and_(Booking.status == "confirmed", Booking.check_in <= date.today()),
            ),
        )
    )
    if not stayed:
        raise HTTPException(403, "Only guests who have stayed at this hotel can review it")
    if db.scalar(select(Review).where(Review.hotel_id == hotel_id, Review.user_id == user.id)):
        raise HTTPException(409, "You have already reviewed this hotel")
    review = Review(hotel_id=hotel_id, user_id=user.id, rating=payload.rating, comment=payload.comment.strip())
    db.add(review)
    db.flush()
    recalc_rating(db, hotel)
    audit(db, "review.create", user_id=user.id, entity="review", entity_id=review.id, request=request)
    db.commit()
    db.refresh(review)
    return review_out(review)


@router.get("/users/me/reviews", response_model=list[ReviewOut])
def my_reviews(user: CurrentUser, db: DbSession) -> list[ReviewOut]:
    return [review_out(r) for r in db.scalars(select(Review).where(Review.user_id == user.id))]
