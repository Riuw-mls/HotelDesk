#!/usr/bin/env python3
"""OWASP ZAP in Docker against the LOCAL QonaqHub only (Practice 12, 18, 19).

    python security/run_zap.py baseline     # passive Baseline scan of backend API + frontend  (safe)
    python security/run_zap.py api         # OpenAPI scan (passive + active rules) on a separate backend :8003 / test DB
    python security/run_zap.py proxy-up     # start ZAP proxy container on 127.0.0.1:8090 (docker compose profile security)
    python security/run_zap.py proxy-check  # send requests through the Docker proxy and read ZAP History/Sites/Alerts
    python security/run_zap.py proxy-down   # stop the ZAP proxy container (only the one QonaqHub started)

Targets are fixed to host.docker.internal:<qonaqhub port>; no other host can be scanned.
A stop file .run/perf.stop (written by QA Center "Stop") terminates a running scan.
"""

from __future__ import annotations

import json
import os
import signal
import subprocess
import sys
import time
import urllib.request
from collections import Counter
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "reports" / "security"
RUN = ROOT / ".run"
IMAGE = "ghcr.io/zaproxy/zaproxy:stable"
PROXY = "http://127.0.0.1:8090"
STOP = RUN / "perf.stop"


def docker_scan(script: str, target: str, name: str, extra: list[str]) -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    os.chmod(OUT, 0o777)  # noqa: S103  # nosec B103  # local report dir only; the zap user inside the container writes the reports
    cmd = [
        "docker",
        "run",
        "--rm",
        "--name",
        f"qonaqhub-zap-{name}",
        "--add-host",
        "host.docker.internal:host-gateway",
        "-v",
        f"{OUT}:/zap/wrk:rw",
        IMAGE,
        script,
        "-t",
        target,
        "-r",
        f"zap_{name}.html",
        "-J",
        f"zap_{name}.json",
        "-w",
        f"zap_{name}.md",
        "-I",
        *extra,
    ]
    print("$", " ".join(cmd), flush=True)
    proc = subprocess.Popen(cmd)
    while proc.poll() is None:
        if STOP.exists():
            subprocess.run(["docker", "stop", f"qonaqhub-zap-{name}"], check=False)
            print("stopped by user")
        time.sleep(2)
    return proc.returncode


def summarize(name: str) -> dict:
    f = OUT / f"zap_{name}.json"
    if not f.exists():
        return {"status": "Not Run"}
    data = json.loads(f.read_text())
    alerts = [
        {
            "name": a["name"],
            "risk": a["riskdesc"].split(" ")[0],
            "riskcode": a["riskcode"],
            "confidence": a.get("confidence"),
            "cweid": a.get("cweid"),
            "count": len(a.get("instances", [])),
            "pluginid": a.get("pluginid"),
            "site": s["@name"],
            "solution": a.get("solution", "")[:400],
            "urls": sorted({i["uri"] for i in a.get("instances", [])})[:5],
        }
        for s in data.get("site", [])
        for a in s.get("alerts", [])
    ]
    return {
        "executed_at": datetime.now().isoformat(timespec="seconds"),
        "zap_version": data.get("@version"),
        "sites": [s["@name"] for s in data.get("site", [])],
        "alerts": alerts,
        "by_risk": dict(Counter(a["risk"] for a in alerts)),
        "high": sum(a["riskcode"] == "3" for a in alerts),
    }


def update_summary(key: str, value: dict) -> None:
    f = OUT / "summary.json"
    s = json.loads(f.read_text()) if f.exists() else {}
    s[key] = value
    f.write_text(json.dumps(s, ensure_ascii=False, indent=2))


def baseline() -> None:
    results = {}
    for name, target in {
        "baseline": "http://host.docker.internal:8000/api/hotels",
        "baseline_docs": "http://host.docker.internal:8000/docs",
    }.items():
        rc = docker_scan("zap-baseline.py", target, name, ["-a", "-j", "-m", "2"])
        results[name] = {"target": target, "exit_code": rc, **summarize(name)}
    update_summary("zap_baseline", results)
    print(json.dumps({k: {"by_risk": v.get("by_risk"), "high": v.get("high")} for k, v in results.items()}, indent=1))


