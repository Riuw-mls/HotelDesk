"""Seed QonaqHub with DEMO data.

IMPORTANT: every hotel, price, rating and review below is fictional demo data
created for the exam project. It is NOT real market data.

Usage:  python seed_data/seed.py [--reset]
Demo accounts (test values only, documented in README / QUICK_START):
    admin@qonaqhub.kz   / QonaqAdmin2026!
    aigerim@qonaqhub.kz / QonaqUser2026!
    loadtest01..50@qonaqhub.kz / LoadTest2026!  (performance tests)
"""

from __future__ import annotations

import random
import sys
from datetime import date, timedelta
from decimal import Decimal
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "backend"))

from sqlalchemy import text
from sqlalchemy.orm import Session

from app.db import SessionLocal
from app.models import (
    Amenity,
    AuditLog,
    Booking,
    City,
    Hotel,
    Payment,
    PromoCode,
    Review,
    Role,
    Room,
    RoomType,
    User,
)
from app.security import hash_password

RNG = random.Random(2026)  # nosec B311  # deterministic demo data, not used for security

CITIES = [
    # slug, kk, ru, en, region, popular, art
    ("astana", "Астана", "Астана", "Astana", "Astana city", True, "skyline"),
    ("almaty", "Алматы", "Алматы", "Almaty", "Almaty city", True, "mountain"),
    ("shymkent", "Шымкент", "Шымкент", "Shymkent", "Shymkent city", True, "garden"),
    ("aktau", "Ақтау", "Актау", "Aktau", "Mangystau region", True, "sea"),
    ("turkestan", "Түркістан", "Туркестан", "Turkestan", "Turkestan region", True, "heritage"),
    ("karaganda", "Қарағанды", "Караганда", "Karaganda", "Karaganda region", False, "city"),
    ("kokshetau", "Көкшетау", "Кокшетау", "Kokshetau", "Akmola region", False, "lake"),
    ("burabay", "Бурабай", "Бурабай", "Burabay", "Akmola region", True, "forest"),
]

