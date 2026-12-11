#!/usr/bin/env python3
"""Reproduce / retest BUG-003 (backend stops responding after a burst of 100 concurrent users).

Starts a SEPARATE backend on 127.0.0.1:8004 (database qonaqhub_test), runs k6 with 100 VUs for 20 s,
then checks whether the service recovers: /api/health latency and PostgreSQL 'idle in transaction' sessions.
Only the process started here is stopped. Usage: python performance/repro_bug003.py before|after
"""

from __future__ import annotations

import json
import os
import signal
import subprocess
import sys
import time
import urllib.request
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "reports" / "performance" / "bug003"
PORT = 8004
DB = "postgresql+psycopg://qonaq:qonaq_local_dev@127.0.0.1:5442/qonaqhub_test"


def health() -> dict:
    t = time.perf_counter()
    try:
        code = urllib.request.urlopen(f"http://127.0.0.1:{PORT}/api/health", timeout=5).status
    except Exception as e:
        code = type(e).__name__
    return {"status": code, "seconds": round(time.perf_counter() - t, 3)}


def idle_in_tx() -> list[str]:
    q = (
        "select state || ' ' || coalesce(wait_event,'') || ' x' || count(*) from pg_stat_activity "
        "where datname='qonaqhub_test' and pid <> pg_backend_pid() group by state, wait_event"
    )
    p = subprocess.run(
        ["docker", "exec", "qonaqhub-db", "psql", "-U", "qonaq", "-d", "qonaqhub_test", "-At", "-c", q],
        capture_output=True,
        text=True,
        check=False,
    )
    return [x for x in p.stdout.splitlines() if x]


def main() -> None:
    label = sys.argv[1] if len(sys.argv) > 1 else "run"
    OUT.mkdir(parents=True, exist_ok=True)
    env = {**os.environ, "DATABASE_URL": DB}
    log = (OUT / f"backend_{label}.log").open("w")
    srv = subprocess.Popen(
        [str(ROOT / ".venv/bin/uvicorn"), "app.main:app", "--port", str(PORT), "--app-dir", "backend"],
        cwd=ROOT,
        env=env,
        stdout=log,
        stderr=log,
        start_new_session=True,
    )
    try:
        for _ in range(40):
            if health()["status"] == 200:
                break
            time.sleep(0.5)
        res: dict = {
            "label": label,
            "executed_at": datetime.now().isoformat(timespec="seconds"),
            "health_before": health(),
        }
        raw = OUT / f"k6_{label}.json"
        subprocess.run(
            check=False,
            args=[
                "k6",
                "run",
                "--quiet",
                "-e",
                f"BASE=http://127.0.0.1:{PORT}",
                "-e",
                "VUS=100",
                "-e",
                "DURATION=20s",
                "-e",
                f"OUT={raw}",
                str(ROOT / "performance/k6/qonaqhub_load.js"),
            ],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        m = json.loads(raw.read_text())["metrics"]
        res["k6_100vu_20s"] = {
            "requests": m["http_reqs"]["values"]["count"],
            "rps": round(m["http_reqs"]["values"]["rate"], 1),
            "p95_ms": round(m["http_req_duration"]["values"]["p(95)"], 1),
            "error_pct": round(m["http_req_failed"]["values"]["rate"] * 100, 2),
        }
        time.sleep(5)
        res["after_load"] = {"health": health(), "pg_sessions": idle_in_tx()}
        time.sleep(30)
        res["after_35s_idle"] = {"health": health(), "pg_sessions": idle_in_tx()}
        log.flush()
        res["pool_timeouts_in_log"] = (OUT / f"backend_{label}.log").read_text().count("QueuePool limit")
        (OUT / f"result_{label}.json").write_text(json.dumps(res, indent=2))
        print(json.dumps(res, indent=1))
    finally:
        os.killpg(srv.pid, signal.SIGTERM)


if __name__ == "__main__":
    main()
