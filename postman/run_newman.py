#!/usr/bin/env python3
"""Run the Postman collections with Newman (Collection Runner, CLI) — Practice 9 and 15.

Only the local QonaqHub backend is targeted. Results are written to reports/postman/:
  api.json/api.xml, chain.json/chain.xml, failure.json/failure.xml (expected to fail: lecture 9 task 4),
  chain_final_collection.json (variables after the run) and summary.json.
After the chain the PostgreSQL integrity check (verify_db_integrity.py) is executed.
"""

from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "reports" / "postman"
RUNS = {
    "api": "QonaqHub_API.postman_collection.json",
    "chain": "QonaqHub_Integration_Chain.postman_collection.json",
    "failure": "QonaqHub_L9_Failure_Analysis.postman_collection.json",
}


def newman_cmd() -> list[str]:
    local = ROOT / "postman" / "node_modules" / ".bin" / "newman"
    if local.exists():
        return [str(local)]
    if shutil.which("newman"):
        return ["newman"]
    return ["npx", "--yes", "newman@6"]


def run(name: str, base_url: str) -> dict:
    coll = ROOT / "postman" / RUNS[name]
    cmd = [
        *newman_cmd(),
        "run",
        str(coll),
        "-e",
        str(ROOT / "postman" / "QonaqHub_Local.postman_environment.json"),
        "--env-var",
        f"baseUrl={base_url}",
        "--reporters",
        "cli,json,junit,htmlextra",
        "--reporter-htmlextra-export",
        str(OUT / f"{name}.html"),
        "--reporter-json-export",
        str(OUT / f"{name}.json"),
        "--reporter-junit-export",
        str(OUT / f"{name}.xml"),
        "--timeout-request",
        "10000",
        "--color",
        "off",
    ]
    if name == "chain":
        cmd += ["--export-collection", str(OUT / "chain_final_collection.json")]
    print("$", " ".join(cmd[-14:]), flush=True)
    proc = subprocess.run(check=False, args=cmd, cwd=ROOT, capture_output=True, text=True)
    (OUT / f"{name}_cli.txt").write_text(proc.stdout + proc.stderr)
    print(proc.stdout[-3500:])
    data = json.loads((OUT / f"{name}.json").read_text())["run"]
    st = data["stats"]
    failures = [
        {"request": f["source"].get("name"), "test": f["error"].get("test"), "message": f["error"].get("message")}
        for f in data.get("failures", [])
    ]
    times = [e["response"]["responseTime"] for e in data.get("executions", []) if e.get("response")]
    return {
        "collection": RUNS[name],
        "exit_code": proc.returncode,
        "requests": st["requests"]["total"],
        "requests_failed": st["requests"]["failed"],
        "assertions": st["assertions"]["total"],
        "assertions_failed": st["assertions"]["failed"],
        "avg_response_ms": round(sum(times) / len(times), 1) if times else None,
        "duration_ms": data["timings"]["completed"] - data["timings"]["started"],
        "failures": failures,
    }


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--base-url", default="http://127.0.0.1:8000")
    ap.add_argument("only", nargs="*", help="api chain failure")
    args = ap.parse_args()
    if not args.base_url.startswith(("http://127.0.0.1", "http://localhost")):
        sys.exit("Only the local QonaqHub instance may be tested.")
    OUT.mkdir(parents=True, exist_ok=True)
    summary = {"executed_at": datetime.now().isoformat(timespec="seconds"), "base_url": args.base_url, "runs": {}}
    for name in args.only or list(RUNS):
        summary["runs"][name] = run(name, args.base_url)
    if "failure" in summary["runs"]:
        summary.update(
            failure_analysis_note="Collection 'failure' is EXPECTED to fail (lecture 9, task 4): wrong URL, wrong expectation, wrong type."
        )
    if "chain" in summary["runs"]:
        proc = subprocess.run(
            check=False,
            args=[sys.executable, str(ROOT / "postman" / "verify_db_integrity.py")],
            capture_output=True,
            text=True,
        )
        print(proc.stdout, proc.stderr)
        summary["db_integrity_exit_code"] = proc.returncode
    (OUT / "summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2))
    ok = all(r["assertions_failed"] == 0 for k, r in summary["runs"].items() if k != "failure")
    return 0 if ok and summary.get("db_integrity_exit_code", 0) == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