# 4 fictional hotels per city (name, stars, street, base price KZT, breakfast, amenities)
HOTELS: dict[str, list[tuple[str, int, str, int, bool, list[str]]]] = {
    "astana": [
        (
            "Esil Crown Residence",
            5,
            "Mangilik El ave. 18",
            62000,
            True,
            ["wifi", "parking", "pool", "spa", "gym", "restaurant"],
        ),
        ("Baiterek View Hotel", 4, "Kunayev st. 12", 38000, True, ["wifi", "parking", "gym", "restaurant"]),
        ("Saryarka Business Inn", 3, "Kenesary st. 41", 24000, False, ["wifi", "parking"]),
        ("Nomad Loft Astana", 3, "Turan ave. 37", 21000, False, ["wifi", "ac"]),
    ],
    "almaty": [
        (
            "Alatau Peaks Hotel",
            5,
            "Al-Farabi ave. 77",
            68000,
            True,
            ["wifi", "parking", "pool", "spa", "gym", "restaurant"],
        ),
        ("Kok-Tobe Garden Suites", 4, "Dostyk ave. 104", 41000, True, ["wifi", "parking", "restaurant", "ac"]),
        ("Medeu Mountain Lodge", 4, "Gornaya st. 550", 45000, True, ["wifi", "parking", "spa", "pet_friendly"]),
        ("Arbat Boutique Rooms", 3, "Zhibek Zholy st. 50", 23000, False, ["wifi"]),
    ],
    "shymkent": [
        ("Shymkent Silk Palace", 5, "Tauke Khan ave. 9", 52000, True, ["wifi", "parking", "pool", "restaurant", "gym"]),
        ("Ordabasy Comfort", 4, "Kazybek Bi st. 23", 30000, True, ["wifi", "parking", "ac"]),
        ("Southern Orchard Hotel", 3, "Respublika ave. 15", 19000, False, ["wifi", "parking", "kids_club"]),
        ("Al-Farabi Square Inn", 3, "Al-Farabi sq. 3", 18000, False, ["wifi"]),
    ],
    "aktau": [
        (
            "Caspian Pearl Resort",
            5,
            "14th microdistrict, 1",
            64000,
            True,
            ["wifi", "parking", "pool", "spa", "restaurant", "kids_club"],
        ),
        ("Mangystau Bay Hotel", 4, "11th microdistrict, 32", 36000, True, ["wifi", "parking", "pool"]),
        ("Seaside Breeze Aktau", 3, "9th microdistrict, 4", 22000, False, ["wifi", "ac"]),
        ("Desert Rose Guest House", 2, "3rd microdistrict, 18", 14000, True, ["wifi", "parking"]),
    ],
    "turkestan": [
        (
            "Yasawi Heritage Hotel",
            5,
            "Tauke Khan ave. 2",
            55000,
            True,
            ["wifi", "parking", "pool", "restaurant", "spa"],
        ),
        ("Silk Road Caravanserai", 4, "Esim Khan st. 8", 33000, True, ["wifi", "parking", "restaurant"]),
        ("Turan Oasis Inn", 3, "Bekzat Sattarkhanov ave. 21", 20000, True, ["wifi", "ac"]),
        ("Old City Courtyard", 2, "Kozhanov st. 5", 13000, False, ["wifi"]),
    ],
    "karaganda": [
        ("Steppe Star Karaganda", 4, "Bukhar Zhyrau ave. 52", 29000, True, ["wifi", "parking", "gym", "restaurant"]),
        ("Miners' Park Hotel", 3, "Erubaev st. 37", 19000, True, ["wifi", "parking"]),
        ("Central Square Suites", 4, "Gogol st. 41", 27000, False, ["wifi", "parking", "pool"]),
        ("Karaganda Budget Stay", 2, "Stroiteley ave. 6", 12000, False, ["wifi"]),
    ],
    "kokshetau": [
        ("Kopa Lake Hotel", 4, "Abay st. 96", 26000, True, ["wifi", "parking", "restaurant", "pet_friendly"]),
        ("Kokshe Hills Inn", 3, "Auezov st. 189", 17000, True, ["wifi", "parking"]),
        ("Blue Valley Residence", 4, "Gorky st. 30", 28000, False, ["wifi", "parking", "spa"]),
        ("Northern Light Hostel", 2, "Akan Seri st. 11", 9000, False, ["wifi"]),
    ],
    "burabay": [
        (
            "Burabay Pine Resort",
            5,
            "Shchuchinsk–Burabay road, 7 km",
            72000,
            True,
            ["wifi", "parking", "pool", "spa", "restaurant", "kids_club"],
        ),
        (
            "Okzhetpes Eco Lodge",
            4,
            "Kenesary st. 22, Burabay",
            43000,
            True,
            ["wifi", "parking", "pet_friendly", "restaurant"],
        ),
        ("Zhumbaktas Lake Cottages", 4, "Lakeside, Burabay", 39000, False, ["wifi", "parking", "pool"]),
        ("Borovoe Family Camp", 3, "Kurortnaya st. 4, Burabay", 21000, True, ["wifi", "parking", "kids_club"]),
    ],
}

AMENITIES = [
    ("wifi", "Wi-Fi", "Wi-Fi", "Wi-Fi"),
    ("parking", "Тұрақ", "Парковка", "Parking"),
    ("pool", "Бассейн", "Бассейн", "Pool"),
    ("spa", "SPA", "SPA", "Spa"),
    ("gym", "Фитнес-зал", "Фитнес-зал", "Gym"),
    ("restaurant", "Мейрамхана", "Ресторан", "Restaurant"),
    ("kids_club", "Балалар клубы", "Детский клуб", "Kids club"),
    ("pet_friendly", "Үй жануарларымен", "Можно с питомцами", "Pet friendly"),
    ("ac", "Кондиционер", "Кондиционер", "Air conditioning"),
]

