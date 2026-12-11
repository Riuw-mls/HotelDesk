"""Pydantic request / response schemas (they also define the OpenAPI contract)."""

from __future__ import annotations

from datetime import date, datetime
from decimal import Decimal
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator

from app.services.validation import is_valid_email, normalize_email, password_problems

Lang = Literal["kk", "ru", "en"]


class ORM(BaseModel):
    model_config = ConfigDict(from_attributes=True)


# ---------------------------------------------------------------- auth ------
class RegisterIn(BaseModel):
    email: str = Field(max_length=254, examples=["aigerim@example.kz"])
    password: str = Field(min_length=1, max_length=128, examples=["Qonaq2026!"])
    full_name: str = Field(min_length=2, max_length=120, examples=["Айгерім Сәрсенова"])
    phone: str | None = Field(default=None, max_length=32)
    preferred_language: Lang = "kk"

    @field_validator("email")
    @classmethod
    def _email(cls, value: str) -> str:
        if not is_valid_email(value):
            raise ValueError("Invalid email format")
        return normalize_email(value)

    @field_validator("password")
    @classmethod
    def _password(cls, value: str) -> str:
        problems = password_problems(value)
        if problems:
            raise ValueError("Weak password: " + ", ".join(problems))
        return value

    @field_validator("full_name")
    @classmethod
    def _name(cls, value: str) -> str:
        cleaned = value.strip()
        if any(ch in cleaned for ch in "<>{}"):
            raise ValueError("Name contains forbidden characters")
        return cleaned


class LoginIn(BaseModel):
    email: str = Field(max_length=254)
    password: str = Field(max_length=128)


class TokenOut(BaseModel):
    access_token: str
    token_type: str = "bearer"  # noqa: S105  # OAuth2 token type name, not a password
    expires_in: int
    user: UserOut


class VerifyEmailIn(BaseModel):
    token: str = Field(min_length=10, max_length=64)


class UserOut(ORM):
    id: int
    email: str
    full_name: str
    phone: str | None
    role: str
    email_verified: bool
    is_active: bool
    preferred_language: str
    created_at: datetime


class RegisterOut(BaseModel):
    user: UserOut
    message: str
    verification_token: str | None = None


class ProfileUpdate(BaseModel):
    full_name: str | None = Field(default=None, min_length=2, max_length=120)
    phone: str | None = Field(default=None, max_length=32)
    preferred_language: Lang | None = None

    @field_validator("full_name")
    @classmethod
    def _name(cls, value: str | None) -> str | None:
        if value is not None and any(ch in value for ch in "<>{}"):
            raise ValueError("Name contains forbidden characters")
        return value


# --------------------------------------------------------------- catalog ----
class CityOut(ORM):
    id: int
    slug: str
    name_kk: str
    name_ru: str
    name_en: str
    region: str
    is_popular: bool
    hotels_count: int = 0
    min_price: Decimal | None = None


class AmenityOut(ORM):
    id: int
    code: str
    name_kk: str
    name_ru: str
    name_en: str


class RoomTypeOut(ORM):
    id: int
    code: str
    name_kk: str
    name_ru: str
    name_en: str


class RoomOut(ORM):
    id: int
    number: str
    capacity: int
    price_per_night: Decimal
    size_m2: int
    bed: str
    room_type: RoomTypeOut
    available: bool | None = None


class HotelCard(ORM):
    id: int
    name: str
    slug: str
    stars: int
    rating: Decimal
    reviews_count: int
    popularity: int
    address: str
    city: CityOut
    breakfast_included: bool
    art_style: str
    is_featured: bool
    min_price: Decimal | None = None
    available_rooms: int | None = None
    amenities: list[AmenityOut] = []
    description_kk: str = ""
    description_ru: str = ""
    description_en: str = ""


class ReviewOut(ORM):
    id: int
    hotel_id: int
    rating: int
    comment: str
    created_at: datetime
    author: str = ""
    is_visible: bool = True


class HotelDetail(HotelCard):
    house_rules: str
    check_in_time: str
    check_out_time: str
    rooms: list[RoomOut] = []
    reviews: list[ReviewOut] = []


