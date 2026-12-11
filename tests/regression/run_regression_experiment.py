#!/usr/bin/env python3
"""Practice 13 — controlled regression experiment (real runs, real numbers).

Steps (all results are produced by actually running pytest):
  1. Baseline on main: smoke → sanity → regression (priority order p1 → p2 → p3).
  2. Flaky detection: the complete suite is executed N times (default 5) without code changes.
  3. Branch regression/max-nights-20: MAX_NIGHTS 30 → 20 is committed (controlled defect, working project untouched).
  4. Test Impact Analysis selects the tests that import the changed module; smoke / sanity / regression are executed.
  5. Fix commit (MAX_NIGHTS back to 30) → Retesting (only failed tests) → Retest-All (complete suite).
  6. Back to main. Results: reports/regression/summary.json, flaky_detection.json, junit/*.xml.
"""

from __future__ import annotations

import json
import re
import subprocess
import sys
import time
import xml.etree.ElementTree as ET
from collections import defaultdict
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "reports" / "regression"
JUNIT = OUT / "junit"
PY = str(ROOT / ".venv" / "bin" / "python")
BRANCH = "regression/max-nights-20"
PRICING = "backend/app/services/pricing.py"
TRAILER = "\n\nCo-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>"


def git(*args: str) -> str:
    return subprocess.run(["git", *args], cwd=ROOT, check=True, capture_output=True, text=True).stdout.strip()


def pytest(tag: str, *args: str) -> dict:
    xml = JUNIT / f"{tag}.xml"
    t = time.perf_counter()
    p = subprocess.run(
        check=False,
        args=[PY, "-m", "pytest", "-q", "-p", "no:cacheprovider", f"--junitxml={xml}", *args],
        cwd=ROOT,
        capture_output=True,
        text=True,
    )
    wall = round(time.perf_counter() - t, 2)
    cases = []
    for tc in ET.parse(xml).getroot().iter("testcase"):
        outcome = (
            "failed"
            if tc.find("failure") is not None or tc.find("error") is not None
            else ("skipped" if tc.find("skipped") is not None else "passed")
        )
        fail = tc.find("failure") if tc.find("failure") is not None else tc.find("error")
        cases.append(
            {
                "id": f"{tc.get('classname')}::{tc.get('name')}",
                "outcome": outcome,
                "time": float(tc.get("time", 0)),
                "message": (fail.get("message") or "")[:300] if fail is not None else "",
            }
        )
    res = {
        "tag": tag,
        "args": list(args),
        "exit_code": p.returncode,
        "wall_seconds": wall,
        "total": len(cases),
        "passed": sum(c["outcome"] == "passed" for c in cases),
        "failed": sum(c["outcome"] == "failed" for c in cases),
        "skipped": sum(c["outcome"] == "skipped" for c in cases),
        "failed_tests": [c for c in cases if c["outcome"] == "failed"],
    }
    print(
        f"  {tag:28s} total={res['total']:4d} passed={res['passed']:4d} failed={res['failed']:3d}  {wall:6.2f}s",
        flush=True,
    )
    res["_cases"] = cases
    return res


def strip(r: dict) -> dict:
    return {k: v for k, v in r.items() if k != "_cases"}


def suite_by_priority(tag: str) -> list[dict]:
    return [
        pytest(f"{tag}_{m}", "-m", m)
        for m in ("smoke", "sanity", "regression and p1", "regression and p2", "regression and p3")
    ]


def impacted_tests(changed: str) -> list[str]:
    module = Path(changed).stem
    hits = []
    for f in (ROOT / "tests").rglob("test_*.py"):
        txt = f.read_text(encoding="utf-8")
        if re.search(rf"\b{module}\b|services import|/api/bookings", txt):
            hits.append(f.relative_to(ROOT).as_posix())
    return sorted(hits)