def api_scan() -> None:
    env = {
        **os.environ,
        "DATABASE_URL": "postgresql+psycopg://qonaq:qonaq_local_dev@127.0.0.1:5442/qonaqhub_test",
        "CORS_ORIGINS": "http://localhost:5173",
    }
    RUN.mkdir(exist_ok=True)
    log = (RUN / "zap_backend.log").open("w")
    srv = subprocess.Popen(
        [
            str(ROOT / ".venv/bin/uvicorn"),
            "app.main:app",
            "--port",
            "8003",
            "--host",
            "127.0.0.1",  # Docker Desktop forwards host.docker.internal to host loopback
            "--app-dir",
            "backend",
        ],
        cwd=ROOT,
        env=env,
        stdout=log,
        stderr=log,
        start_new_session=True,
    )
    (RUN / "zap_backend.pid").write_text(str(srv.pid))
    try:
        for _ in range(40):
            try:
                urllib.request.urlopen("http://127.0.0.1:8003/api/health", timeout=2)
                break
            except OSError:
                time.sleep(0.5)
        rc = docker_scan(
            "zap-api-scan.py", "http://host.docker.internal:8003/openapi.json", "api", ["-f", "openapi", "-a"]
        )
        update_summary(
            "zap_api",
            {
                "target": "http://host.docker.internal:8003 (separate backend on qonaqhub_test)",
                "exit_code": rc,
                **summarize("api"),
            },
        )
        print(json.dumps(summarize("api").get("by_risk"), indent=1))
    finally:
        os.killpg(srv.pid, signal.SIGTERM)
        (RUN / "zap_backend.pid").unlink(missing_ok=True)


def zap_api(path: str) -> dict:
    with urllib.request.urlopen(f"{PROXY}{path}", timeout=10) as r:
        return json.loads(r.read())


def proxy_up() -> None:
    subprocess.run(["docker", "compose", "--profile", "security", "up", "-d", "zap"], cwd=ROOT, check=True)
    for _ in range(90):
        try:
            print("ZAP", zap_api("/JSON/core/view/version/")["version"], "is listening on", PROXY)
            return
        except OSError:
            time.sleep(2)
    sys.exit("ZAP did not start in 180 s")


def proxy_check() -> None:
    """Send real requests THROUGH the Docker proxy and read them back from ZAP History (evidence)."""
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({"http": PROXY}))
    sent = []
    for path in [
        "/api/health",
        "/api/cities",
        "/api/hotels?city=almaty&sort=rating",
        "/api/hotels/1",
        "/api/offers",
        "/api/admin/stats",
    ]:
        url = f"http://host.docker.internal:8000{path}"
        try:
            r = opener.open(url, timeout=10)
            sent.append({"url": url, "status": r.status})
        except urllib.error.HTTPError as e:
            sent.append({"url": url, "status": e.code})
    time.sleep(3)
    msgs = zap_api("/JSON/core/view/messages/?baseurl=http://host.docker.internal:8000")["messages"]
    sites = zap_api("/JSON/core/view/sites/")["sites"]
    alerts = zap_api("/JSON/alert/view/alerts/?baseurl=http://host.docker.internal:8000")["alerts"]
    history = [
        {
            "id": m["id"],
            "request_line": m["requestHeader"].split("\r\n")[0],
            "status_line": m["responseHeader"].split("\r\n")[0],
            "rtt_ms": m.get("rtt"),
        }
        for m in msgs
    ]
    res = {
        "executed_at": datetime.now().isoformat(timespec="seconds"),
        "proxy": PROXY,
        "zap_version": zap_api("/JSON/core/view/version/")["version"],
        "requests_sent_via_proxy": sent,
        "zap_history": history,
        "zap_sites": sites,
        "zap_passive_alerts": sorted({(a["risk"], a["alert"]) for a in alerts}),
    }
    (OUT / "zap_proxy_check.json").write_text(json.dumps(res, ensure_ascii=False, indent=2))
    print(json.dumps({"sent": len(sent), "in_history": len(history), "sites": sites}, indent=1))


def proxy_down() -> None:
    subprocess.run(["docker", "compose", "--profile", "security", "stop", "zap"], cwd=ROOT, check=False)


if __name__ == "__main__":
    STOP.unlink(missing_ok=True)
    mode = sys.argv[1] if len(sys.argv) > 1 else "baseline"
    {"baseline": baseline, "api": api_scan, "proxy-up": proxy_up, "proxy-check": proxy_check, "proxy-down": proxy_down}[
        mode
    ]()
