#!/usr/bin/env python3
"""Run REAL performance experiments against the LOCAL QonaqHub backend and save metrics.

Safety: only http://127.0.0.1 targets are allowed; load is bounded (max 400 VUs, max 10 min per run).

Usage:
    python performance/run_performance.py all          # full plan (~25 min)
    python performance/run_performance.py k6 jmeter    # selected parts
    parts: k6, jmeter, locust, stress, spike, soak, load2min
Output: reports/performance/summary.json (+ raw k6 JSON, JMeter JTL/HTML, Locust CSV)
"""

from __future__ import annotations

import csv
import json
import os
import shutil
import statistics
import subprocess
import sys
import threading
import time
import urllib.request
from datetime import datetime
from pathlib import Path

import psutil

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "reports" / "performance"
OUT.mkdir(parents=True, exist_ok=True)
HOST, PORT = "127.0.0.1", int(os.getenv("PERF_PORT", "8000"))
BASE = f"http://{HOST}:{PORT}"
USERS = [10, 50, 100, 200]
DURATION = int(os.getenv("PERF_DURATION", "60"))
SUMMARY = OUT / "summary.json"
STOP_FILE = ROOT / ".run" / "perf.stop"


def backend_process() -> psutil.Process | None:
    """Find the PID listening on PORT (lsof works on macOS without root, psutil.net_connections does not)."""
    try:
        out = subprocess.run(
            check=False,
            args=["lsof", "-nP", f"-iTCP:{PORT}", "-sTCP:LISTEN", "-t"],
            capture_output=True,
            text=True,
            timeout=10,
        ).stdout
        pids = [int(x) for x in out.split()]
        return psutil.Process(pids[0]) if pids else None
    except (OSError, ValueError, psutil.Error):
        return None


def pg_stats() -> dict[str, int]:
    sql = (
        "select xact_commit, xact_rollback, tup_fetched, blks_hit, blks_read, "
        "(select count(*) from pg_stat_activity where datname='qonaqhub') from pg_stat_database where datname='qonaqhub'"
    )
    try:
        out = subprocess.run(
            check=False,
            args=["docker", "exec", "qonaqhub-db", "psql", "-U", "qonaq", "-d", "qonaqhub", "-At", "-c", sql],
            capture_output=True,
            text=True,
            timeout=10,
        ).stdout.strip()
        a = [int(x) for x in out.split("|")]
        return dict(
            zip(["xact_commit", "xact_rollback", "tup_fetched", "blks_hit", "blks_read", "connections"], a, strict=True)
        )
    except Exception:
        return {}


class ResourceSampler(threading.Thread):
    """Samples backend CPU/RAM, host network and PostgreSQL container CPU every second."""

    def __init__(self) -> None:
        super().__init__(daemon=True)
        self.proc = backend_process()
        self.samples: list[dict[str, float]] = []
        self._stop = threading.Event()

    def run(self) -> None:
        net0 = psutil.net_io_counters(pernic=True).get("lo0") or psutil.net_io_counters()
        if self.proc:
            self.proc.cpu_percent(None)
        while not self._stop.wait(1.0):
            net = psutil.net_io_counters(pernic=True).get("lo0") or psutil.net_io_counters()
            s = {
                "t": time.time(),
                "sys_cpu": psutil.cpu_percent(None),
                "sys_ram_pct": psutil.virtual_memory().percent,
                "net_bytes": (net.bytes_sent + net.bytes_recv) - (net0.bytes_sent + net0.bytes_recv),
            }
            if self.proc:
                try:
                    s["api_cpu"] = self.proc.cpu_percent(None)
                    s["api_rss_mb"] = self.proc.memory_info().rss / 1e6
                except psutil.Error:
                    pass
            self.samples.append(s)

    def stop(self) -> dict[str, float]:
        self._stop.set()
        self.join(3)
        if not self.samples:
            return {}
        res = {
            "api_cpu_avg_pct": round(statistics.mean(x.get("api_cpu", 0) for x in self.samples), 1),
            "api_cpu_max_pct": round(max(x.get("api_cpu", 0) for x in self.samples), 1),
            "api_ram_max_mb": round(max(x.get("api_rss_mb", 0) for x in self.samples), 1),
            "sys_cpu_avg_pct": round(statistics.mean(x["sys_cpu"] for x in self.samples), 1),
            "sys_ram_pct": round(statistics.mean(x["sys_ram_pct"] for x in self.samples), 1),
            "loopback_mb": round(self.samples[-1]["net_bytes"] / 1e6, 1),
        }
        try:
            stats = subprocess.run(
                check=False,
                args=["docker", "stats", "--no-stream", "--format", "{{.CPUPerc}}|{{.MemUsage}}", "qonaqhub-db"],
                capture_output=True,
                text=True,
                timeout=15,
            ).stdout.strip()
            res["db_container_snapshot"] = stats
        except (OSError, subprocess.SubprocessError) as err:
            res["db_container_snapshot"] = f"unavailable: {err}"
        return res


