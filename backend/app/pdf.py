"""Electronic booking confirmation in PDF (fpdf2 + DejaVu font for Kazakh/Cyrillic)."""

from __future__ import annotations

from pathlib import Path

from fpdf import FPDF

from app.models import Booking

FONT_DIR = Path(__file__).parent / "assets" / "fonts"


def booking_confirmation_pdf(booking: Booking) -> bytes:
    pdf = FPDF(format="A4")
    pdf.add_page()
    pdf.add_font("DejaVu", "", str(FONT_DIR / "DejaVuSans.ttf"))
    pdf.add_font("DejaVu", "B", str(FONT_DIR / "DejaVuSans-Bold.ttf"))
    pdf.set_fill_color(14, 42, 71)
    pdf.rect(0, 0, 210, 32, style="F")
    pdf.set_text_color(255, 255, 255)
    pdf.set_font("DejaVu", "B", 20)
    pdf.set_xy(15, 9)
    pdf.cell(0, 10, "QonaqHub")
    pdf.set_font("DejaVu", "", 10)
    pdf.set_xy(15, 19)
    pdf.cell(0, 6, "Брондауды растау · Booking confirmation · Подтверждение бронирования")
    pdf.set_text_color(20, 20, 20)
    pdf.set_xy(15, 42)
    pdf.set_font("DejaVu", "B", 14)
    pdf.cell(0, 8, f"Reference: {booking.reference}", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(2)
    rows = [
        ("Қонақ / Guest", booking.user.full_name),
        ("Email", booking.user.email),
        ("Қонақүй / Hotel", booking.hotel.name),
        ("Мекенжай / Address", f"{booking.hotel.address}, {booking.hotel.city.name_kk}"),
        ("Нөмір / Room", f"{booking.room.number} ({booking.room.room_type.name_en})"),
        ("Кіру / Check-in", f"{booking.check_in:%d.%m.%Y} {booking.hotel.check_in_time}"),
        ("Шығу / Check-out", f"{booking.check_out:%d.%m.%Y} {booking.hotel.check_out_time}"),
        ("Түн / Nights", str(booking.nights)),
        ("Қонақтар / Guests", str(booking.guests)),
        ("Негізгі баға / Base", f"{booking.base_amount:,.2f} KZT"),
        ("Жеңілдік / Discount", f"{booking.discount_percent}% (−{booking.discount_amount:,.2f} KZT)"),
        ("Барлығы / Total", f"{booking.total_amount:,.2f} KZT"),
        ("Мәртебе / Status", booking.status.upper()),
    ]
    pdf.set_font("DejaVu", "", 11)
    for label, value in rows:
        pdf.set_x(15)
        pdf.set_font("DejaVu", "B", 11)
        pdf.cell(60, 8, label, border="B")
        pdf.set_font("DejaVu", "", 11)
        pdf.cell(120, 8, value, border="B", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(6)
    pdf.set_font("DejaVu", "", 9)
    pdf.set_text_color(90, 90, 90)
    pdf.multi_cell(
        180,
        5,
        "Демонстрациялық жүйе: төлем тест режимінде имитацияланды, нақты ақша аударылмады. "
        "Demo system: payment simulated in test mode, no real money was charged.",
    )
    return bytes(pdf.output())
