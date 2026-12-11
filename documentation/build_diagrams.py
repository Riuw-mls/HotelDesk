#!/usr/bin/env python3
"""Diagrams for the reports (matplotlib only, no external tools).

ER diagram is generated from the real SQLAlchemy metadata (backend/app/models.py), not drawn by hand.
Output: screenshots/diagrams/*.png (served by QA Center and embedded in the Word reports).
"""

from __future__ import annotations

import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))
OUT = ROOT / "screenshots" / "diagrams"
NAVY, TEAL, SAND, RED, AMBER, GREY = "#14213d", "#2ec4b6", "#efe6d2", "#d1495b", "#e9a23b", "#8d99ae"


def canvas(w: float, h: float):
    fig, ax = plt.subplots(figsize=(w, h))
    ax.set_xlim(0, w * 10)
    ax.set_ylim(0, h * 10)
    ax.axis("off")
    return fig, ax


def box(ax, x, y, w, h, text, fc=SAND, ec=NAVY, fs=9, bold=False, tc=NAVY):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.4,rounding_size=1.2", fc=fc, ec=ec, lw=1.4))
    ax.text(
        x + w / 2,
        y + h / 2,
        text,
        ha="center",
        va="center",
        fontsize=fs,
        color=tc,
        fontweight="bold" if bold else "normal",
        wrap=True,
    )


def arrow(ax, p1, p2, text="", color=NAVY, style="-|>", fs=8, rad=0.0):
    ax.add_patch(
        FancyArrowPatch(
            p1, p2, arrowstyle=style, mutation_scale=12, color=color, lw=1.3, connectionstyle=f"arc3,rad={rad}"
        )
    )
    if text:
        ax.text(
            (p1[0] + p2[0]) / 2,
            (p1[1] + p2[1]) / 2 + 1.2,
            text,
            ha="center",
            fontsize=fs,
            color=color,
            bbox={"fc": "white", "ec": "none", "pad": 0.5},
        )


def save(fig, name: str) -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    fig.tight_layout()
    fig.savefig(OUT / name, dpi=160, bbox_inches="tight")
    plt.close(fig)
    print("saved", OUT / name)


def er() -> None:
    from app import models  # noqa: F401  # registers tables on Base.metadata
    from app.db import Base

    tables = {t.name: t for t in Base.metadata.sorted_tables}
    layout = [
        ["roles", "users", "audit_logs"],
        ["cities", "hotels"],
        ["amenities", "hotel_amenities", "reviews", "favorites"],
        ["room_types", "rooms", "bookings"],
        ["promo_codes", "payments"],
    ]
    placed = {n for col in layout for n in col}
    layout[-1] += [n for n in tables if n not in placed]  # never drop a table
    row, head, gap, width, colgap = 2.5, 4.0, 4.0, 33.0, 6.0
    col_h = [sum(head + row * len(tables[n].columns) + gap for n in col) for col in layout]
    total_h = max(col_h) + 12
    total_w = len(layout) * (width + colgap) + 10
    fig, ax = plt.subplots(figsize=(total_w / 10, total_h / 10))
    ax.set_xlim(0, total_w)
    ax.set_ylim(0, total_h)
    ax.axis("off")
    geo: dict[str, tuple[float, float, float, list[str]]] = {}  # name -> x, top, height, column names
    for ci, col in enumerate(layout):
        x = 9 + ci * (width + colgap)
        top = total_h - 9
        for name in col:
            t = tables[name]
            cols = list(t.columns)
            h = head + row * len(cols)
            y = top - h
            ax.add_patch(
                FancyBboxPatch(
                    (x, y), width, h, boxstyle="round,pad=0.2,rounding_size=0.6", fc="white", ec=NAVY, lw=1.2, zorder=3
                )
            )
            ax.add_patch(
                FancyBboxPatch(
                    (x, top - head), width, head, boxstyle="round,pad=0.2,rounding_size=0.6", fc=NAVY, ec=NAVY, zorder=4
                )
            )
            ax.text(
                x + width / 2,
                top - head / 2,
                name,
                ha="center",
                va="center",
                color="white",
                fontsize=8.5,
                fontweight="bold",
                zorder=5,
            )
            for i, c in enumerate(cols):
                yy = top - head - row * (i + 0.5)
                mark = "PK " if c.primary_key else "FK " if c.foreign_keys else "   "
                ax.text(
                    x + 1,
                    yy,
                    f"{mark}{c.name}",
                    fontsize=6.6,
                    family="monospace",
                    va="center",
                    zorder=5,
                    color=RED if c.primary_key else TEAL if c.foreign_keys else "#333",
                )
                ax.text(
                    x + width - 1,
                    yy,
                    str(c.type).split("(")[0][:10].lower(),
                    fontsize=5.8,
                    ha="right",
                    va="center",
                    color=GREY,
                    zorder=5,
                )
            geo[name] = (x, top, h, [c.name for c in cols])
            top = y - gap
    for name, t in tables.items():
        x, top, _h, names = geo[name]
        for fk in t.foreign_keys:
            px, ptop, _ph, _pn = geo[fk.column.table.name]
            y1 = top - head - row * (names.index(fk.parent.name) + 0.5)
            y2 = ptop - head / 2
            if abs(px - x) < 1:  # same column: loop on the left side
                p1, p2, rad = (x, y1), (px, y2), -0.5
            elif px > x:
                p1, p2, rad = (x + width, y1), (px, y2), 0.15
            else:
                p1, p2, rad = (x, y1), (px + width, y2), 0.15
            ax.add_patch(
                FancyArrowPatch(
                    p1,
                    p2,
                    arrowstyle="-|>",
                    mutation_scale=10,
                    color=GREY,
                    lw=1.0,
                    connectionstyle=f"arc3,rad={rad}",
                    zorder=1,
                    alpha=0.85,
                )
            )
    ax.text(
        2,
        total_h - 3,
        f"QonaqHub — ER диаграммасы ({len(tables)} кесте, SQLAlchemy метадеректерінен автоматты түрде)."
        " Көрсеткі: FK → сілтеме жасалатын кесте",
        color=NAVY,
        fontsize=12,
    )
    save(fig, "er_diagram.png")