def percentile(values: list[float], p: float) -> float:
    if not values:
        return 0.0
    vs = sorted(values)
    k = (len(vs) - 1) * p / 100
    f, c = int(k), min(int(k) + 1, len(vs) - 1)
    return vs[f] + (vs[c] - vs[f]) * (k - f)


def save(key: str, value: dict) -> None:
    data = json.loads(SUMMARY.read_text()) if SUMMARY.exists() else {"runs": {}}
    data["runs"][key] = value
    data["updated_at"] = datetime.now().isoformat(timespec="seconds")
    data["environment"] = {
        "target": BASE,
        "machine": subprocess.run(
            ["sysctl", "-n", "machdep.cpu.brand_string", "hw.model"], capture_output=True, text=True, check=False
        )
        .stdout.replace("\n", " ")
        .strip()
        or "local",
        "cpu_count": psutil.cpu_count(),
        "backend": "uvicorn, 1 worker, FastAPI + PostgreSQL 16 (Docker); API_CONCURRENCY=30 (BUG-003 fix)",
        "note": "real measurements",
    }
    SUMMARY.write_text(json.dumps(data, indent=2, ensure_ascii=False))


def recovery_check() -> dict:
    """After every run: does the API answer again and are DB sessions released? (detects BUG-003-type hangs)"""
    time.sleep(3)
    t = time.perf_counter()
    try:
        status: int | str = urllib.request.urlopen(f"{BASE}/api/health", timeout=5).status
    except Exception as exc:
        status = type(exc).__name__
    q = (
        "select count(*) from pg_stat_activity where datname='qonaqhub' and state='idle in transaction' "
        "and now()-state_change > interval '2 seconds'"
    )
    p = subprocess.run(
        ["docker", "exec", "qonaqhub-db", "psql", "-U", "qonaq", "-d", "qonaqhub", "-At", "-c", q],
        capture_output=True,
        text=True,
        check=False,
    )
    return {
        "health_status": status,
        "health_seconds": round(time.perf_counter() - t, 3),
        "stuck_idle_in_transaction": int(p.stdout.strip() or -1),
    }


def measured(key: str, fn) -> dict:  # type: ignore[no-untyped-def]
    if STOP_FILE.exists():
        print("stop file found, skipping", key)
        return {}
    db0 = pg_stats()
    sampler = ResourceSampler()
    sampler.start()
    started = datetime.now().isoformat(timespec="seconds")
    metrics = fn()
    res = sampler.stop()
    db1 = pg_stats()
    if db0 and db1:
        res["db_transactions"] = db1["xact_commit"] - db0["xact_commit"]
        res["db_rows_fetched"] = db1["tup_fetched"] - db0["tup_fetched"]
        hit = db1["blks_hit"] - db0["blks_hit"]
        read = db1["blks_read"] - db0["blks_read"]
        res["db_cache_hit_pct"] = round(100 * hit / (hit + read), 2) if hit + read else 100.0
        res["db_connections_after"] = db1["connections"]
    result = {"started_at": started, **metrics, "resources": res, "recovery": recovery_check()}
    save(key, result)
    print(key, json.dumps({k: v for k, v in result.items() if k != "resources"}), flush=True)
    return result


# ------------------------------------------------------------------ k6 ---
def k6(profile: str, vus: int, duration: int) -> dict:
    raw = OUT / f"k6_{profile}_{vus}.json"
    cmd = [
        "k6",
        "run",
        "--quiet",
        "-e",
        f"BASE={BASE}",
        "-e",
        f"PROFILE={profile}",
        "-e",
        f"VUS={vus}",
        "-e",
        f"DURATION={duration}s",
        "-e",
        f"OUT={raw}",
        str(ROOT / "performance" / "k6" / "qonaqhub_load.js"),
    ]
    subprocess.run(cmd, cwd=ROOT / "performance" / "k6", check=False)
    m = json.loads(raw.read_text())["metrics"]
    d = m["http_req_duration"]["values"]
    return {
        "tool": "k6",
        "profile": profile,
        "vus": vus,
        "avg_ms": round(d["avg"], 2),
        "median_ms": round(d["med"], 2),
        "p90_ms": round(d["p(90)"], 2),
        "p95_ms": round(d["p(95)"], 2),
        "p99_ms": round(d["p(99)"], 2),
        "max_ms": round(d["max"], 2),
        "requests": int(m["http_reqs"]["values"]["count"]),
        "rps": round(m["http_reqs"]["values"]["rate"], 2),
        "error_pct": round(m["http_req_failed"]["values"]["rate"] * 100, 3),
        "vus_max": int(m.get("vus_max", {}).get("values", {}).get("max", vus)),
        "thresholds_ok": all(t.get("ok") is not False for v in m.values() for t in v.get("thresholds", {}).values()),
    }


