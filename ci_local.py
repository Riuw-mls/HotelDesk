#!/usr/bin/env python3
"""Local execution of the CI/CD pipeline stages from .github/workflows/ci.yml (Practice 14).

GitHub Actions needs the user's GitHub authorisation, so the same stages are executed locally and the real
results are stored in reports/ci/. Each stage starts only if the previous one passed (fail fast, like `needs:`).

    python ci_local.py                 # run the pipeline on the current commit
    python ci_local.py --ui            # + Playwright Chromium stage
    python ci_local.py --demo          # failed pipeline (branch ci/failing-demo) → fix → successful pipeline
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
import time
import urllib.request
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent
BIN = ROOT / ".venv" / "bin"
OUT = ROOT / "reports" / "ci"
COVERAGE_MIN = 80
TRAILER = "\n\nCo-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>"


def git(*a: str) -> str:
    return subprocess.run(["git", *a], cwd=ROOT, check=True, capture_output=True, text=True).stdout.strip()


def step(cmd: list[str] | str, cwd: Path = ROOT, shell: bool = False) -> tuple[int, str]:
    p = subprocess.run(check=False, args=cmd, cwd=cwd, capture_output=True, text=True, shell=shell)
    return p.returncode, (p.stdout + p.stderr)[-6000:]


def stage_build() -> list:
    return [
        ("compileall", *step([str(BIN / "python"), "-m", "compileall", "-q", "backend", "seed_data"])),
        ("frontend tsc + vite build", *step(["npm", "run", "build"], cwd=ROOT / "frontend")),
    ]


def stage_static() -> list:
    return [
        ("ruff check", *step([str(BIN / "ruff"), "check", "backend", "seed_data", "tests", "performance"])),
        ("mypy --strict", *step([str(BIN / "mypy")])),
        ("pylint --fail-under=9.0", *step([str(BIN / "pylint"), "backend/app", "--fail-under=9.0"])),
    ]


def stage_tests(tag: str) -> list:
    junit = OUT / "junit"
    junit.mkdir(parents=True, exist_ok=True)
    res = []
    for name, path in [
        ("unit", "tests/unit"),
        ("integration", "tests/integration"),
        ("api", "tests/api"),
        ("system+acceptance+regression", "tests/system tests/acceptance tests/regression"),
    ]:
        code, out = step(
            [
                str(BIN / "python"),
                "-m",
                "pytest",
                "-q",
                "-p",
                "no:cacheprovider",
                *path.split(),
                f"--junitxml={junit / (tag + '_' + name.split('+')[0] + '.xml')}",
            ]
        )
        res.append((f"pytest {name}", code, out))
        if code:
            return res
    code, out = step(
        [
            str(BIN / "python"),
            "-m",
            "pytest",
            "-q",
            "-p",
            "no:cacheprovider",
            "tests",
            "--cov=backend/app",
            "--cov-branch",
            f"--cov-report=json:{OUT / (tag + '_coverage.json')}",
            f"--cov-fail-under={COVERAGE_MIN}",
        ]
    )
    res.append((f"coverage gate ≥ {COVERAGE_MIN}%", code, out))
    return res


def stage_ui() -> list:
    return [
        (
            "playwright chromium",
            *step(["npx", "playwright", "test", "--project=chromium", "--reporter=line"], cwd=ROOT / "tests" / "ui"),
        )
    ]


def stage_security() -> list:
    return [
        ("bandit -ll (no medium/high)", *step([str(BIN / "bandit"), "-r", "backend", "-ll", "-q"])),
        (
            "pip-audit requirements.txt",
            *step([str(BIN / "pip-audit"), "-r", "requirements.txt", "--progress-spinner", "off"]),
        ),
    ]


def stage_docker(tag: str) -> list:
    code, out = step(["docker", "build", "-q", "-t", f"qonaqhub-backend:{tag}", "."])
    return [("docker build", code, out)]


def stage_deploy() -> list:
    code, out = step(["docker", "compose", "--profile", "full", "up", "-d", "--build", "backend"])
    if code:
        return [("compose up backend (test env :8001)", code, out)]
    ok, body = 1, ""
    for _ in range(40):
        try:
            body = urllib.request.urlopen("http://127.0.0.1:8001/api/health", timeout=2).read().decode()
            ok = 0
            break
        except OSError:
            time.sleep(2)
    step(["docker", "compose", "--profile", "full", "stop", "backend"])
    return [("compose up backend (test env :8001)", code, out), ("smoke GET /api/health", ok, body)]


def run_pipeline(tag: str, ui: bool) -> dict:
    stages = [("Build", stage_build), ("Static Analysis", stage_static), ("Testing", lambda: stage_tests(tag))]
    if ui:
        stages.append(("UI Testing", stage_ui))
    stages += [
        ("Security", stage_security),
        ("Quality Gate", lambda: []),
        ("Docker Build", lambda: stage_docker(tag)),
        ("Deploy (test env)", stage_deploy),
    ]
    started = datetime.now()
    record: dict = {
        "tag": tag,
        "branch": git("rev-parse", "--abbrev-ref", "HEAD"),
        "commit": git("rev-parse", "--short", "HEAD"),
        "commit_message": git("log", "-1", "--format=%s"),
        "started_at": started.isoformat(timespec="seconds"),
        "stages": [],
    }
    failed = False
    for name, fn in stages:
        if failed:
            record["stages"].append({"stage": name, "status": "skipped", "seconds": 0, "steps": []})
            continue
        t = time.perf_counter()
        steps = fn()
        if name == "Quality Gate":
            prev = [s for s in record["stages"] if s["status"] != "skipped"]
            gate_ok = all(s["status"] == "passed" for s in prev)
            steps = [
                (
                    "all previous stages green, coverage ≥ 80 %, no Medium/High SAST, no known CVE",
                    0 if gate_ok else 1,
                    "",
                )
            ]
        status = "passed" if all(c == 0 for _, c, _ in steps) else "failed"
        record["stages"].append(
            {
                "stage": name,
                "status": status,
                "seconds": round(time.perf_counter() - t, 1),
                "steps": [{"name": n, "exit_code": c, "log_tail": o[-1500:]} for n, c, o in steps],
            }
        )
        print(f"  [{status.upper():7s}] {name} ({record['stages'][-1]['seconds']} s)", flush=True)
        failed = status == "failed"
    record["result"] = "failed" if failed else "success"
    record["duration_seconds"] = round((datetime.now() - started).total_seconds(), 1)
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / f"pipeline_{tag}.json").write_text(json.dumps(record, ensure_ascii=False, indent=2))
    return record


def save_summary(runs: list[dict]) -> None:
    f = OUT / "summary.json"
    s = json.loads(f.read_text()) if f.exists() else {"runs": []}
    s["runs"] = [r for r in s["runs"] if r["tag"] not in {x["tag"] for x in runs}] + [
        {k: r[k] for k in ("tag", "branch", "commit", "commit_message", "started_at", "result", "duration_seconds")}
        | {"stages": [{k: st[k] for k in ("stage", "status", "seconds")} for st in r["stages"]]}
        for r in runs
    ]
    s["github_actions"] = {
        "status": "Requires Manual Action",
        "reason": "Pushing to GitHub needs the user's GitHub authorisation (no gh CLI / credentials on this machine).",
        "instructions": "documentation/GITHUB_SETUP_KK.md",
    }
    f.write_text(json.dumps(s, ensure_ascii=False, indent=2))


def demo(ui: bool) -> None:
    if git("status", "--porcelain", "--untracked-files=no"):
        sys.exit("Commit your changes first.")
    base = git("rev-parse", "--abbrev-ref", "HEAD")
    br = "ci/failing-demo"
    if git("branch", "--list", br):
        git("branch", "-D", br)
    git("checkout", "-b", br)
    target = ROOT / "backend/app/services/pricing.py"
    src = target.read_text()
    try:
        target.write_text(src.replace("LONG_STAY_14_PERCENT = 10", "LONG_STAY_14_PERCENT = 15", 1))
        if target.read_text() == src:
            sys.exit("demo defect pattern not found")
        git("commit", "-am", "CI demo: wrong long-stay discount (10% -> 15%)" + TRAILER)
        print("Pipeline #1 (expected to FAIL):")
        r1 = run_pipeline("1_failing", ui)
        target.write_text(src)
        git("commit", "-am", "CI demo: fix long-stay discount back to 10%" + TRAILER)
        print("Pipeline #2 (after the fix):")
        r2 = run_pipeline("2_fixed", ui)
        save_summary([r1, r2])
    finally:
        git("checkout", "--", str(target.relative_to(ROOT)))
        git("checkout", base)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--demo", action="store_true")
    ap.add_argument("--ui", action="store_true")
    a = ap.parse_args()
    if a.demo:
        demo(a.ui)
    else:
        save_summary([run_pipeline("current", a.ui)])