ROOM_TYPES = [
    # code, kk, ru, en, capacity, price multiplier, size
    ("standard", "Стандарт", "Стандарт", "Standard", 2, Decimal("1.00"), 22),
    ("deluxe", "Делюкс", "Делюкс", "Deluxe", 2, Decimal("1.45"), 30),
    ("family", "Отбасылық", "Семейный", "Family", 4, Decimal("1.70"), 42),
    ("suite", "Люкс", "Люкс", "Suite", 3, Decimal("2.40"), 58),
]

DESC = {
    "kk": "{name} — {city} қаласындағы {stars} жұлдызды қонақүй. Жайлы нөмірлер, сапалы қызмет және қаланың басты орындарына ыңғайлы қолжетімділік. (Демо-деректер)",
    "ru": "{name} — {stars}-звёздочный отель в городе {city}. Комфортные номера, внимательный сервис и удобный доступ к главным местам города. (Демо-данные)",
    "en": "{name} is a {stars}-star hotel in {city}. Comfortable rooms, attentive service and easy access to the city's main sights. (Demo data)",
}
RULES = (
    "Check-in from 14:00, check-out until 12:00. Non-smoking rooms. Quiet hours 23:00–07:00. "
    "Identity document required at check-in. Free cancellation before check-in date."
)

REVIEW_TEXTS = [
    "Өте таза және жайлы, персонал мейірімді.",
    "Отличное расположение, завтрак вкусный.",
    "Great location and friendly staff, would come back.",
    "Номер просторный, но Wi-Fi иногда медленный.",
    "Бағасына сай сапа, ұсынамын.",
    "Clean rooms, quiet at night, good value.",
    "Хороший сервис, быстрое заселение.",
    "Көрінісі керемет, таңғы ас жақсы.",
]

FIRST = [
    "Айгерім",
    "Нұрлан",
    "Дана",
    "Ерлан",
    "Алия",
    "Тимур",
    "Камила",
    "Арман",
    "Жанар",
    "Олжас",
    "Madina",
    "Daniyar",
    "Svetlana",
    "Ruslan",
    "Asel",
    "Bekzat",
    "Ainur",
    "Marat",
    "Gulnara",
    "Sanzhar",
]
LAST = ["Сәрсенова", "Ахметов", "Құрманова", "Жұмабаев", "Omarova", "Ivanov", "Tulegenova", "Seitkali"]


def reset(db: Session) -> None:
    db.execute(
        text(
            "TRUNCATE audit_logs, payments, reviews, favorites, bookings, promo_codes, rooms, "
            "hotel_amenities, hotels, amenities, room_types, cities, users, roles RESTART IDENTITY CASCADE"
        )
    )
    db.commit()