def main() -> int:
    runs = int(sys.argv[1]) if len(sys.argv) > 1 else 5
    if git("status", "--porcelain", "--untracked-files=no"):
        sys.exit("Working tree has uncommitted changes — commit them first (the experiment switches branches).")
    start_branch = git("rev-parse", "--abbrev-ref", "HEAD")
    JUNIT.mkdir(parents=True, exist_ok=True)
    summary: dict = {
        "executed_at": datetime.now().isoformat(timespec="seconds"),
        "base_branch": start_branch,
        "base_commit": git("rev-parse", "--short", "HEAD"),
        "defect_branch": BRANCH,
    }

    print("1) Baseline on", start_branch)
    summary["baseline"] = [strip(r) for r in suite_by_priority("baseline")]

    print(f"2) Flaky detection: complete suite × {runs}")
    history: dict[str, list[str]] = defaultdict(list)
    times: dict[str, list[float]] = defaultdict(list)
    flaky_runs = []
    for i in range(1, runs + 1):
        r = pytest(f"full_run_{i}", "tests")
        flaky_runs.append(strip(r))
        for c in r["_cases"]:
            history[c["id"]].append(c["outcome"])
            times[c["id"]].append(c["time"])
    flaky = [{"test": t, "outcomes": o} for t, o in history.items() if len(set(o) - {"skipped"}) > 1]
    slowest = sorted(((sum(v) / len(v), k) for k, v in times.items()), reverse=True)[:15]
    flaky_doc = {
        "executed_at": summary["executed_at"],
        "runs": runs,
        "tests_observed": len(history),
        "flaky_tests": flaky,
        "per_run": [{k: r[k] for k in ("tag", "total", "passed", "failed", "wall_seconds")} for r in flaky_runs],
        "slowest_tests_avg_seconds": [{"test": k, "avg_s": round(v, 3)} for v, k in slowest],
        "conclusion": "No flaky tests were observed in these runs."
        if not flaky
        else f"{len(flaky)} flaky test(s) observed.",
    }
    (OUT / "flaky_detection.json").write_text(json.dumps(flaky_doc, ensure_ascii=False, indent=2))

    print("3) Controlled defect on branch", BRANCH)
    if BRANCH in git("branch", "--list", BRANCH):
        git("branch", "-D", BRANCH)
    git("checkout", "-b", BRANCH)
    try:
        src = (ROOT / PRICING).read_text()
        (ROOT / PRICING).write_text(src.replace("MAX_NIGHTS = 30", "MAX_NIGHTS = 20", 1))
        git("commit", "-am", "Introduce controlled regression: MAX_NIGHTS 30 -> 20 (Practice 13)" + TRAILER)
        summary["defect_commit"] = git("rev-parse", "--short", "HEAD")
        summary["defect_diff"] = git("show", "--stat", "--format=%h %s", "HEAD")
        impacted = impacted_tests(PRICING)
        summary["test_impact_analysis"] = {"changed_file": PRICING, "selected_test_files": impacted}

        print("4) Smoke / Sanity / Regression on the defective build")
        defect = suite_by_priority("defect")
        summary["with_defect"] = [strip(r) for r in defect]
        tia = pytest("defect_impacted_selection", *impacted)
        summary["with_defect_selected_by_tia"] = strip(tia)
        full_defect = pytest("defect_full_suite", "tests")
        summary["with_defect_full_suite"] = strip(full_defect)
        failed_ids = sorted({c["id"] for c in full_defect["_cases"] if c["outcome"] == "failed"})

        print("5) Fix → Retesting → Retest-All")
        (ROOT / PRICING).write_text(src)
        git("commit", "-am", "Fix regression: restore MAX_NIGHTS = 30 (Practice 13)" + TRAILER)
        summary["fix_commit"] = git("rev-parse", "--short", "HEAD")
        nodeids = []
        for cid in failed_ids:
            cls, name = cid.split("::")
            parts = cls.split(".")
            mod = next(i for i in range(len(parts), 0, -1) if (ROOT / ("/".join(parts[:i]) + ".py")).exists())
            nodeids.append("::".join(["/".join(parts[:mod]) + ".py", *parts[mod:], name]))
        summary["retesting"] = strip(pytest("retest_failed_only", *nodeids)) if nodeids else {"note": "nothing failed"}
        summary["after_fix"] = [strip(r) for r in suite_by_priority("fixed")]
        summary["retest_all"] = strip(pytest("retest_all", "tests"))
    finally:
        git("checkout", "--", PRICING)
        git("checkout", start_branch)
    (OUT / "summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2))
    print("written", OUT / "summary.json")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
