#!/usr/bin/env python3
"""Practice 1, 5 — Test_Cases.xlsx, RTM, risk matrix, bug report (Kazakh), plus JSON copies for QA Center.

Status / Actual Result of every automated test case are taken from real JUnit XML files
(pytest, Playwright, Newman). A case whose test was not executed is marked "Not Run".
"""

from __future__ import annotations

import json
import re
import xml.etree.ElementTree as ET
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

ROOT = Path(__file__).resolve().parents[1]
REPORTS = ROOT / "reports"
OUT = ROOT / "documentation" / "Test_Cases.xlsx"

# ------------------------------------------------------------------ requirements -----
REQS = [
    ("FR-01", "Тіркелу: email, күшті құпиясөз, email растау", "Functional suitability", "High"),
    ("FR-02", "Кіру/шығу, JWT, сессияны кері қайтару", "Security", "High"),
    ("FR-03", "Рөлдер: Guest / User / Admin (RBAC)", "Security", "High"),
    ("FR-04", "Қала мен күндер бойынша іздеу", "Functional suitability", "High"),
    (
        "FR-05",
        "Сүзгілер: баға, жұлдыз, рейтинг, нөмір түрі, таңғы ас, Wi-Fi, тұрақ, бассейн, қолжетімділік",
        "Functional suitability",
        "Medium",
    ),
    ("FR-06", "Сұрыптау: баға, рейтинг, танымалдық; бет бойынша бөлу", "Functional suitability", "Medium"),
    ("FR-07", "Брондау ұзақтығы 1–30 түн, өткен күн мен 365 күннен әрі тыйым", "Functional suitability", "High"),
    (
        "FR-08",
        "Бағаны автоматты есептеу, ұзақ тұру және промокод жеңілдіктері (≤30 %)",
        "Functional suitability",
        "High",
    ),
    ("FR-09", "Қос брондаудан қорғау (бір мезгілдегі сұраулар да)", "Reliability", "Critical"),
    ("FR-10", "Брондау күйлері Pending→Confirmed→Checked-in→Completed / Cancelled", "Functional suitability", "High"),
    ("FR-11", "Брондауды өзгерту және бас тарту, қайтарым", "Functional suitability", "High"),
    ("FR-12", "Төлем имитациясы (тест режимі, нақты карта жоқ)", "Security", "High"),
    ("FR-13", "Жеке кабинет: белсенді/тарих, таңдаулылар, пікірлер, PDF растау", "Functional suitability", "Medium"),
    ("FR-14", "Пікір қалдыру тек тұрған қонақтарға, рейтингті қайта есептеу", "Functional suitability", "Medium"),
    ("FR-15", "Әкімші: қонақүйлер, нөмірлер, пайдаланушылар, брондаулар CRUD", "Functional suitability", "High"),
    ("FR-16", "Әкімші статистикасы, табыс және толымдылық графиктері", "Functional suitability", "Medium"),
    ("FR-17", "Әрекеттер журналы (audit log)", "Security", "Medium"),
    ("FR-18", "Үш тіл: қазақ, орыс, ағылшын", "Usability", "Medium"),
    ("FR-19", "REST API келісімшарты (OpenAPI), дұрыс статус кодтар", "Compatibility", "High"),
    ("FR-20", "Басты бет: іздеу, бағыттар, ұсынылатын қонақүйлер, арнайы ұсыныстар", "Usability", "Low"),
    ("NFR-01", "Өнімділік: 50 VU кезінде p95 < 800 мс, қате < 1 %", "Performance efficiency", "High"),
    ("NFR-02", "Шамадан тыс жүктемеде сервис ілініп қалмауы (503, қалпына келу)", "Reliability", "High"),
    ("NFR-03", "Құпиясөздер PBKDF2-SHA256 + тұз; құпиялар кодта жоқ", "Security", "Critical"),
    ("NFR-04", "OWASP Top 10: инъекция, XSS, IDOR, JWT шабуылдары", "Security", "Critical"),
    ("NFR-05", "Қауіпсіздік тақырыптары, CORS тек белгілі origin", "Security", "High"),
    ("NFR-06", "Бейімделгіш интерфейс (мобильді/планшет), пернетақта", "Usability", "Medium"),
    ("NFR-07", "Кросс-браузерлік: Chromium, Firefox, WebKit", "Compatibility", "Medium"),
    ("NFR-08", "Код сапасы: Ruff, mypy strict, Pylint ≥ 9, Bandit", "Maintainability", "Medium"),
    ("NFR-09", "Coverage ≥ 80 % (CI Quality Gate)", "Maintainability", "High"),
    ("NFR-10", "Docker арқылы тасымалдау, CI/CD pipeline", "Portability", "Medium"),
]

