"""Public catalog: cities, hotels search/filter/sort, hotel page, availability, offers."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import Annotated, Literal

from fastapi import APIRouter, HTTPException, Query
from sqlalchemy import exists, func, select
from sqlalchemy.orm import selectinload

from app.models import Amenity, City, Hotel, HotelAmenity, PromoCode, Room, RoomType
from app.routers.params import DbId
from app.schemas import (
    AmenityOut,
    CityOut,
    HotelCard,
    HotelDetail,
    HotelPage,
    OfferOut,
    QuoteIn,
    QuoteOut,
    RoomOut,
    RoomTypeOut,
)
from app.security import DbSession
from app.serializers import hotel_card, hotel_detail
from app.services import booking_service
from app.services.pricing import BookingRuleError, validate_stay

router = APIRouter(prefix="/api", tags=["catalog"])

SortKey = Literal["popularity", "price_asc", "price_desc", "rating", "stars"]


@router.get("/health", tags=["meta"])
def health(db: DbSession) -> dict[str, str]:
    db.execute(select(1))
    return {"status": "ok", "database": "ok"}


@router.get("/cities", response_model=list[CityOut])
def cities(db: DbSession) -> list[CityOut]:
    rows = db.execute(
        select(City, func.count(func.distinct(Hotel.id)), func.min(Room.price_per_night))
        .outerjoin(Hotel, (Hotel.city_id == City.id) & Hotel.is_active.is_(True))
        .outerjoin(Room, Room.hotel_id == Hotel.id)
        .group_by(City.id)
        .order_by(City.id)
    ).all()
    result = []
    for city, count, min_price in rows:
        out = CityOut.model_validate(city)
        out.hotels_count = count
        out.min_price = min_price
        result.append(out)
    return result


@router.get("/amenities", response_model=list[AmenityOut])
def amenities(db: DbSession) -> list[Amenity]:
    return list(db.scalars(select(Amenity).order_by(Amenity.id)))


@router.get("/room-types", response_model=list[RoomTypeOut])
def room_types(db: DbSession) -> list[RoomType]:
    return list(db.scalars(select(RoomType).order_by(RoomType.id)))


def _has_amenity(code: str):  # type: ignore[no-untyped-def]
    return exists().where(
        HotelAmenity.hotel_id == Hotel.id,
        HotelAmenity.amenity_id == Amenity.id,
        Amenity.code == code,
    )


@router.get("/hotels", response_model=HotelPage)
def search_hotels(
    db: DbSession,
    city: Annotated[str | None, Query(max_length=40, description="City slug")] = None,
    q: Annotated[str | None, Query(max_length=80, description="Text search by name")] = None,
    min_price: Annotated[Decimal | None, Query(ge=0)] = None,
    max_price: Annotated[Decimal | None, Query(ge=0)] = None,
    stars: Annotated[list[int] | None, Query()] = None,
    min_rating: Annotated[float | None, Query(ge=0, le=10)] = None,
    room_type: Annotated[str | None, Query(max_length=20)] = None,
    breakfast: bool | None = None,
    wifi: bool | None = None,
    parking: bool | None = None,
    pool: bool | None = None,
    check_in: date | None = None,
    check_out: date | None = None,
    guests: Annotated[int, Query(ge=1, le=8)] = 1,
    available_only: bool = False,
    sort: SortKey = "popularity",
    page: Annotated[int, Query(ge=1)] = 1,
    page_size: Annotated[int, Query(ge=1, le=50)] = 12,
) -> HotelPage:
    query = (
        select(Hotel)
        .join(City)
        .where(Hotel.is_active.is_(True))
        .options(selectinload(Hotel.rooms).joinedload(Room.room_type))
    )
    if city:
        query = query.where(City.slug == city)
    if q:
        query = query.where(Hotel.name.ilike(f"%{q.strip()}%"))
    if stars:
        query = query.where(Hotel.stars.in_(stars))
    if min_rating is not None:
        query = query.where(Hotel.rating >= min_rating)
    if breakfast:
        query = query.where(Hotel.breakfast_included.is_(True))
    for flag, code in ((wifi, "wifi"), (parking, "parking"), (pool, "pool")):
        if flag:
            query = query.where(_has_amenity(code))

    hotels = list(db.scalars(query).unique())
    booked: set[int] = set()
    dates_given = check_in is not None and check_out is not None
    if check_in is not None and check_out is not None:
        if check_out <= check_in:
            raise HTTPException(422, "check_out must be after check_in")
        booked = booking_service.booked_room_ids(db, check_in, check_out)

    cards: list[HotelCard] = []
    for hotel in hotels:
        rooms = [
            r
            for r in hotel.rooms
            if r.is_active
            and r.capacity >= guests
            and (room_type is None or r.room_type.code == room_type)
            and (min_price is None or r.price_per_night >= min_price)
            and (max_price is None or r.price_per_night <= max_price)
        ]
        if not rooms:
            continue
        free = [r for r in rooms if r.id not in booked] if dates_given else rooms
        if available_only and not free:
            continue
        cards.append(
            hotel_card(
                hotel,
                min_price=min(r.price_per_night for r in rooms),
                available_rooms=len(free) if dates_given else None,
            )
        )

    sorters = {
        "popularity": (lambda c: -c.popularity),
        "price_asc": (lambda c: c.min_price or 0),
        "price_desc": (lambda c: -(c.min_price or 0)),
        "rating": (lambda c: -c.rating),
        "stars": (lambda c: -c.stars),
    }
    cards.sort(key=sorters[sort])
    start = (page - 1) * page_size
    return HotelPage(items=cards[start : start + page_size], total=len(cards), page=page, page_size=page_size)


@router.get("/hotels/featured", response_model=list[HotelCard])
def featured(db: DbSession) -> list[HotelCard]:
    hotels = db.scalars(
        select(Hotel)
        .where(Hotel.is_featured.is_(True), Hotel.is_active.is_(True))
        .options(selectinload(Hotel.rooms))
        .order_by(Hotel.rating.desc())
        .limit(8)
    )
    return [hotel_card(h) for h in hotels]


@router.get("/hotels/{hotel_id}", response_model=HotelDetail)
def hotel_page(
    hotel_id: DbId,
    db: DbSession,
    check_in: date | None = None,
    check_out: date | None = None,
) -> HotelDetail:
    hotel = db.get(Hotel, hotel_id)
    if hotel is None or not hotel.is_active:
        raise HTTPException(404, "Hotel not found")
    booked = None
    if check_in and check_out and check_out > check_in:
        booked = booking_service.booked_room_ids(db, check_in, check_out)
    return hotel_detail(hotel, booked)


@router.get("/hotels/{hotel_id}/availability", response_model=list[RoomOut])
def availability(
    hotel_id: DbId,
    check_in: date,
    check_out: date,
    db: DbSession,
    guests: Annotated[int, Query(ge=1, le=8)] = 1,
) -> list[RoomOut]:
    hotel = db.get(Hotel, hotel_id)
    if hotel is None:
        raise HTTPException(404, "Hotel not found")
    try:
        validate_stay(check_in, check_out, date.today())
    except BookingRuleError as err:
        raise HTTPException(422, {"code": err.code, "message": err.message}) from err
    booked = booking_service.booked_room_ids(db, check_in, check_out)
    result = []
    for room in hotel.rooms:
        if room.is_active and room.capacity >= guests:
            out = RoomOut.model_validate(room)
            out.available = room.id not in booked
            result.append(out)
    return result


@router.get("/offers", response_model=list[OfferOut])
def offers(db: DbSession) -> list[PromoCode]:
    today = date.today()
    return list(
        db.scalars(
            select(PromoCode)
            .where(
                PromoCode.is_active.is_(True),
                PromoCode.valid_from <= today,
                PromoCode.valid_to >= today,
            )
            .order_by(PromoCode.discount_percent.desc())
        )
    )


@router.post("/bookings/quote", response_model=QuoteOut, tags=["bookings"])
def price_quote(payload: QuoteIn, db: DbSession) -> QuoteOut:
    room = db.get(Room, payload.room_id)
    if room is None or not room.is_active:
        raise HTTPException(404, "Room not found")
    try:
        price = booking_service.quote(
            db,
            room,
            check_in=payload.check_in,
            check_out=payload.check_out,
            guests=payload.guests,
            promo_code=payload.promo_code,
            today=date.today(),
        )
    except BookingRuleError as err:
        raise HTTPException(422, {"code": err.code, "message": err.message}) from err
    available = booking_service.is_room_available(db, room.id, payload.check_in, payload.check_out)
    return QuoteOut(**price.__dict__, available=available)
