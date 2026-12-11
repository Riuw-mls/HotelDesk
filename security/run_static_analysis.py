#!/usr/bin/env python3
"""Practice 8 / 12 / 19 — run Ruff, Pylint, mypy, Bandit and pip-audit; store raw output and a summary.

    python security/run_static_analysis.py --label before   # first pass, before fixing
    python security/run_static_analysis.py --label after    # second pass, after fixing

reports/static/<label>_*.{json,txt} hold raw tool output; reports/static/summary.json keeps both passes.
Bandit + pip-audit results are also copied to reports/security/ (SAST / SCA evidence).
"""

from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import time
from collections import Counter
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BIN = ROOT / ".venv" / "bin"
OUT = ROOT / "reports" / "static"
SEC = ROOT / "reports" / "security"
TARGETS = [
    "backend",
    "seed_data",
    "tests",
    "performance",
    "postman",
    "security",
    "qa_center/server",
    "RUN_ALL_TESTS.py",
]


def sh(cmd: list[str]) -> tuple[int, str, float]:
    t = time.perf_counter()
    p = subprocess.run(check=False, args=cmd, cwd=ROOT, capture_output=True, text=True)
    return p.returncode, p.stdout + p.stderr, round(time.perf_counter() - t, 2)


def ruff(label: str) -> dict:
    _code, out, sec = sh([str(BIN / "ruff"), "check", *TARGETS, "--output-format=json", "--exit-zero"])
    items = json.loads(out[out.index("[") :]) if "[" in out else []
    (OUT / f"{label}_ruff.json").write_text(json.dumps(items, indent=1))
    by_rule = Counter(i["code"] for i in items)
    return {
        "issues": len(items),
        "by_rule": dict(by_rule.most_common()),
        "fixable": sum(1 for i in items if i.get("fix")),
        "seconds": sec,
        "top": [
            {
                "rule": i["code"],
                "file": Path(i["filename"]).relative_to(ROOT).as_posix(),
                "line": i["location"]["row"],
                "message": i["message"],
            }
            for i in items[:60]
        ],
    }


def pylint(label: str) -> dict:
    _code, out, sec = sh([str(BIN / "pylint"), "backend/app", "--output-format=json2", "--exit-zero"])
    data = json.loads(out[out.index("{") :])
    (OUT / f"{label}_pylint.json").write_text(json.dumps(data, indent=1, ensure_ascii=False))
    msgs = data.get("messages", [])
    return {
        "issues": len(msgs),
        "score": data.get("statistics", {}).get("score"),
        "by_type": dict(Counter(m["type"] for m in msgs)),
        "by_symbol": dict(Counter(m["symbol"] for m in msgs).most_common(20)),
        "seconds": sec,
        "top": [
            {"rule": m["symbol"], "file": m["path"], "line": m["line"], "message": m["message"]} for m in msgs[:40]
        ],
    }


def mypy(label: str) -> dict:
    code, out, sec = sh([str(BIN / "mypy"), "--no-color-output", "--no-error-summary"])
    (OUT / f"{label}_mypy.txt").write_text(out)
    errs = [ln for ln in out.splitlines() if ": error:" in ln]
    codes = Counter(m.group(1) for ln in errs if (m := re.search(r"\[([a-z\-]+)\]$", ln)))
    return {
        "errors": len(errs),
        "by_code": dict(codes.most_common()),
        "exit_code": code,
        "seconds": sec,
        "top": errs[:40],
    }


def bandit(label: str) -> dict:
    _code, out, sec = sh([str(BIN / "bandit"), "-r", "backend", "seed_data", "-f", "json", "-q"])
    data = json.loads(out[out.index("{") :])
    (OUT / f"{label}_bandit.json").write_text(json.dumps(data, indent=1))
    SEC.mkdir(parents=True, exist_ok=True)
    shutil.copy(OUT / f"{label}_bandit.json", SEC / "bandit.json")
    sh([str(BIN / "bandit"), "-r", "backend", "seed_data", "-f", "html", "-o", str(SEC / "bandit.html"), "-q"])
    res = data.get("results", [])
    return {
        "issues": len(res),
        "by_severity": dict(Counter(r["issue_severity"] for r in res)),
        "loc": data.get("metrics", {}).get("_totals", {}).get("loc"),
        "nosec": data.get("metrics", {}).get("_totals", {}).get("nosec"),
        "seconds": sec,
        "top": [
            {
                "rule": r["test_id"],
                "severity": r["issue_severity"],
                "file": r["filename"],
                "line": r["line_number"],
                "message": r["issue_text"],
            }
            for r in res[:40]
        ],
    }


def pip_audit() -> dict:
    code, out, sec = sh([str(BIN / "pip-audit"), "-r", "requirements.txt", "-f", "json", "--progress-spinner", "off"])
    try:
        data, _ = json.JSONDecoder().raw_decode(out[out.index("{") :])
    except ValueError:
        return {"status": "Not Run", "reason": out[-600:], "seconds": sec}
    SEC.mkdir(parents=True, exist_ok=True)
    (SEC / "pip_audit.json").write_text(json.dumps(data, indent=1))
    vulns = [
        {"package": d["name"], "version": d["version"], **v}
        for d in data.get("dependencies", [])
        for v in d.get("vulns", [])
    ]
    return {
        "packages": len(data.get("dependencies", [])),
        "vulnerabilities": len(vulns),
        "items": vulns,
        "exit_code": code,
        "seconds": sec,
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--label", default="after", choices=["before", "after"])
    ap.add_argument("--no-audit", action="store_true", help="skip pip-audit (needs network)")
    a = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    res = {
        "executed_at": datetime.now().isoformat(timespec="seconds"),
        "ruff": ruff(a.label),
        "pylint": pylint(a.label),
        "mypy": mypy(a.label),
        "bandit": bandit(a.label),
    }
    if not a.no_audit:
        res["pip_audit"] = pip_audit()
    summary_f = OUT / "summary.json"
    summary = json.loads(summary_f.read_text()) if summary_f.exists() else {}
    summary[a.label] = res
    summary_f.write_text(json.dumps(summary, ensure_ascii=False, indent=2))
    print(
        json.dumps(
            {
                k: {kk: vv for kk, vv in v.items() if kk not in ("top", "items")} if isinstance(v, dict) else v
                for k, v in res.items()
            },
            ensure_ascii=False,
            indent=1,
        )
    )


if __name__ == "__main__":
    main()