# ---------------------------------------------------------------- test cases -----
# (id, req, module, scenario, preconditions, data, steps, expected, priority, severity, technique, automation ref)
P = "Pytest"
TC = [
    (
        "TC-001",
        "FR-01",
        "Auth",
        "Жаңа пайдаланушыны тіркеу",
        "Email бос",
        "user@test.kz / Qonaq2026Test",
        "1. POST /api/auth/register\n2. Жауапты тексеру",
        "201, пайдаланушы құрылды, құпиясөз хэшпен сақталады",
        "High",
        "Critical",
        "Positive",
        "tests/integration/test_auth_integration.py::test_register_persists_hashed_password",
    ),
    (
        "TC-002",
        "FR-01",
        "Auth",
        "Қайталанған email",
        "Email бұрын тіркелген",
        "сол email",
        "1. Екі рет тіркелу",
        "409 Conflict",
        "High",
        "Major",
        "Negative",
        "tests/integration/test_auth_integration.py::test_duplicate_email_conflict",
    ),
    (
        "TC-003",
        "FR-01",
        "Auth",
        "Әлсіз құпиясөз ережелері",
        "—",
        "qwerty, 1234567, abcdefgh",
        "1. password_problems() шақыру",
        "TOO_SHORT / NO_UPPERCASE / NO_DIGIT кодтары",
        "High",
        "Major",
        "Negative",
        "tests/unit/test_validation.py::test_password_rules",
    ),
    (
        "TC-004",
        "FR-01",
        "Auth",
        "Email форматын тексеру (EP)",
        "—",
        "a@b.kz, a@, @b.kz, a b@c.kz",
        "1. is_valid_email()",
        "Жарамды/жарамсыз кластар дұрыс",
        "Medium",
        "Minor",
        "EP",
        "tests/unit/test_validation.py::test_invalid_emails",
    ),
    (
        "TC-005",
        "FR-01",
        "Auth",
        "Атқа HTML енгізу",
        "—",
        "<script>",
        "1. Тіркелу",
        "422, XSS қабылданбайды",
        "High",
        "Major",
        "Negative",
        "tests/unit/test_validation.py::test_register_schema_rejects_html_in_name",
    ),
    (
        "TC-006",
        "FR-01",
        "Auth",
        "Расталмаған email-мен брондау",
        "Email расталмаған",
        "—",
        "1. Кіру\n2. POST /api/bookings",
        "403 Forbidden",
        "High",
        "Major",
        "Negative",
        "tests/integration/test_auth_integration.py::test_unverified_user_cannot_book",
    ),
    (
        "TC-007",
        "FR-02",
        "Auth",
        "Кіру және /me",
        "Расталған пайдаланушы",
        "дұрыс деректер",
        "1. POST /login\n2. GET /me",
        "200, JWT, профиль",
        "High",
        "Critical",
        "Positive",
        "tests/integration/test_auth_integration.py::test_login_and_me",
    ),
    (
        "TC-008",
        "FR-02",
        "Auth",
        "Қате құпиясөз",
        "—",
        "қате құпиясөз",
        "1. POST /login",
        "401, аудитке жазылады",
        "High",
        "Major",
        "Negative",
        "tests/integration/test_auth_integration.py::test_wrong_password_is_logged_in_audit",
    ),
    (
        "TC-009",
        "FR-02",
        "Auth",
        "Шығудан кейін токен жарамсыз",
        "Кірген",
        "JWT",
        "1. POST /logout\n2. GET /me",
        "401",
        "High",
        "Major",
        "Negative",
        "tests/integration/test_auth_integration.py::test_logout_revokes_token",
    ),
    (
        "TC-010",
        "FR-02",
        "Auth",
        "5 сәтсіз кіруден кейін блок",
        "—",
        "6 қате әрекет",
        "1. 6 рет қате кіру",
        "429 Too Many Requests",
        "High",
        "Critical",
        "Boundary",
        "tests/security/test_security.py::test_a07_bruteforce_lockout",
    ),
    (
        "TC-011",
        "FR-03",
        "Security",
        "Пайдаланушы әкімші API-іне кіре алмайды",
        "User рөлі",
        "—",
        "1. GET /api/admin/stats",
        "403",
        "High",
        "Critical",
        "Negative",
        "tests/security/test_security.py::test_a01_user_cannot_access_admin",
    ),
    (
        "TC-012",
        "FR-03",
        "Security",
        "Анонимді сұрау",
        "Токенсіз",
        "—",
        "1. GET /api/bookings",
        "401",
        "High",
        "Critical",
        "Negative",
        "tests/security/test_security.py::test_a01_anonymous_gets_401",
    ),
    (
        "TC-013",
        "FR-03",
        "Security",
        "Басқаның брондауы (IDOR)",
        "Екі пайдаланушы",
        "бөтен booking id",
        "1. GET /api/bookings/{id}",
        "404 (бар екені ашылмайды)",
        "High",
        "Critical",
        "Negative",
        "tests/security/test_security.py::test_a01_idor_foreign_booking",
    ),
    (
        "TC-014",
        "FR-03",
        "Security",
        "Mass assignment: role=admin",
        "—",
        "{role: admin}",
        "1. PATCH /api/users/me",
        "Рөл өзгермейді",
        "High",
        "Critical",
        "Negative",
        "tests/security/test_security.py::test_a01_mass_assignment_role_ignored",
    ),
    (
        "TC-015",
        "FR-04",
        "Search",
        "Қала бойынша сүзу (8 қала)",
        "Демо деректер",
        "astana…burabay",
        "1. GET /api/hotels?city=",
        "Тек сол қаланың қонақүйлері",
        "High",
        "Major",
        "Positive",
        "tests/api/test_rest_api.py::test_api06_filter_by_city",
    ),
    (
        "TC-016",
        "FR-04",
        "Search",
        "Қонақ аккаунтсыз іздейді",
        "Токенсіз",
        "—",
        "1. GET /api/hotels",
        "200",
        "High",
        "Major",
        "Positive",
        "tests/acceptance/test_acceptance.py::test_ac02_guest_can_search_without_account",
    ),
    (
        "TC-017",
        "FR-05",
        "Search",
        "Баға диапазоны",
        "—",
        "min=20000 max=40000",
        "1. GET /api/hotels",
        "Барлық min_price диапазонда",
        "Medium",
        "Major",
        "Positive",
        "tests/api/test_rest_api.py::test_api07_filter_price_range",
    ),
    (
        "TC-018",
        "FR-05",
        "Search",
        "Жұлдыз бойынша көп таңдау",
        "—",
        "stars=4,5",
        "1. GET /api/hotels",
        "Тек 4 және 5",
        "Medium",
        "Minor",
        "Positive",
        "tests/api/test_rest_api.py::test_api08_filter_stars_multi",
    ),
    (
        "TC-019",
        "FR-05",
        "Search",
        "Минималды рейтинг",
        "—",
        "min_rating=8.5",
        "1. GET",
        "Рейтинг ≥ 8.5",
        "Medium",
        "Minor",
        "Boundary",
        "tests/api/test_rest_api.py::test_api09_filter_min_rating",
    ),
    (
        "TC-020",
        "FR-05",
        "Search",
        "Удобства: бассейн + тұрақ",
        "—",
        "amenities=pool,parking",
        "1. GET",
        "Екеуі де бар",
        "Medium",
        "Minor",
        "Positive",
        "tests/api/test_rest_api.py::test_api10_filter_amenities",
    ),
    (
        "TC-021",
        "FR-05",
        "Search",
        "Таңғы ас кіреді",
        "—",
        "breakfast=true",
        "1. GET",
        "breakfast_included = true",
        "Low",
        "Minor",
        "Positive",
        "tests/api/test_rest_api.py::test_api11_filter_breakfast",
    ),
    (
        "TC-022",
        "FR-05",
        "Search",
        "Нөмір түрі Suite",
        "—",
        "room_type=suite",
        "1. GET",
        "Suite бар қонақүйлер",
        "Low",
        "Minor",
        "Positive",
        "tests/api/test_rest_api.py::test_api12_filter_room_type_suite",
    ),
    (
        "TC-023",
        "FR-06",
        "Search",
        "Сұрыптау: баға/рейтинг",
        "—",
        "sort=price_asc|rating",
        "1. GET",
        "Дұрыс рет",
        "Medium",
        "Minor",
        "Positive",
        "tests/api/test_rest_api.py::test_api13_sorting",
    ),
    (
        "TC-024",
        "FR-06",
        "Search",
        "Беттерге бөлу",
        "—",
        "page=2 page_size=5",
        "1. GET",
        "5 элемент, total дұрыс",
        "Medium",
        "Minor",
        "Positive",
        "tests/api/test_rest_api.py::test_api14_pagination",
    ),
    (
        "TC-025",
        "FR-06",
        "Search",
        "Жарамсыз sort",
        "—",
        "sort=drop",
        "1. GET",
        "422",
        "Medium",
        "Minor",
        "Negative",
        "tests/api/test_rest_api.py::test_api15_invalid_sort_422",
    ),
    (
        "TC-026",
        "FR-06",
        "Search",
        "page_size > 50 (BVA)",
        "—",
        "page_size=51",
        "1. GET",
        "422",
        "Low",
        "Minor",
        "Boundary",
        "tests/api/test_rest_api.py::test_api16_page_size_too_big_422",
    ),
    (
        "TC-027",
        "FR-07",
        "Booking",
        "BVA: 1, 2, 29, 30 түн қабылданады",
        "—",
        "1, 2, 29, 30",
        "1. validate_stay()",
        "Қате жоқ",
        "High",
        "Critical",
        "Boundary",
        "tests/unit/test_blackbox.py::test_bva_valid_durations",
    ),
    (
        "TC-028",
        "FR-07",
        "Booking",
        "BVA: 0 және 31 түн қабылданбайды",
        "—",
        "0, 31",
        "1. validate_stay()",
        "INVALID_DATES / STAY_TOO_LONG",
        "High",
        "Critical",
        "Boundary",
        "tests/unit/test_blackbox.py::test_bva_invalid_durations",
    ),
    (
        "TC-029",
        "FR-07",
        "Booking",
        "30 түн API арқылы",
        "—",
        "30 түн",
        "1. POST /api/bookings/quote",
        "200, nights=30",
        "High",
        "Critical",
        "Boundary",
        "tests/api/test_lecture9_tasks.py::test_tc_l9_05_boundary_30_nights_accepted",
    ),
    (
        "TC-030",
        "FR-07",
        "Booking",
        "31 түн API арқылы",
        "—",
        "31 түн",
        "1. POST /quote",
        "422 STAY_TOO_LONG",
        "High",
        "Critical",
        "Boundary",
        "tests/api/test_lecture9_tasks.py::test_tc_l9_06_boundary_31_nights_rejected",
    ),
    (
        "TC-031",
        "FR-07",
        "Booking",
        "Өткен күнге брондау",
        "—",
        "кеше",
        "1. POST /quote",
        "422 CHECK_IN_IN_PAST",
        "High",
        "Major",
        "Negative",
        "tests/acceptance/test_acceptance.py::test_ac09_past_dates_rejected",
    ),
    (
        "TC-032",
        "FR-07",
        "Booking",
        "Бүгінгі күнмен кіру рұқсат",
        "—",
        "бүгін",
        "1. validate_stay()",
        "Қате жоқ",
        "Medium",
        "Major",
        "Boundary",
        "tests/unit/test_pricing.py::test_check_in_today_is_allowed",
    ),
    (
        "TC-033",
        "FR-07",
        "Booking",
        "Шығу кіруден бұрын",
        "—",
        "check_out < check_in",
        "1. POST /api/bookings",
        "422",
        "High",
        "Major",
        "Negative",
        "tests/api/test_lecture9_tasks.py::test_tc_l9_03_negative_check_out_before_check_in",
    ),
    (
        "TC-034",
        "FR-07",
        "Booking",
        "Сыйымдылықтан көп қонақ",
        "Нөмір сыйымдылығы 2",
        "guests=8",
        "1. POST /api/bookings",
        "422 CAPACITY_EXCEEDED",
        "Medium",
        "Major",
        "Negative",
        "tests/api/test_rest_api.py::test_api33_booking_capacity_exceeded",
    ),
    (
        "TC-035",
        "FR-08",
        "Pricing",
        "Жеңілдіксіз баға",
        "—",
        "25000 × 2",
        "1. calculate_price()",
        "50 000 ₸",
        "High",
        "Critical",
        "Positive",
        "tests/unit/test_pricing.py::test_price_without_discount_positive",
    ),
    (
        "TC-036",
        "FR-08",
        "Pricing",
        "Промокодпен баға",
        "QONAQ10",
        "10 %",
        "1. calculate_price()",
        "10 % жеңілдік",
        "High",
        "Major",
        "Positive",
        "tests/unit/test_pricing.py::test_price_with_promo",
    ),
    (
        "TC-037",
        "FR-08",
        "Pricing",
        "Ұзақ тұру шекаралары 6/7/13/14",
        "—",
        "6, 7, 13, 14 түн",
        "1. long_stay_discount()",
        "0/5/5/10 %",
        "High",
        "Major",
        "Boundary",
        "tests/unit/test_pricing.py::test_long_stay_discount_boundaries",
    ),
    (
        "TC-038",
        "FR-08",
        "Pricing",
        "Жалпы жеңілдік 30 %-дан аспайды",
        "BURABAY20 + 14 түн",
        "20 % + 10 %",
        "1. calculate_price()",
        "≤ 30 %",
        "High",
        "Major",
        "Boundary",
        "tests/unit/test_pricing.py::test_total_discount_is_capped_at_30_percent",
    ),
    (
        "TC-039",
        "FR-08",
        "Pricing",
        "Шешімдер кестесі R1–R8",
        "—",
        "8 комбинация",
        "1. quote()",
        "Кестеге сай нәтиже",
        "High",
        "Major",
        "Decision table",
        "tests/unit/test_blackbox.py::test_decision_table",
    ),
    (
        "TC-040",
        "FR-08",
        "Pricing",
        "Мерзімі өткен промокод",
        "EXPIRED5",
        "—",
        "1. POST /quote",
        "422 PROMO_EXPIRED",
        "Medium",
        "Minor",
        "Negative",
        "tests/api/test_rest_api.py::test_api30_quote_expired_promo",
    ),
    (
        "TC-041",
        "FR-08",
        "Pricing",
        "Белгісіз промокод",
        "—",
        "NOPE",
        "1. POST /quote",
        "404/422 PROMO_NOT_FOUND",
        "Medium",
        "Minor",
        "Negative",
        "tests/api/test_rest_api.py::test_api29_quote_unknown_promo",
    ),
    (
        "TC-042",
        "FR-09",
        "Booking",
        "Қайталанған брондау API арқылы",
        "Нөмір брондалған",
        "сол күндер",
        "1. Екі рет POST",
        "Екіншісі 409",
        "Critical",
        "Critical",
        "Negative",
        "tests/integration/test_booking_integration.py::test_double_booking_rejected_by_api",
    ),
    (
        "TC-043",
        "FR-09",
        "Booking",
        "10 параллель сұрау",
        "—",
        "10 ағын",
        "1. Бір сәтте 10 POST",
        "1 × 201, 9 × 409",
        "Critical",
        "Critical",
        "Concurrency",
        "tests/integration/test_booking_integration.py::test_concurrent_requests_only_one_wins",
    ),
    (
        "TC-044",
        "FR-09",
        "Database",
        "EXCLUDE шектеуі SQL деңгейінде",
        "—",
        "қиылысатын INSERT",
        "1. Тікелей SQL INSERT",
        "IntegrityError",
        "Critical",
        "Critical",
        "Negative",
        "tests/integration/test_booking_integration.py::test_database_exclusion_constraint_blocks_overlap",
    ),
    (
        "TC-045",
        "FR-09",
        "Booking",
        "Іргелес күндер рұқсат (check_out = келесі check_in)",
        "—",
        "[1;3) және [3;5)",
        "1. Екі брондау",
        "Екеуі де 201",
        "High",
        "Major",
        "Boundary",
        "tests/integration/test_booking_integration.py::test_back_to_back_booking_allowed",
    ),
    (
        "TC-046",
        "FR-10",
        "Booking",
        "Күйлер матрицасы 5×5",
        "—",
        "25 ауысу",
        "1. can_transition()",
        "5 рұқсат, 20 тыйым",
        "High",
        "Major",
        "State transition",
        "tests/unit/test_blackbox.py::test_state_transition_matrix",
    ),
    (
        "TC-047",
        "FR-10",
        "Booking",
        "Тыйым салынған ауысу",
        "completed",
        "→ pending",
        "1. transition()",
        "InvalidTransitionError",
        "High",
        "Major",
        "Negative",
        "tests/unit/test_booking_state.py::test_invalid_transition_raises_exception",
    ),
    (
        "TC-048",
        "FR-11",
        "Booking",
        "Брондауды өзгерту бағаны қайта есептейді",
        "Pending брондау",
        "+2 түн",
        "1. PUT /api/bookings/{id}",
        "nights және сома жаңарады",
        "High",
        "Major",
        "Positive",
        "tests/integration/test_booking_integration.py::test_modify_booking_recalculates_price",
    ),
    (
        "TC-049",
        "FR-11",
        "Booking",
        "Бас тартудан кейін нөмір бос",
        "Брондау бар",
        "—",
        "1. cancel\n2. қайта брондау",
        "201",
        "High",
        "Major",
        "Positive",
        "tests/integration/test_booking_integration.py::test_cancelled_room_becomes_available_again",
    ),
    (
        "TC-050",
        "FR-11",
        "Payment",
        "Расталған брондаудан бас тарту → қайтарым",
        "Төленген",
        "—",
        "1. POST /cancel",
        "payment refunded",
        "High",
        "Major",
        "Positive",
        "tests/integration/test_booking_integration.py::test_cancel_confirmed_booking_creates_refund",
    ),
    (
        "TC-051",
        "FR-12",
        "Payment",
        "Сәтсіз төлем pending қалдырады",
        "Pending",
        "scenario=declined",
        "1. POST /pay",
        "402, күй pending",
        "High",
        "Major",
        "Negative",
        "tests/integration/test_booking_integration.py::test_declined_payment_keeps_pending",
    ),
    (
        "TC-052",
        "FR-12",
        "Payment",
        "Екі рет төлеу мүмкін емес",
        "Confirmed",
        "—",
        "1. POST /pay екі рет",
        "409 NOT_PAYABLE",
        "High",
        "Critical",
        "Negative",
        "tests/security/test_security.py::test_a04_cannot_pay_twice",
    ),
    (
        "TC-053",
        "FR-12",
        "Payment",
        "Төлем (Mock сессия)",
        "—",
        "MagicMock",
        "1. pay_booking()",
        "db.add 1 рет, succeeded",
        "Medium",
        "Major",
        "Mock",
        "tests/unit/test_mock_stub.py::test_pay_booking_success_with_mock_session",
    ),
    (
        "TC-054",
        "FR-13",
        "Account",
        "PDF растау",
        "Брондау бар",
        "—",
        "1. GET confirmation.pdf",
        "application/pdf",
        "Medium",
        "Minor",
        "Positive",
        "tests/regression/test_regression_suite.py::test_reg012_pdf_confirmation",
    ),
    (
        "TC-055",
        "FR-13",
        "Account",
        "Таңдаулылар CRUD",
        "Кірген",
        "hotel 1",
        "1. POST\n2. GET\n3. DELETE",
        "201/200/204",
        "Low",
        "Minor",
        "Positive",
        "tests/api/test_rest_api.py::test_api38_favorites_crud",
    ),
    (
        "TC-056",
        "FR-13",
        "Account",
        "Пайдаланушы тек өз брондауларын көреді",
        "Екі пайдаланушы",
        "—",
        "1. GET /api/bookings",
        "Бөтен жазба жоқ",
        "High",
        "Critical",
        "Negative",
        "tests/acceptance/test_acceptance.py::test_ac07_user_sees_only_own_bookings",
    ),
    (
        "TC-057",
        "FR-14",
        "Reviews",
        "XSS пікірде мәтін ретінде сақталады",
        "Completed брондау",
        "<img onerror>",
        "1. POST review\n2. GET",
        "JSON-да escape, орындалмайды",
        "High",
        "Major",
        "Negative",
        "tests/security/test_security.py::test_a03_xss_review_stored_as_text_and_json_escaped",
    ),
    (
        "TC-058",
        "FR-15",
        "Admin",
        "Әкімші қонақүй CRUD",
        "Admin",
        "жаңа қонақүй",
        "1. POST\n2. PATCH\n3. DELETE",
        "201/200/204",
        "High",
        "Major",
        "Positive",
        "tests/api/test_rest_api.py::test_api40_admin_hotel_crud",
    ),
    (
        "TC-059",
        "FR-15",
        "Admin",
        "Әкімші брондау күйін өзгертеді",
        "Admin",
        "confirmed→checked_in",
        "1. PATCH status",
        "200; тыйым ауысу 409",
        "High",
        "Major",
        "Positive",
        "tests/api/test_rest_api.py::test_api39_admin_patch_booking_status",
    ),
    (
        "TC-060",
        "FR-16",
        "Admin",
        "Статистика мен есептер",
        "Admin",
        "—",
        "1. GET /stats, /revenue, /occupancy",
        "200, нақты деректер",
        "Medium",
        "Minor",
        "Positive",
        "tests/api/test_rest_api.py::test_api41_admin_reports",
    ),
    (
        "TC-061",
        "FR-17",
        "Admin",
        "Сәтсіз кірулер әкімшіге көрінеді",
        "Admin",
        "—",
        "1. GET /api/admin/audit-logs",
        "auth.login_failed жазбасы",
        "Medium",
        "Major",
        "Positive",
        "tests/security/test_security.py::test_a09_failed_logins_visible_to_admin",
    ),
    (
        "TC-062",
        "FR-18",
        "UI",
        "Тілді ауыстыру kk → ru → en",
        "Басты бет",
        "—",
        "1. Тіл батырмасы",
        "Интерфейс мәтіні ауысады",
        "Medium",
        "Minor",
        "Positive",
        "WEB-16",
    ),
    (
        "TC-063",
        "FR-19",
        "API",
        "OpenAPI келісімшарты",
        "—",
        "—",
        "1. GET /openapi.json",
        "Барлық негізгі жолдар бар",
        "High",
        "Major",
        "Contract",
        "tests/api/test_rest_api.py::test_api42_openapi_contract",
    ),
    (
        "TC-064",
        "FR-19",
        "API",
        "Рұқсат етілмеген әдіс",
        "—",
        "DELETE /api/cities",
        "1. DELETE",
        "405",
        "Low",
        "Minor",
        "Negative",
        "tests/api/test_rest_api.py::test_api43_method_not_allowed",
    ),
    (
        "TC-065",
        "FR-20",
        "UI",
        "Басты бет жүктеледі",
        "Сайт іске қосылған",
        "—",
        "1. / ашу",
        "Іздеу, бағыттар, ұсыныстар көрінеді",
        "Medium",
        "Minor",
        "Positive",
        "WEB-01",
    ),
    (
        "TC-066",
        "FR-04",
        "UI",
        "UI арқылы қала мен күн бойынша іздеу",
        "—",
        "Алматы, +30 күн",
        "1. Қала таңдау\n2. Іздеу",
        "Нәтиже беті, карточкалар",
        "High",
        "Major",
        "Positive",
        "WEB-05",
    ),
    (
        "TC-067",
        "FR-07",
        "UI",
        "UI: 31 түн іздеу формасында қабылданбайды",
        "—",
        "31 түн",
        "1. Күндерді енгізу\n2. Іздеу",
        "Қате хабарламасы",
        "High",
        "Major",
        "Boundary",
        "WEB-12",
    ),
    (
        "TC-068",
        "FR-11",
        "UI",
        "Толық брондау UI арқылы",
        "Жаңа пайдаланушы",
        "—",
        "1. Тіркелу→растау→брондау→төлем→бас тарту",
        "Әр қадам сәтті",
        "Critical",
        "Critical",
        "E2E",
        "WEB-19",
    ),
    (
        "TC-069",
        "FR-03",
        "UI",
        "Пайдаланушы әкімші бетін аша алмайды",
        "User",
        "/admin",
        "1. URL ашу",
        "Кіру/рұқсат жоқ беті",
        "High",
        "Critical",
        "Negative",
        "WEB-20",
    ),
    (
        "TC-070",
        "NFR-06",
        "UI",
        "Мобильді және планшет көрінісі",
        "Pixel 7, iPad",
        "—",
        "1. Каталог ашу",
        "Көлденең айналдыру жоқ",
        "Medium",
        "Minor",
        "Responsive",
        "WEB-07",
    ),
    (
        "TC-071",
        "NFR-01",
        "Performance",
        "50 VU × 2 мин (Load A)",
        "Backend :8000",
        "k6",
        "1. k6 run",
        "p95 < 800 мс, қате < 1 %",
        "High",
        "Major",
        "Load",
        "perf:k6_load2min_50",
    ),
    (
        "TC-072",
        "NFR-02",
        "Performance",
        "Stress 50→400: сервис ілініп қалмайды",
        "Backend :8000",
        "k6 stress",
        "1. k6 stress\n2. /api/health",
        "Health 200, ілінген транзакция жоқ",
        "High",
        "Critical",
        "Stress",
        "perf:k6_stress",
    ),
    (
        "TC-073",
        "NFR-02",
        "Reliability",
        "Пул сарқылғанда 503 (BUG-003 регрессиясы)",
        "—",
        "—",
        "1. get_db TimeoutError",
        "503 + Retry-After",
        "High",
        "Critical",
        "Negative",
        "tests/integration/test_resilience.py::test_pool_exhaustion_is_reported_as_503",
    ),
    (
        "TC-074",
        "NFR-03",
        "Security",
        "Құпиясөз ешқашан қайтарылмайды",
        "—",
        "—",
        "1. /me, /register жауаптары",
        "password/hash өрісі жоқ",
        "High",
        "Critical",
        "Negative",
        "tests/security/test_security.py::test_a02_password_never_returned",
    ),
    (
        "TC-075",
        "NFR-04",
        "Security",
        "SQL инъекция іздеуде",
        "—",
        "' OR 1=1 --",
        "1. GET /api/hotels?q=",
        "200, қате/ағу жоқ",
        "High",
        "Critical",
        "Negative",
        "tests/security/test_security.py::test_a03_sql_injection_in_search",
    ),
    (
        "TC-076",
        "NFR-04",
        "Security",
        "JWT alg=none",
        "—",
        "қолтаңбасыз токен",
        "1. GET /me",
        "401",
        "High",
        "Critical",
        "Negative",
        "tests/security/test_security.py::test_a07_jwt_alg_none_rejected",
    ),
    (
        "TC-077",
        "NFR-05",
        "Security",
        "Қауіпсіздік тақырыптары",
        "—",
        "—",
        "1. Кез келген жауап",
        "nosniff, DENY, CSP",
        "Medium",
        "Major",
        "Positive",
        "tests/security/test_security.py::test_a05_security_headers",
    ),
    (
        "TC-078",
        "NFR-05",
        "Security",
        "Бөтен origin CORS",
        "—",
        "Origin: evil.example",
        "1. OPTIONS",
        "ACAO жоқ",
        "Medium",
        "Major",
        "Negative",
        "tests/security/test_security.py::test_a05_cors_does_not_allow_foreign_origin",
    ),
]