def architecture() -> None:
    fig, ax = canvas(14, 7.5)
    box(ax, 4, 58, 26, 10, "Браузер\n(Chrome, Safari, Firefox)", fc="white")
    box(ax, 4, 38, 26, 10, "QonaqHub Frontend\nReact 19 + TS + Vite :5173", fc=SAND, bold=True)
    box(ax, 4, 18, 26, 10, "QA Center\nReact :5174 + API :8100", fc=SAND)
    box(
        ax,
        48,
        38,
        34,
        22,
        "QonaqHub Backend (FastAPI :8000)\n\nrouters: auth, catalog, bookings,\nme, admin\nservices: pricing, booking_state,\nbooking_service, validation\nsecurity: JWT, PBKDF2, RBAC\nmiddleware: CSP, metrics, admission",
        fc="#e7f7f5",
        bold=False,
    )
    box(
        ax,
        100,
        44,
        32,
        12,
        "PostgreSQL 16 (Docker :5442)\n14 кесте, EXCLUDE constraint\nqonaqhub / qonaqhub_test",
        fc="#dbe4f3",
    )
    box(ax, 100, 24, 32, 10, "Alembic миграциялары\nseed_data/seed.py", fc="white")
    box(ax, 100, 62, 32, 8, "Prometheus :9090 → Grafana :3000", fc="white")
    box(ax, 48, 10, 34, 10, "Тестілеу: pytest, Playwright, Newman,\nk6/JMeter/Locust, ZAP, Bandit", fc="white")
    box(ax, 4, 2, 26, 8, "GitHub Actions: ci.yml, security.yml", fc="white")
    arrow(ax, (17, 58), (17, 48.5), "HTTP")
    arrow(ax, (30.5, 43), (47.5, 47), "REST/JSON + JWT")
    arrow(ax, (30.5, 23), (47.5, 40), "есептер, ақ тізімдегі командалар", rad=-0.1)
    arrow(ax, (82.5, 49), (99.5, 50), "SQLAlchemy 2 / psycopg 3")
    arrow(ax, (116, 34.5), (116, 43.5), "schema")
    arrow(ax, (99.5, 66), (82.5, 56), "/metrics scrape", rad=0.1)
    arrow(ax, (65, 20.5), (65, 37.5), "тексерулер")
    ax.set_title("QonaqHub — жүйе архитектурасы", color=NAVY, fontsize=13, loc="left")
    save(fig, "architecture.png")