# -------------------------------------------------------------- JMeter ---
def jmeter(users: int, duration: int) -> dict:
    res_dir = ROOT / "performance" / "jmeter" / "results"
    res_dir.mkdir(exist_ok=True)
    jtl = res_dir / f"jmeter_{users}.jtl"
    html = OUT / f"jmeter_html_{users}"
    for p in (jtl,):
        p.unlink(missing_ok=True)
    shutil.rmtree(html, ignore_errors=True)
    env = {**os.environ, "JVM_ARGS": "-Xms512m -Xmx2g"}
    subprocess.run(
        check=False,
        args=[
            "jmeter",
            "-n",
            "-t",
            str(ROOT / "performance" / "jmeter" / "qonaqhub_load.jmx"),
            f"-Jusers={users}",
            f"-Jduration={duration}",
            "-Jrampup=5",
            f"-Jhost={HOST}",
            f"-Jport={PORT}",
            "-l",
            str(jtl),
            "-e",
            "-o",
            str(html),
            "-j",
            str(res_dir / f"jmeter_{users}.log"),
        ],
        env=env,
        stdout=subprocess.DEVNULL,
    )
    elapsed, ok, ts = [], 0, []
    with jtl.open() as fh:
        for row in csv.DictReader(fh):
            elapsed.append(float(row["elapsed"]))
            ok += row["success"] == "true"
            ts.append(int(row["timeStamp"]))
    span = (max(ts) - min(ts)) / 1000 if ts else 1
    return {
        "tool": "jmeter",
        "profile": "load",
        "vus": users,
        "avg_ms": round(statistics.mean(elapsed), 2),
        "median_ms": round(statistics.median(elapsed), 2),
        "p90_ms": round(percentile(elapsed, 90), 2),
        "p95_ms": round(percentile(elapsed, 95), 2),
        "p99_ms": round(percentile(elapsed, 99), 2),
        "max_ms": max(elapsed),
        "requests": len(elapsed),
        "rps": round(len(elapsed) / span, 2),
        "error_pct": round(100 * (len(elapsed) - ok) / len(elapsed), 3),
        "html_report": str(html.relative_to(ROOT)),
    }


# -------------------------------------------------------------- Locust ---
def locust(users: int, duration: int) -> dict:
    prefix = OUT / f"locust_{users}"
    subprocess.run(
        check=False,
        args=[
            str(ROOT / ".venv" / "bin" / "locust"),
            "-f",
            str(ROOT / "performance" / "locust" / "locustfile.py"),
            "--host",
            BASE,
            "--headless",
            "-u",
            str(users),
            "-r",
            str(max(1, users // 5)),
            "-t",
            f"{duration}s",
            "--csv",
            str(prefix),
            "--html",
            f"{prefix}.html",
            "--only-summary",
        ],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    with open(f"{prefix}_stats.csv") as fh:
        rows = list(csv.DictReader(fh))
    agg = next(r for r in rows if r["Name"] == "Aggregated")
    req = int(agg["Request Count"])
    endpoints = {
        r["Name"]: {
            "avg_ms": round(float(r["Average Response Time"]), 1),
            "p95_ms": float(r["95%"]),
            "requests": int(r["Request Count"]),
        }
        for r in rows
        if r["Name"] != "Aggregated"
    }
    return {
        "tool": "locust",
        "profile": "load",
        "vus": users,
        "avg_ms": round(float(agg["Average Response Time"]), 2),
        "median_ms": float(agg["Median Response Time"]),
        "p90_ms": float(agg["90%"]),
        "p95_ms": float(agg["95%"]),
        "p99_ms": float(agg["99%"]),
        "max_ms": float(agg["Max Response Time"]),
        "requests": req,
        "rps": round(float(agg["Requests/s"]), 2),
        "error_pct": round(100 * int(agg["Failure Count"]) / max(req, 1), 3),
        "endpoints": endpoints,
    }


def main() -> int:
    parts = set(sys.argv[1:] or ["all"])
    if "all" in parts:
        parts = {"k6", "jmeter", "locust", "load2min", "stress", "spike", "soak"}
    if backend_process() is None:
        print(f"Backend is not running on {BASE}. Start it first (START_MAC.command).")
        return 2
    STOP_FILE.unlink(missing_ok=True)
    if "k6" in parts:
        for u in USERS:
            measured(f"k6_load_{u}", lambda u=u: k6("load", u, DURATION))
    if "jmeter" in parts:
        for u in USERS:
            measured(f"jmeter_load_{u}", lambda u=u: jmeter(u, DURATION))
    if "locust" in parts:
        for u in (10, 50):
            measured(f"locust_load_{u}", lambda u=u: locust(u, DURATION))
    if "load2min" in parts:  # Lecture 11, experiment A: 50 users, 2 minutes
        measured("k6_load2min_50", lambda: k6("load", 50, 120))
    if "stress" in parts:  # experiment B: 50 -> 100 -> 200 -> 400
        measured("k6_stress", lambda: k6("stress", 400, 0))
    if "spike" in parts:
        measured("k6_spike", lambda: k6("spike", 200, 0))
    if "soak" in parts:
        measured("k6_soak", lambda: k6("soak", 20, int(os.getenv("SOAK_SECONDS", "300"))))
    return 0


if __name__ == "__main__":
    sys.exit(main())