SCENARIOS = [
    ("TS-01", "Тіркелу және email растау", "FR-01", "TC-001…TC-006"),
    ("TS-02", "Кіру, шығу, сессия қауіпсіздігі", "FR-02", "TC-007…TC-010"),
    ("TS-03", "Рөлдік қол жеткізу", "FR-03", "TC-011…TC-014, TC-069"),
    ("TS-04", "Қонақүйлерді іздеу, сүзу, сұрыптау", "FR-04…FR-06", "TC-015…TC-026, TC-066"),
    ("TS-05", "Брондау ережелері (1–30 түн, күндер, қонақтар)", "FR-07", "TC-027…TC-034, TC-067"),
    ("TS-06", "Баға және жеңілдіктер", "FR-08", "TC-035…TC-041"),
    ("TS-07", "Қос брондаудан қорғау", "FR-09", "TC-042…TC-045"),
    ("TS-08", "Брондаудың өмірлік циклі", "FR-10, FR-11", "TC-046…TC-050"),
    ("TS-09", "Төлем имитациясы", "FR-12", "TC-051…TC-053"),
    ("TS-10", "Жеке кабинет және пікірлер", "FR-13, FR-14", "TC-054…TC-057"),
    ("TS-11", "Әкімші панелі", "FR-15…FR-17", "TC-058…TC-061"),
    ("TS-12", "E2E: тіркелу → брондау → төлем → бас тарту (UI)", "FR-01…FR-12", "TC-068"),
    ("TS-13", "Өнімділік және тұрақтылық", "NFR-01, NFR-02", "TC-071…TC-073"),
    ("TS-14", "Қауіпсіздік (OWASP)", "NFR-03…NFR-05", "TC-074…TC-078"),
]