def stlc() -> None:
    fig, ax = canvas(14, 4.4)
    steps = [
        ("Requirement\nAnalysis", "FR/NFR, RTM"),
        ("Test\nPlanning", "Test Plan,\nStrategy"),
        ("Test Case\nDevelopment", "78 кейс,\nавтотесттер"),
        ("Environment\nSetup", "Docker PG,\nqonaqhub_test"),
        ("Test\nExecution", "pytest, PW,\nNewman, k6"),
        ("Test Cycle\nClosure", "Summary,\nQuality report"),
    ]
    for i, (s, d) in enumerate(steps):
        x = 3 + i * 23
        box(
            ax, x, 18, 18, 14, s, fc=NAVY if i in (0, 5) else SAND, tc="white" if i in (0, 5) else NAVY, bold=True, fs=9
        )
        ax.text(x + 9, 10, d, ha="center", va="center", fontsize=8, color="#444")
        if i < len(steps) - 1:
            arrow(ax, (x + 18.6, 25), (x + 22.6, 25))
    ax.text(
        70,
        38,
        "Entry criteria → әр кезеңнің кіру шарты;  Exit criteria → 0 failed, coverage ≥ 80 %, Critical ақау жоқ",
        ha="center",
        fontsize=9,
        color=TEAL,
    )
    ax.set_title("STLC — QonaqHub жобасындағы тестілеудің өмірлік циклі", color=NAVY, fontsize=12, loc="left")
    save(fig, "stlc.png")


def cicd() -> None:
    fig, ax = canvas(15, 4.8)
    st = [
        "Git\nCommit",
        "Build",
        "Static\nAnalysis",
        "Unit/Int/\nAPI tests",
        "UI tests\n(Playwright)",
        "Security\n(SAST/SCA)",
        "Quality\nGate",
        "Artifacts",
        "Docker\nBuild",
        "Deploy\n(test env)",
    ]
    for i, s in enumerate(st):
        x = 2 + i * 14.7
        box(ax, x, 20, 11.5, 12, s, fc=TEAL if s.startswith("Quality") else SAND, fs=8, bold=True)
        if i < len(st) - 1:
            arrow(ax, (x + 12, 26), (x + 14.4, 26))
    ax.text(
        75,
        41,
        "Pull Request → ci.yml (8 job, needs: тізбегі)  ·  security.yml: SAST + SCA + DAST (ZAP) + Security Gate",
        ha="center",
        fontsize=9,
        color=NAVY,
    )
    ax.text(
        75,
        8,
        "Gate: барлық тест өтті · coverage ≥ 80 % · Bandit Medium/High = 0 · pip-audit CVE = 0 · ZAP High = 0",
        ha="center",
        fontsize=9,
        color=RED,
    )
    ax.set_title(
        "CI/CD pipeline: Commit → Build → Testing → Analysis → Quality Gate → Artifacts → Deployment",
        color=NAVY,
        fontsize=12,
        loc="left",
    )
    save(fig, "cicd.png")


def security_arch() -> None:
    fig, ax = canvas(14, 7)
    box(ax, 3, 52, 24, 10, "Клиент (браузер)\nJWT localStorage", fc="white")
    box(
        ax,
        38,
        50,
        30,
        14,
        "Edge middleware\nCORS allow-list · CSP · X-Frame-Options\nnosniff · no-store · admission control",
        fc="#fde7ea",
    )
    box(
        ax,
        78,
        50,
        30,
        14,
        "Аутентификация\nJWT HS256 (iss, exp, jti), revoke\nPBKDF2-SHA256 600k, brute-force 5/300 с",
        fc="#fde7ea",
    )
    box(ax, 78, 28, 30, 14, "Авторизация\nRBAC (guest/user/admin)\nиелік тексеру → 404 (IDOR)", fc="#fde7ea")
    box(ax, 38, 28, 30, 14, "Валидация\nPydantic схемалары, HTML тыйымы\nпараметрленген SQL (ORM)", fc="#fde7ea")
    box(ax, 112, 38, 24, 14, "PostgreSQL\nCHECK, UNIQUE, FK,\nEXCLUDE (қос брондау)", fc="#dbe4f3")
    box(ax, 3, 28, 24, 14, "Audit log\nauth.login_failed,\nbooking.*, admin.*", fc="white")
    box(
        ax,
        20,
        4,
        100,
        12,
        "DevSecOps: Bandit (SAST) · pip-audit, npm audit (SCA) · OWASP ZAP Baseline/API scan (DAST) · security pytest (OWASP Top 10) · Security Quality Gate (security.yml)",
        fc=SAND,
        fs=8.5,
    )
    arrow(ax, (27.5, 57), (37.5, 57), "HTTPS (prod)")
    arrow(ax, (68.5, 57), (77.5, 57))
    arrow(ax, (93, 49.5), (93, 42.5))
    arrow(ax, (77.5, 35), (68.5, 35))
    arrow(ax, (108.5, 35), (111.5, 42))
    arrow(ax, (37.5, 35), (27.5, 35))
    ax.set_title("QonaqHub — қауіпсіздік архитектурасы (қорғаныс қабаттары)", color=NAVY, fontsize=12, loc="left")
    save(fig, "security_architecture.png")


