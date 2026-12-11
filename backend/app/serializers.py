"""Helpers that convert ORM objects into response schemas."""

from __future__ import annotations

from decimal import Decimal

from app.models import Booking, Hotel, Review
from app.schemas import BookingOut, CityOut, HotelCard, HotelDetail, ReviewOut, RoomOut


def review_out(review: Review) -> ReviewOut:
    out = ReviewOut.model_validate(review)
    name = review.user.full_name if review.user else "Guest"
    parts = name.split()
    out.author = parts[0] + (f" {parts[1][0]}." if len(parts) > 1 else "")
    return out


def hotel_card(
    hotel: Hotel, min_price: Decimal | None = None, available_rooms: int | None = None
) -> HotelCard:
    card = HotelCard.model_validate(hotel)
    card.city = CityOut.model_validate(hotel.city)
    prices = [r.price_per_night for r in hotel.rooms if r.is_active]
    card.min_price = min_price if min_price is not None else (min(prices) if prices else None)
    card.available_rooms = available_rooms
    return card


def hotel_detail(hotel: Hotel, booked: set[int] | None = None) -> HotelDetail:
    card = hotel_card(hotel)
    rooms = []
    for room in hotel.rooms:
        if not room.is_active:
            continue
        out = RoomOut.model_validate(room)
        out.available = None if booked is None else room.id not in booked
        rooms.append(out)
    reviews = sorted(
        (r for r in hotel.reviews if r.is_visible), key=lambda r: r.created_at, reverse=True
    )
    return HotelDetail(
        **card.model_dump(exclude={"city"}),
        city=card.city,
        house_rules=hotel.house_rules,
        check_in_time=hotel.check_in_time,
        check_out_time=hotel.check_out_time,
        rooms=rooms,
        reviews=[review_out(r) for r in reviews[:20]],
    )


def booking_out(booking: Booking) -> BookingOut:
    out = BookingOut.model_validate(booking)
    out.hotel_name = booking.hotel.name
    out.city_name = booking.hotel.city.name_en
    out.room_number = booking.room.number
    out.room_type = booking.room.room_type.code
    return out