CHECKLIST = [
    ("Басты бет", "Іздеу формасы, бағыттар, ұсынылатын қонақүйлер, арнайы ұсыныстар көрінеді"),
    ("Басты бет", "Тіл ауыстырғыш kk / ru / en жұмыс істейді, таңдау сақталады"),
    ("Іздеу", "Кіру күні шығу күнінен кейін болса — қате хабарламасы"),
    ("Іздеу", "31 түн — қате хабарламасы; 30 түн — рұқсат"),
    ("Каталог", "Сүзгілер URL-да сақталады, бетті жаңартқанда жоғалмайды"),
    ("Каталог", "Нәтиже жоқ болса — түсінікті хабарлама"),
    ("Қонақүй беті", "Нөмірлер, ережелер, пікірлер, бос нөмірлер"),
    ("Брондау", "Түн саны мен сома автоматты есептеледі, промокод қолданылады"),
    ("Брондау", "Төлем тек тест режимі: нақты карта деректері сұралмайды"),
    ("Жеке кабинет", "Белсенді/тарих, бас тарту, PDF, пікір"),
    ("Әкімші", "KPI, графиктер, кестелер, журнал"),
    ("Қауіпсіздік", "Пайдаланушы /admin бетіне кіре алмайды"),
    ("Қолжетімділік", "Пернетақтамен навигация, фокус көрінеді, alt мәтіндер"),
    ("Бейімделгіштік", "375 px және 768 px ені — көлденең айналдыру жоқ"),
    ("DevTools Network", "API сұраулары 200/201, қате кезінде 4xx денесі түсінікті"),
    ("DevTools Console", "Қызыл қателер жоқ"),
]