def proxy() -> None:
    fig, ax = canvas(14, 6)
    box(ax, 3, 40, 26, 12, "Chrome\n(бөлек профиль)", fc="white", bold=True)
    box(ax, 45, 40, 30, 12, "OWASP ZAP Desktop\n127.0.0.1:8080", fc="#fde7ea", bold=True)
    box(ax, 3, 10, 26, 12, "Safari / WebKit", fc="white", bold=True)
    box(ax, 45, 10, 30, 12, "ZAP Docker контейнері\nqonaqhub-zap-proxy\n127.0.0.1:8090", fc="#fde7ea", bold=True)
    box(ax, 98, 25, 34, 16, "QonaqHub\nFrontend :5173\nBackend :8000 / :8003", fc="#e7f7f5", bold=True)
    arrow(ax, (29.5, 46), (44.5, 46), "1-нұсқа: HTTP прокси")
    arrow(ax, (29.5, 16), (44.5, 16), "2-нұсқа: HTTP прокси")
    arrow(ax, (75.5, 46), (97.5, 36), "сұрау → жауап")
    arrow(ax, (75.5, 16), (97.5, 30), "host.docker.internal")
    ax.text(60, 31, "History · Sites · Alerts · Request/Response", ha="center", fontsize=9, color=RED)
    ax.set_title("Browser → Proxy → Backend: екі прокси нұсқасы (12-дәріс)", color=NAVY, fontsize=12, loc="left")
    save(fig, "proxy_scheme.png")


def pyramid() -> None:
    fig, ax = canvas(9, 6)
    levels = [
        ("UI / E2E (Playwright)", 30, RED),
        ("System + Acceptance", 45, AMBER),
        ("Integration + API", 62, TEAL),
        ("Unit", 80, NAVY),
    ]
    for i, (name, w, c) in enumerate(levels):
        y = 44 - i * 12
        ax.add_patch(FancyBboxPatch((45 - w / 2, y), w, 10, boxstyle="round,pad=0.2", fc=c, ec="white"))
        ax.text(45, y + 5, name, ha="center", va="center", color="white", fontsize=10, fontweight="bold")
    ax.set_title("Тест пирамидасы (QonaqHub)", color=NAVY, fontsize=12, loc="left")
    save(fig, "test_pyramid.png")


def state_machine() -> None:
    fig, ax = canvas(12, 5)
    nodes = {
        "Pending": (10, 26),
        "Confirmed": (45, 26),
        "Checked-in": (80, 26),
        "Completed": (108, 26),
        "Cancelled": (45, 4),
    }
    for n, (x, y) in nodes.items():
        box(
            ax,
            x,
            y,
            20 if n != "Completed" else 10,
            9,
            n,
            fc=TEAL if n == "Completed" else RED if n == "Cancelled" else SAND,
            bold=True,
            tc="white" if n in ("Completed", "Cancelled") else NAVY,
        )
    arrow(ax, (30.5, 30.5), (44.5, 30.5), "төлем / әкімші")
    arrow(ax, (65.5, 30.5), (79.5, 30.5), "кіру")
    arrow(ax, (100.5, 30.5), (107.5, 30.5))
    arrow(ax, (20, 25.5), (45, 12), "бас тарту", rad=0.15)
    arrow(ax, (55, 25.5), (55, 13.5), "бас тарту + қайтарым")
    ax.text(
        60,
        45,
        "Рұқсат етілген 5 ауысу; қалған 20 ауысу тыйым салынған (InvalidTransitionError / 409)",
        ha="center",
        fontsize=9,
        color=NAVY,
    )
    ax.set_title("Брондау күйлерінің диаграммасы (State Transition)", color=NAVY, fontsize=12, loc="left")
    save(fig, "booking_states.png")


if __name__ == "__main__":
    for fn in (er, architecture, stlc, cicd, security_arch, proxy, pyramid, state_machine):
        fn()