class HotelPage(BaseModel):
    items: list[HotelCard]
    total: int
    page: int
    page_size: int


class OfferOut(ORM):
    code: str
    discount_percent: int
    min_nights: int
    valid_to: date
    title_kk: str
    title_ru: str
    title_en: str


# -------------------------------------------------------------- bookings ----
class QuoteIn(BaseModel):
    room_id: int = Field(gt=0, le=2_147_483_647)
    check_in: date
    check_out: date
    guests: int = Field(ge=1, le=8, default=1)
    promo_code: str | None = Field(default=None, max_length=30)


class QuoteOut(BaseModel):
    nights: int
    price_per_night: Decimal
    base_amount: Decimal
    long_stay_percent: int
    promo_percent: int
    discount_percent: int
    discount_amount: Decimal
    total_amount: Decimal
    available: bool


class BookingCreate(QuoteIn):
    special_requests: str = Field(default="", max_length=500)


class BookingUpdate(BaseModel):
    check_in: date
    check_out: date
    guests: int = Field(ge=1, le=8)
    special_requests: str | None = Field(default=None, max_length=500)


class StatusUpdate(BaseModel):
    status: Literal["pending", "confirmed", "checked_in", "completed", "cancelled"]


class PaymentIn(BaseModel):
    """Test-mode payment simulation. No card data is accepted or stored."""

    scenario: Literal["success", "declined"] = "success"


class PaymentOut(ORM):
    id: int
    booking_id: int
    amount: Decimal
    method: str
    status: str
    transaction_ref: str
    created_at: datetime


class BookingOut(ORM):
    id: int
    reference: str
    user_id: int
    hotel_id: int
    room_id: int
    hotel_name: str = ""
    city_name: str = ""
    room_number: str = ""
    room_type: str = ""
    check_in: date
    check_out: date
    guests: int
    nights: int
    base_amount: Decimal
    discount_percent: int
    discount_amount: Decimal
    total_amount: Decimal
    status: str
    special_requests: str
    created_at: datetime
    updated_at: datetime


# ------------------------------------------------------------- reviews ------
class ReviewIn(BaseModel):
    rating: int = Field(ge=1, le=10)
    comment: str = Field(min_length=3, max_length=1000)


# --------------------------------------------------------------- admin ------
class HotelIn(BaseModel):
    city_id: int = Field(gt=0, le=2_147_483_647)
    name: str = Field(min_length=2, max_length=120)
    stars: int = Field(ge=1, le=5)
    address: str = Field(min_length=3, max_length=200)
    description_kk: str = ""
    description_ru: str = ""
    description_en: str = ""
    house_rules: str = ""
    breakfast_included: bool = False
    art_style: str = Field(default="city", max_length=20)
    is_featured: bool = False
    amenity_codes: list[str] = []


class HotelPatch(BaseModel):
    name: str | None = Field(default=None, min_length=2, max_length=120)
    stars: int | None = Field(default=None, ge=1, le=5)
    address: str | None = Field(default=None, min_length=3, max_length=200)
    is_featured: bool | None = None
    is_active: bool | None = None
    breakfast_included: bool | None = None


class RoomIn(BaseModel):
    hotel_id: int = Field(gt=0, le=2_147_483_647)
    room_type_code: str
    number: str = Field(min_length=1, max_length=10)
    capacity: int = Field(ge=1, le=8)
    price_per_night: Decimal = Field(gt=0, le=Decimal("5000000"))
    size_m2: int = Field(default=20, ge=8, le=400)
    bed: str = "double"


class RoomPatch(BaseModel):
    price_per_night: Decimal | None = Field(default=None, gt=0, le=Decimal("5000000"))
    capacity: int | None = Field(default=None, ge=1, le=8)
    is_active: bool | None = None


class UserAdminPatch(BaseModel):
    role: Literal["user", "admin"] | None = None
    is_active: bool | None = None


class AuditOut(ORM):
    id: int
    user_id: int | None
    action: str
    entity: str
    entity_id: str
    details: dict[str, object]
    ip_address: str
    created_at: datetime


TokenOut.model_rebuild()