EDU_DEFECTS = [
    (
        "EDU-01",
        "SyntaxError: жабылмаған жақша",
        "debugging/buggy/e1_syntax_error.py",
        "Low",
        "Fixed in debugging/fixed/",
    ),
    (
        "EDU-02",
        "Runtime error: ZeroDivisionError (пікір жоқ кезде орташа рейтинг)",
        "debugging/buggy/e2_runtime_error.py",
        "Major",
        "Fixed in debugging/fixed/",
    ),
    (
        "EDU-03",
        "Logical error: түн санына +1 (сома 75 000 орнына 50 000)",
        "debugging/buggy/e3_logical_error.py",
        "Critical",
        "Fixed in debugging/fixed/",
    ),
    ("EDU-04", "TypeError: str + int", "debugging/buggy/e4_type_error.py", "Major", "Fixed in debugging/fixed/"),
    (
        "EDU-05",
        "NameError: анықталмаған айнымалы",
        "debugging/buggy/e5_name_error.py",
        "Major",
        "Fixed in debugging/fixed/",
    ),
    (
        "EDU-06",
        "Бақыланатын регрессия: MAX_NIGHTS 30 → 20",
        "Git ветка regression/max-nights-20",
        "Critical",
        "Fixed (fix commit in the same branch)",
    ),
    (
        "EDU-07",
        "CI demo: 14+ түн жеңілдігі 10 % → 15 %",
        "Git ветка ci/failing-demo",
        "Major",
        "Fixed (second pipeline green)",
    ),
]