def seed(db: Session) -> dict[str, int]:
    today = date.today()
    roles = {
        name: Role(name=name, description=desc)
        for name, desc in [("user", "Registered customer"), ("admin", "Administrator")]
    }
    db.add_all(roles.values())

    amenities = {c: Amenity(code=c, name_kk=kk, name_ru=ru, name_en=en) for c, kk, ru, en in AMENITIES}
    db.add_all(amenities.values())
    room_types = {c[0]: RoomType(code=c[0], name_kk=c[1], name_ru=c[2], name_en=c[3]) for c in ROOM_TYPES}
    db.add_all(room_types.values())
    db.flush()

    user_hash = hash_password("QonaqUser2026!")
    admin = User(
        email="admin@qonaqhub.kz",
        full_name="QonaqHub Admin",
        password_hash=hash_password("QonaqAdmin2026!"),
        role_id=roles["admin"].id,
        email_verified=True,
        preferred_language="kk",
    )
    aigerim = User(
        email="aigerim@qonaqhub.kz",
        full_name="Айгерім Сәрсенова",
        phone="+7 701 000 00 01",
        password_hash=user_hash,
        role_id=roles["user"].id,
        email_verified=True,
    )
    db.add_all([admin, aigerim])
    guests = []
    for i in range(40):
        name = f"{FIRST[i % len(FIRST)]} {LAST[i % len(LAST)]}"
        guests.append(
            User(
                email=f"guest{i + 1:02d}@demo.qonaqhub.kz",
                full_name=name,
                password_hash=user_hash,
                role_id=roles["user"].id,
                email_verified=True,
            )
        )
    load_hash = hash_password("LoadTest2026!")
    for i in range(50):
        guests_lt = User(
            email=f"loadtest{i + 1:02d}@qonaqhub.kz",
            full_name=f"Load Test {i + 1:02d}",
            password_hash=load_hash,
            role_id=roles["user"].id,
            email_verified=True,
        )
        db.add(guests_lt)
    db.add_all(guests)
    db.flush()

    hotels: list[Hotel] = []
    for slug, kk, ru, en, region, popular, art in CITIES:
        city = City(slug=slug, name_kk=kk, name_ru=ru, name_en=en, region=region, is_popular=popular)
        db.add(city)
        db.flush()
        for idx, (name, stars, street, base, breakfast, am) in enumerate(HOTELS[slug]):
            hotel = Hotel(
                city_id=city.id,
                name=name,
                slug=name.lower().replace(" ", "-").replace("'", "").replace("–", "-"),
                stars=stars,
                address=f"{street}, {en}",
                breakfast_included=breakfast,
                art_style=art,
                is_featured=idx == 0 or (stars >= 4 and idx == 2),
                popularity=RNG.randint(40, 980),
                description_kk=DESC["kk"].format(name=name, city=kk, stars=stars),
                description_ru=DESC["ru"].format(name=name, city=ru, stars=stars),
                description_en=DESC["en"].format(name=name, city=en, stars=stars),
                house_rules=RULES,
            )
            hotel.amenities = [amenities[a] for a in am]
            types = ["standard", "deluxe", "family"] + (["suite"] if stars >= 4 else [])
            number = 100
            for code in types:
                _, _, _, _, cap, mult, size = next(t for t in ROOM_TYPES if t[0] == code)
                for _ in range(2 if code in ("standard", "deluxe") else 1):
                    number += 1
                    hotel.rooms.append(
                        Room(
                            room_type_id=room_types[code].id,
                            number=str(number),
                            capacity=cap,
                            price_per_night=(Decimal(base) * mult).quantize(Decimal("1")),
                            size_m2=size,
                            bed="twin" if code == "family" else "king" if code == "suite" else "double",
                        )
                    )
            db.add(hotel)
            hotels.append(hotel)
    db.flush()

    db.add_all(
        [
            PromoCode(
                code="QONAQ10",
                discount_percent=10,
                min_nights=1,
                valid_from=today - timedelta(days=30),
                valid_to=today + timedelta(days=365),
                title_kk="Алғашқы брондауға −10%",
                title_ru="−10% на первое бронирование",
                title_en="−10% on your first booking",
            ),
            PromoCode(
                code="NAURYZ15",
                discount_percent=15,
                min_nights=3,
                valid_from=today - timedelta(days=10),
                valid_to=today + timedelta(days=200),
                title_kk="Наурыз: 3+ түнге −15%",
                title_ru="Наурыз: −15% от 3 ночей",
                title_en="Nauryz: −15% for 3+ nights",
            ),
            PromoCode(
                code="BURABAY20",
                discount_percent=20,
                min_nights=5,
                valid_from=today - timedelta(days=5),
                valid_to=today + timedelta(days=120),
                title_kk="Бурабай: 5+ түнге −20%",
                title_ru="Бурабай: −20% от 5 ночей",
                title_en="Burabay: −20% for 5+ nights",
            ),
            PromoCode(
                code="EXPIRED5",
                discount_percent=5,
                min_nights=1,
                valid_from=today - timedelta(days=90),
                valid_to=today - timedelta(days=1),
                title_en="Expired demo code",
            ),
            PromoCode(
                code="DISABLED7",
                discount_percent=7,
                min_nights=1,
                valid_from=today - timedelta(days=90),
                valid_to=today + timedelta(days=90),
                is_active=False,
                title_en="Inactive demo code",
            ),
        ]
    )

    # --- demo bookings: 12 months of history + upcoming, no overlaps per room ---
    occupied: dict[int, list[tuple[date, date]]] = {}
    all_rooms = [r for h in hotels for r in h.rooms]
    bookings = 0
    reviewers: dict[int, set[int]] = {}
    for _ in range(420):
        room = RNG.choice(all_rooms)
        offset = RNG.randint(-360, 60)
        nights = RNG.choice([1, 2, 2, 3, 3, 4, 5, 7])
        ci = today + timedelta(days=offset)
        co = ci + timedelta(days=nights)
        if any(ci < e and s < co for s, e in occupied.get(room.id, [])):
            continue
        occupied.setdefault(room.id, []).append((ci, co))
        user = RNG.choice(guests)
        if co <= today:
            status = RNG.choices(["completed", "cancelled"], weights=[85, 15])[0]
        elif ci <= today:
            status = "checked_in"
        else:
            status = RNG.choices(["confirmed", "pending", "cancelled"], weights=[70, 20, 10])[0]
        base = Decimal(room.price_per_night) * nights
        pct = 5 if nights >= 7 else 0
        disc = (base * pct / 100).quantize(Decimal("0.01"))
        hotel = next(h for h in hotels if h.id == room.hotel_id)
        booking = Booking(
            reference=f"QH-D{bookings + 1:05d}",
            user_id=user.id,
            room_id=room.id,
            hotel_id=room.hotel_id,
            check_in=ci,
            check_out=co,
            guests=min(room.capacity, RNG.randint(1, 3)),
            nights=nights,
            base_amount=base,
            discount_percent=pct,
            discount_amount=disc,
            total_amount=base - disc,
            status=status,
        )
        db.add(booking)
        db.flush()
        if status in ("confirmed", "checked_in", "completed"):
            db.add(
                Payment(
                    booking_id=booking.id,
                    amount=booking.total_amount,
                    method="test_mode",
                    status="succeeded",
                    transaction_ref=f"TEST-SEED-{booking.id:06d}",
                )
            )
        if status == "completed" and user.id not in reviewers.setdefault(hotel.id, set()) and RNG.random() < 0.7:
            reviewers[hotel.id].add(user.id)
            db.add(
                Review(
                    hotel_id=hotel.id,
                    user_id=user.id,
                    rating=RNG.choice([6, 7, 8, 8, 9, 9, 9, 10]),
                    comment=RNG.choice(REVIEW_TEXTS),
                )
            )
        bookings += 1
    db.flush()

    for hotel in hotels:
        ratings = [r.rating for r in db.query(Review).filter(Review.hotel_id == hotel.id)]
        if not ratings:  # every hotel gets at least one demo review
            user = RNG.choice(guests)
            db.add(Review(hotel_id=hotel.id, user_id=user.id, rating=8, comment=RNG.choice(REVIEW_TEXTS)))
            ratings = [8]
        hotel.rating = (Decimal(sum(ratings)) / len(ratings)).quantize(Decimal("0.1"))
        hotel.reviews_count = len(ratings)
    db.add(AuditLog(user_id=admin.id, action="system.seed", entity="database", details={"bookings": bookings}))
    db.commit()
    return {"cities": len(CITIES), "hotels": len(hotels), "rooms": len(all_rooms), "bookings": bookings}


def main() -> None:
    with SessionLocal() as db:
        already = db.execute(text("SELECT count(*) FROM hotels")).scalar_one()
        if already and "--reset" not in sys.argv:
            print(f"Database already seeded ({already} hotels). Use --reset to re-seed.")
            return
        reset(db)
        print("Seeded:", seed(db))


if __name__ == "__main__":
    main()
