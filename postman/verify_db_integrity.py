#!/usr/bin/env python3
"""Practice 15: verify in PostgreSQL that the data created by the Postman chain is consistent.

Reads the variables Newman exported after the chain (reports/postman/chain_final_collection.json)
and checks the rows directly in the database (read-only queries).
"""

from __future__ import annotations

import json
import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))

from sqlalchemy import text

from app.db import engine


def main() -> int:
    # IDs are taken from the REAL responses recorded by Newman's JSON reporter (reports/postman/chain.json).
    # (newman --export-collection does not persist runtime collectionVariables, so the export has empty values.)
    run = json.loads((ROOT / "reports/postman/chain.json").read_text())["run"]
    bodies = {}
    for e in run["executions"]:
        raw = bytes(e["response"]["stream"]["data"]).decode()
        try:
            bodies[e["item"]["name"]] = json.loads(raw)
        except ValueError:
            bodies[e["item"]["name"]] = raw
    created = next(b for n, b in bodies.items() if n.startswith("6."))
    booking_id, user_id, room_id = int(created["id"]), int(created["user_id"]), int(created["room_id"])
    v = {"reference": created["reference"]}
    checks: list[dict] = []

    def check(name: str, ok: bool, detail: object) -> None:
        checks.append({"check": name, "result": "PASS" if ok else "FAIL", "detail": detail})

    with engine.connect() as c:
        b = (
            c.execute(
                text(
                    "SELECT b.*, r.price_per_night AS room_price FROM bookings b JOIN rooms r ON r.id=b.room_id WHERE b.id=:i"
                ),
                {"i": booking_id},
            )
            .mappings()
            .first()
        )
        u = (
            c.execute(text("SELECT id, email, email_verified FROM users WHERE id=:i"), {"i": user_id})
            .mappings()
            .first()
        )
        logs = [
            r[0]
            for r in c.execute(
                text("SELECT action FROM audit_logs WHERE entity='booking' AND entity_id=:i ORDER BY id"),
                {"i": str(booking_id)},
            )
        ]
        overlap = (
            c.execute(
                text("""SELECT count(*) FROM bookings o WHERE o.room_id=:r AND o.id<>:i
             AND o.status IN ('pending','confirmed','checked_in') AND daterange(o.check_in,o.check_out,'[)') && daterange(:ci,:co,'[)')"""),
                {"r": b["room_id"], "i": booking_id, "ci": b["check_in"], "co": b["check_out"]},
            ).scalar()
            if b
            else None
        )
    check("user row exists", u is not None, dict(u) if u else None)
    check("email verified after /verify-email", bool(u and u["email_verified"]), u and u["email_verified"])
    check("booking row exists", b is not None, booking_id)
    if b:
        check("booking belongs to chain user (FK users)", b["user_id"] == user_id, {"user_id": b["user_id"]})
        check("booking room = room chosen from availability", b["room_id"] == room_id, {"room_id": b["room_id"]})
        check("status after cancel = cancelled", b["status"] == "cancelled", b["status"])
        nights = (b["check_out"] - b["check_in"]).days
        check(
            "nights column = check_out - check_in (after PUT)",
            b["nights"] == nights,
            {"nights": b["nights"], "dates": [str(b["check_in"]), str(b["check_out"])]},
        )
        check("reference matches API response", b["reference"] == v.get("reference"), b["reference"])
        check(
            "base_amount = price_per_night × nights",
            float(b["base_amount"]) == float(b["room_price"]) * nights,
            {"base_amount": float(b["base_amount"]), "price": float(b["room_price"])},
        )
        check("no other active booking overlaps", overlap == 0, overlap)
        check("check_in in the future", b["check_in"] > date.today(), str(b["check_in"]))
    check(
        "audit log has create → modify → cancel",
        logs[:1] == ["booking.create"] and "booking.modify" in logs and "booking.cancel" in logs,
        logs,
    )
    result = {
        "booking_id": booking_id,
        "user_id": user_id,
        "checks": checks,
        "passed": sum(x["result"] == "PASS" for x in checks),
        "failed": sum(x["result"] == "FAIL" for x in checks),
    }
    out = ROOT / "reports/postman/db_integrity.json"
    out.write_text(json.dumps(result, ensure_ascii=False, indent=2, default=str))
    for x in checks:
        print(f"[{x['result']}] {x['check']}: {x['detail']}")
    return 1 if result["failed"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