# ------------------------------------------------------------------- results -----
def collect_results() -> tuple[dict[str, list[dict]], dict[str, str]]:
    res: dict[str, list[dict]] = defaultdict(list)
    sources: dict[str, str] = {}
    # all.xml repeats the per-suite runs, so it is skipped to avoid counting a test twice
    files = sorted(f for f in (REPORTS / "pytest").glob("*.xml") if f.name != "all.xml") + [
        REPORTS / "playwright" / "junit.xml"
    ]
    for f in files:
        if not f.exists():
            continue
        stamp = datetime.fromtimestamp(f.stat().st_mtime).strftime("%Y-%m-%d %H:%M")
        for tc in ET.parse(f).getroot().iter("testcase"):
            name, cls = tc.get("name", ""), tc.get("classname", "")
            fail = tc.find("failure") if tc.find("failure") is not None else tc.find("error")
            outcome = "Failed" if fail is not None else ("Skipped" if tc.find("skipped") is not None else "Passed")
            item = {
                "outcome": outcome,
                "time": tc.get("time"),
                "stamp": stamp,
                "message": (fail.get("message") or "")[:200] if fail is not None else "",
            }
            m = re.match(r"(WEB-\d+)", name)
            if m:
                res[m.group(1)].append({**item, "project": cls})
            else:
                key = cls.replace(".", "/") + ".py::" + name.split("[")[0]
                res[key].append(item)
            sources[f.name] = stamp
    perf = REPORTS / "performance" / "summary.json"
    if perf.exists():
        for k, r in json.loads(perf.read_text())["runs"].items():
            ok = r.get("error_pct", 100) < 1 and r.get("p95_ms", 1e9) < 800
            rec = r.get("recovery", {})
            if k == "k6_stress":
                ok = rec.get("health_status") == 200 and rec.get("stuck_idle_in_transaction") == 0
            res[f"perf:{k}"].append(
                {
                    "outcome": "Passed" if ok else "Failed",
                    "stamp": r.get("started_at", ""),
                    "message": f"p95={r.get('p95_ms')} ms, errors={r.get('error_pct')} %, recovery={rec}",
                }
            )
    return res, sources


