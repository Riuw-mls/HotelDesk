#!/usr/bin/env python3
"""Run QonaqHub automated test suites and store REAL results in reports/.

Usage:
    python RUN_ALL_TESTS.py                 # all pytest suites + coverage
    python RUN_ALL_TESTS.py unit api        # selected suites
    python RUN_ALL_TESTS.py --marker smoke  # by marker (smoke/sanity/regression...)
Outputs:
    reports/pytest/<suite>.xml   JUnit XML
    reports/pytest/<suite>.html  pytest-html report
    reports/coverage/            HTML coverage + coverage.json
    reports/test_results.json    aggregated summary (read by QA Center)
    reports/history.jsonl        one line per run (trend charts)
"""

from __future__ import annotations

import json
import subprocess
import sys
import time
import xml.etree.ElementTree as ET
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PY = ROOT / ".venv" / "bin" / "python"
if not PY.exists():
    PY = ROOT / ".venv" / "Scripts" / "python.exe"
REPORTS = ROOT / "reports"
SUITES = ["unit", "integration", "system", "acceptance", "api", "security", "regression"]


def parse_junit(path: Path) -> dict[str, float | int]:
    root = ET.parse(path).getroot()
    suite = root if root.tag == "testsuite" else root.find("testsuite")
    if suite is None:
        raise ValueError(f"no <testsuite> in {path}")
    tests, failures = int(suite.get("tests", 0)), int(suite.get("failures", 0))
    errors, skipped = int(suite.get("errors", 0)), int(suite.get("skipped", 0))
    return {
        "total": tests,
        "passed": tests - failures - errors - skipped,
        "failed": failures + errors,
        "skipped": skipped,
        "time_s": round(float(suite.get("time", 0)), 2),
    }


def run(name: str, args: list[str], coverage: bool) -> dict[str, float | int]:
    out = REPORTS / "pytest"
    out.mkdir(parents=True, exist_ok=True)
    cmd = [
        str(PY),
        "-m",
        "pytest",
        *args,
        f"--junitxml={out / name}.xml",
        f"--html={out / name}.html",
        "--self-contained-html",
        "-q",
        "--timeout=300",
    ]
    if coverage:
        cmd += [
            "--cov=backend/app",
            "--cov-branch",
            f"--cov-report=html:{REPORTS / 'coverage' / 'html'}",
            f"--cov-report=json:{REPORTS / 'coverage' / 'coverage.json'}",
            f"--cov-report=xml:{REPORTS / 'coverage' / 'coverage.xml'}",
            "--cov-report=term",
        ]
    print("$", " ".join(cmd), flush=True)
    code = subprocess.call(cmd, cwd=ROOT)
    result = parse_junit(out / f"{name}.xml")
    result["exit_code"] = code
    return result


def main() -> int:
    argv = sys.argv[1:]
    results: dict[str, dict[str, float | int]] = {}
    started = time.time()
    if "--marker" in argv:
        marker = argv[argv.index("--marker") + 1]
        results[marker] = run(marker, ["-m", marker, "tests"], coverage=False)
    else:
        chosen = [s for s in argv if s in SUITES] or SUITES
        for suite in chosen:
            results[suite] = run(suite, [f"tests/{suite}"], coverage=False)
        if chosen == SUITES:
            results["all_with_coverage"] = run("all", ["tests"], coverage=True)
    summary = {
        "generated_at": datetime.now().isoformat(timespec="seconds"),
        "duration_s": round(time.time() - started, 1),
        "python": sys.version.split()[0],
        "suites": results,
    }
    cov_file = REPORTS / "coverage" / "coverage.json"
    if "all_with_coverage" in results and cov_file.exists():
        cov = json.loads(cov_file.read_text())
        summary["coverage_percent"] = round(cov["totals"]["percent_covered"], 2)
        summary["coverage_by_file"] = {
            k.replace("backend/", ""): round(v["summary"]["percent_covered"], 1) for k, v in cov["files"].items()
        }
    target = REPORTS / (
        "test_results.json" if "--marker" not in argv else f"marker_{argv[argv.index('--marker') + 1]}.json"
    )
    if target.name == "test_results.json" and target.exists() and len(results) < len(SUITES):
        prev = json.loads(target.read_text())
        prev["suites"].update(results)
        prev["generated_at"] = summary["generated_at"]
        summary = prev
    target.write_text(json.dumps(summary, indent=2, ensure_ascii=False))
    with (REPORTS / "history.jsonl").open("a") as fh:
        fh.write(json.dumps({"at": summary["generated_at"], "suites": results}) + "\n")
    failed = sum(int(r["failed"]) for r in results.values())
    print(json.dumps({k: v for k, v in summary.items() if k != "coverage_by_file"}, indent=2, ensure_ascii=False))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