def status_of(ref: str, res: dict[str, list[dict]]) -> tuple[str, str]:
    runs = res.get(ref, [])
    runs = [r for r in runs if r["outcome"] != "Skipped"] or runs
    if not runs:
        return "Not Run", "Not Run — тест әлі орындалмаған"
    failed = [r for r in runs if r["outcome"] == "Failed"]
    if failed:
        return "Failed", f"Failed ({len(failed)}/{len(runs)}): {failed[0]['message']}"
    if all(r["outcome"] == "Skipped" for r in runs):
        return "Skipped", "Skipped"
    extra = ""
    if ref.startswith("perf:"):
        extra = " · " + runs[0]["message"]
    elif ref.startswith("WEB-"):
        extra = " · " + ", ".join(sorted({r.get("project", "") for r in runs}))
    return "Passed", f"Күтілгендей ({len(runs)} орындау, {runs[0]['stamp']}){extra}"


# ------------------------------------------------------------------- writing -----
HEAD = PatternFill("solid", fgColor="14213D")
FILLS = {
    "Passed": "D5F3EF",
    "Failed": "FADDE1",
    "Not Run": "EEEEEE",
    "Skipped": "FCEBD0",
    "Open": "FADDE1",
    "Fixed": "D5F3EF",
}
THIN = Side(style="thin", color="D9D2C3")


def sheet(
    wb: Workbook,
    title: str,
    cols: list[tuple[str, int]],
    rows: list[list],
    status_col: int | None = None,
    first: bool = False,
):
    ws = wb.active if first else wb.create_sheet()
    ws.title = title
    ws.append([c for c, _ in cols])
    for i, (_, w) in enumerate(cols, 1):
        ws.column_dimensions[get_column_letter(i)].width = w
        cell = ws.cell(1, i)
        cell.font = Font(bold=True, color="FFFFFF", name="Times New Roman")
        cell.fill = HEAD
        cell.alignment = Alignment(wrap_text=True, vertical="center")
    for r in rows:
        ws.append(r)
    for row in ws.iter_rows(min_row=2):
        for c in row:
            c.alignment = Alignment(wrap_text=True, vertical="top")
            c.border = Border(top=THIN, bottom=THIN, left=THIN, right=THIN)
            c.font = Font(name="Times New Roman", size=11)
        if status_col is not None:
            v = str(row[status_col].value)
            for key, color in FILLS.items():
                if v.startswith(key):
                    row[status_col].fill = PatternFill("solid", fgColor=color)
    ws.freeze_panes = "B2"
    ws.auto_filter.ref = ws.dimensions
    return ws


def real_defects() -> list[dict]:
    rows = []
    log = (REPORTS / "real_defects_log.md").read_text(encoding="utf-8")
    for line in log.splitlines():
        if line.startswith("| BUG-") or line.startswith("| TS-"):
            p = [x.strip() for x in line.strip("|").split("|")]
            rows.append(
                {
                    "id": p[0],
                    "kind": "real",
                    "title": p[3][:160],
                    "module": p[2],
                    "severity": "Critical" if p[0] in ("BUG-001", "BUG-003") else "Major",
                    "priority": "P1" if p[0] != "TS-001" else "P2",
                    "status": "Fixed",
                    "steps": p[2],
                    "expected": "Сұрау сәтті өңделеді",
                    "actual": p[3],
                    "cause": p[4],
                    "fix": p[5],
                    "evidence": p[6],
                }
            )
    sec = REPORTS / "security" / "summary.json"
    if sec.exists():
        s = json.loads(sec.read_text())
        alerts = [
            a
            for scan in ("baseline", "baseline_docs")
            for a in s.get("zap_baseline", {}).get(scan, {}).get("alerts", [])
        ] + s.get("zap_api", {}).get("alerts", [])
        seen = set()
        for a in alerts:
            if a["riskcode"] in ("0",) or a["name"] in seen:
                continue
            seen.add(a["name"])
            rows.append(
                {
                    "id": f"SEC-{len([r for r in rows if r['id'].startswith('SEC')]) + 1:02d}",
                    "kind": "real",
                    "title": f"ZAP: {a['name']}",
                    "module": "Security / " + a["site"],
                    "severity": {"3": "Critical", "2": "Major", "1": "Minor"}.get(a["riskcode"], "Minor"),
                    "priority": {"3": "P1", "2": "P2"}.get(a["riskcode"], "P3"),
                    "status": a.get("status", "Open (see Practice 12 report)"),
                    "steps": "OWASP ZAP "
                    + ("API scan" if a in s.get("zap_api", {}).get("alerts", []) else "Baseline scan"),
                    "expected": "Ескерту жоқ",
                    "actual": f"{a['risk']} — {a['count']} instance(s), CWE-{a['cweid']}",
                    "cause": "",
                    "fix": a["solution"][:300],
                    "evidence": "reports/security/zap_*.json",
                }
            )
    return rows


def main() -> None:
    res, sources = collect_results()
    cases_json = []
    rows = []
    for c in TC:
        cid, req, mod, scen, pre, data, steps, exp, prio, sev, tech, ref = c
        st, actual = status_of(ref, res)
        auto = "Automated"
        tool = "Playwright" if ref.startswith("WEB-") else "k6" if ref.startswith("perf:") else P
        rows.append([cid, req, mod, scen, pre, data, steps, exp, actual, prio, sev, st, f"{auto} ({tool})", tech, ref])
        cases_json.append(
            {
                "id": cid,
                "req": req,
                "module": mod,
                "scenario": scen,
                "preconditions": pre,
                "data": data,
                "steps": steps,
                "expected": exp,
                "actual": actual,
                "priority": prio,
                "severity": sev,
                "status": st,
                "automation": auto,
                "tool": tool,
                "technique": tech,
                "ref": ref,
            }
        )
    wb = Workbook()
    sheet(
        wb,
        "Test Cases",
        [
            ("Test Case ID", 10),
            ("Requirement ID", 10),
            ("Module", 12),
            ("Test Scenario", 32),
            ("Preconditions", 20),
            ("Test Data", 20),
            ("Test Steps", 32),
            ("Expected Result", 32),
            ("Actual Result", 40),
            ("Priority", 9),
            ("Severity", 10),
            ("Status", 10),
            ("Automation Status", 18),
            ("Technique", 13),
            ("Automated test", 50),
        ],
        rows,
        status_col=11,
        first=True,
    )
    by_case = {c["id"]: c for c in cases_json}
    sheet(
        wb,
        "Test Scenarios",
        [("Scenario ID", 10), ("Scenario", 50), ("Requirements", 16), ("Test cases", 30)],
        [list(s) for s in SCENARIOS],
    )
    manual = REPORTS / "manual" / "manual_checklist.json"
    man = {m["item"]: m for m in json.loads(manual.read_text())["items"]} if manual.exists() else {}
    sheet(
        wb,
        "Checklist",
        [("Area", 16), ("Check", 70), ("Result", 14), ("Note / evidence", 50)],
        [[a, b, man.get(b, {}).get("result", "Not Run"), man.get(b, {}).get("note", "")] for a, b in CHECKLIST],
        status_col=2,
    )
    rtm = []
    rtm_rows = []
    for rid, title, iso, risk in REQS:
        linked = [c for c in cases_json if c["req"] == rid]
        sts = {c["status"] for c in linked}
        status = (
            "Not Covered"
            if not linked
            else "Failed"
            if "Failed" in sts
            else "Passed"
            if sts == {"Passed"}
            else "Partially Run"
            if "Passed" in sts
            else "Not Run"
        )
        rtm.append(
            {
                "id": rid,
                "title": title,
                "iso": iso,
                "risk": risk,
                "cases": [c["id"] for c in linked],
                "tests": [c["ref"] for c in linked],
                "status": status,
            }
        )
        rtm_rows.append(
            [rid, title, iso, risk, ", ".join(c["id"] for c in linked), "\n".join(c["ref"] for c in linked), status]
        )
    sheet(
        wb,
        "RTM",
        [
            ("Requirement", 10),
            ("Description", 50),
            ("ISO/IEC 25010", 22),
            ("Risk", 10),
            ("Test cases", 22),
            ("Automated tests", 60),
            ("Status", 12),
        ],
        rtm_rows,
        status_col=6,
    )
    risks = [
        ("Қос брондау (race condition)", 3, 3, "SELECT … FOR UPDATE + PostgreSQL EXCLUDE; 10 ағынды тест"),
        (
            "Қол жеткізуді бақылаудың бұзылуы (IDOR, RBAC)",
            2,
            3,
            "Иелік тексеру, 404, рөлдік тәуелділіктер, security тесттер",
        ),
        ("Баға есебінің қатесі", 2, 3, "Decimal, ROUND_HALF_UP, BVA, шешімдер кестесі"),
        ("Шамадан тыс жүктемеде ілініп қалу", 3, 3, "BUG-003 түзетуі, admission control, stress тест"),
        ("JWT/құпиясөз ағуы", 1, 3, "PBKDF2 600k, құпия .env-де, Bandit, токенді кері қайтару"),
        ("Тәуелділіктердегі осалдықтар", 2, 2, "pip-audit, npm audit, CI security.yml"),
        ("UI кросс-браузерлік айырмашылықтар", 2, 1, "Playwright Chromium/Firefox/WebKit"),
        ("Аударманың жетіспеуі", 2, 1, "i18n сөздігі, WEB-16"),
    ]
    sheet(
        wb,
        "Risk Matrix",
        [
            ("Risk", 44),
            ("Probability (1-3)", 12),
            ("Impact (1-3)", 12),
            ("Score", 8),
            ("Level", 10),
            ("Mitigation / tests", 60),
        ],
        [[r, p, i, p * i, "High" if p * i >= 6 else "Medium" if p * i >= 3 else "Low", m] for r, p, i, m in risks],
    )
    defects = real_defects() + [
        {
            "id": d[0],
            "kind": "educational",
            "title": d[1],
            "module": d[2],
            "severity": d[3],
            "priority": "P2",
            "status": d[4],
            "steps": "Файлды/ветканы іске қосу",
            "expected": "Дұрыс нәтиже",
            "actual": d[1],
            "cause": "Оқу мақсатында әдейі енгізілген",
            "fix": d[4],
            "evidence": d[2],
        }
        for d in EDU_DEFECTS
    ]
    sheet(
        wb,
        "Bug Report",
        [
            ("ID", 9),
            ("Type", 11),
            ("Title", 46),
            ("Module / where found", 24),
            ("Severity", 10),
            ("Priority", 8),
            ("Status", 12),
            ("Actual", 40),
            ("Root cause", 40),
            ("Fix", 40),
            ("Evidence", 30),
        ],
        [
            [
                d["id"],
                "Нақты" if d["kind"] == "real" else "Оқу",
                d["title"],
                d["module"],
                d["severity"],
                d["priority"],
                d["status"],
                d["actual"],
                d["cause"],
                d["fix"],
                d["evidence"],
            ]
            for d in defects
        ],
        status_col=6,
    )
    cnt = Counter(c["status"] for c in cases_json)
    by_mod = Counter((c["module"], c["status"]) for c in cases_json)
    summary_rows = (
        [["Барлық тест-кейс", len(cases_json)]]
        + [[k, v] for k, v in cnt.items()]
        + [[""], ["Модуль / күй", ""]]
        + [[f"{m} / {s}", n] for (m, s), n in sorted(by_mod.items())]
        + [[""], ["Нәтиже көздері (JUnit XML, уақыты)", ""]]
        + [[k, v] for k, v in sources.items()]
    )
    sheet(wb, "Summary", [("Көрсеткіш", 40), ("Мәні", 30)], summary_rows)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    wb.save(OUT)
    (REPORTS / "test_cases.json").write_text(
        json.dumps(
            {
                "generated_at": datetime.now().isoformat(timespec="seconds"),
                "cases": cases_json,
                "scenarios": SCENARIOS,
                "sources": sources,
            },
            ensure_ascii=False,
            indent=1,
        )
    )
    (REPORTS / "rtm.json").write_text(json.dumps({"requirements": rtm}, ensure_ascii=False, indent=1))
    (REPORTS / "defects.json").write_text(json.dumps({"defects": defects}, ensure_ascii=False, indent=1))
    print(f"{OUT}: {len(cases_json)} cases {dict(cnt)}; requirements {len(rtm)}; defects {len(defects)}")
    if not by_case:
        raise SystemExit("no test cases generated")


if __name__ == "__main__":
    main()
