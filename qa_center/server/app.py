"""QonaqHub QA Center API (port 8100).

* Reads ONLY real result files from reports/ — nothing is invented. Missing file -> "Not Run".
* Source viewer: read-only, whitelisted folders/extensions, path traversal is blocked.
* Test runner: a fixed whitelist of predefined commands (no arbitrary shell), one job at a time,
  heavy jobs (load / active security) need explicit confirmation, every job can be stopped.
"""

from __future__ import annotations

import json
import os
import signal
import subprocess
import sys
import threading
import time
import uuid
import xml.etree.ElementTree as ET
from datetime import datetime
from pathlib import Path
from typing import Any

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

ROOT = Path(__file__).resolve().parents[2]
REPORTS = ROOT / "reports"
PY = str(ROOT / ".venv" / "bin" / "python")
sys.path.insert(0, str(ROOT / "qa_center"))
from content.tasks_kk import TASKS

app = FastAPI(title="QonaqHub QA Center API", version="1.0.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5174", "http://127.0.0.1:5174"],
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type"],
)
app.mount("/reports", StaticFiles(directory=REPORTS, html=True, check_dir=False), name="reports")
app.mount("/screenshots", StaticFiles(directory=ROOT / "screenshots", check_dir=False), name="screenshots")
app.mount("/documentation", StaticFiles(directory=ROOT / "documentation", check_dir=False), name="documentation")
app.mount("/postman", StaticFiles(directory=ROOT / "postman", check_dir=False), name="postman")

ALLOWED_DIRS = (
    "backend",
    "tests",
    "performance",
    "postman",
    "debugging",
    "security",
    "migrations",
    "seed_data",
    ".github",
    "qa_center/server",
    "qa_center/content",
    "frontend/src",
    "monitoring",
    "database",
    "documentation",
)
ALLOWED_FILES = (
    "docker-compose.yml",
    "Dockerfile",
    "RUN_ALL_TESTS.py",
    "pyproject.toml",
    "requirements.txt",
    "requirements-dev.txt",
    "alembic.ini",
    "README.md",
    "QUICK_START.md",
    "START_MAC.command",
    "STOP_MAC.command",
    "START_WINDOWS.bat",
    "ci_local.py",
)
ALLOWED_EXT = {
    ".py",
    ".ts",
    ".tsx",
    ".js",
    ".json",
    ".yml",
    ".yaml",
    ".md",
    ".jmx",
    ".ini",
    ".toml",
    ".txt",
    ".sql",
    ".css",
    ".tsv",
    ".command",
    ".bat",
    ".mako",
    ".csv",
}

# ---- predefined commands: id -> (label, argv, heavy, timeout seconds) ------------------------------
COMMANDS: dict[str, dict[str, Any]] = {
    "unit": {
        "label": "Unit тесттер (pytest)",
        "argv": [PY, "RUN_ALL_TESTS.py", "unit"],
        "heavy": False,
        "timeout": 300,
    },
    "integration": {
        "label": "Integration тесттер",
        "argv": [PY, "RUN_ALL_TESTS.py", "integration"],
        "heavy": False,
        "timeout": 300,
    },
    "system": {
        "label": "System + Acceptance",
        "argv": [PY, "RUN_ALL_TESTS.py", "system", "acceptance"],
        "heavy": False,
        "timeout": 300,
    },
    "api": {"label": "API тесттер (pytest)", "argv": [PY, "RUN_ALL_TESTS.py", "api"], "heavy": False, "timeout": 300},
    "security_tests": {
        "label": "Security pytest (OWASP)",
        "argv": [PY, "RUN_ALL_TESTS.py", "security"],
        "heavy": False,
        "timeout": 300,
    },
    "regression": {
        "label": "Regression suite",
        "argv": [PY, "RUN_ALL_TESTS.py", "regression"],
        "heavy": False,
        "timeout": 300,
    },
    "smoke": {
        "label": "Smoke (marker)",
        "argv": [PY, "RUN_ALL_TESTS.py", "--marker", "smoke"],
        "heavy": False,
        "timeout": 300,
    },
    "all": {"label": "Барлық pytest + coverage", "argv": [PY, "RUN_ALL_TESTS.py"], "heavy": False, "timeout": 900},
    "blackbox": {
        "label": "Black-box/White-box",
        "argv": [PY, "-m", "pytest", "tests/unit/test_blackbox.py", "tests/unit/test_whitebox.py", "-v"],
        "heavy": False,
        "timeout": 120,
    },
    "debugging": {
        "label": "Debugging демо (pdb, logging)",
        "argv": [PY, "debugging/run_debugging_demo.py"],
        "heavy": False,
        "timeout": 120,
    },
    "static": {
        "label": "Static analysis (Ruff, Pylint, mypy, Bandit)",
        "argv": [PY, "security/run_static_analysis.py"],
        "heavy": False,
        "timeout": 300,
    },
    "newman": {"label": "Postman / Newman", "argv": [PY, "postman/run_newman.py"], "heavy": False, "timeout": 300},
    "ui_chromium": {
        "label": "Playwright UI (Chromium)",
        "argv": ["npx", "playwright", "test", "--project=chromium"],
        "cwd": "tests/ui",
        "heavy": False,
        "timeout": 900,
    },
    "ci_local": {"label": "CI pipeline (локалды)", "argv": [PY, "ci_local.py"], "heavy": False, "timeout": 1800},
    "perf_quick": {
        "label": "k6 Load 10/50 VU (қысқа)",
        "argv": [PY, "performance/run_performance.py", "k6"],
        "heavy": True,
        "timeout": 900,
        "env": {"PERF_DURATION": "20"},
    },
    "perf_full": {
        "label": "Толық жүктеме жоспары (~25 мин)",
        "argv": [PY, "performance/run_performance.py", "all"],
        "heavy": True,
        "timeout": 3600,
    },
    "zap_baseline": {
        "label": "OWASP ZAP Baseline (Docker, локалды)",
        "argv": [PY, "security/run_zap.py", "baseline"],
        "heavy": True,
        "timeout": 1200,
    },
}


class Job:
    def __init__(self, cmd_id: str) -> None:
        self.id = uuid.uuid4().hex[:8]
        self.cmd_id = cmd_id
        self.started = datetime.now().isoformat(timespec="seconds")
        self.finished: str | None = None
        self.exit_code: int | None = None
        self.log: list[str] = []
        self.proc: subprocess.Popen[str] | None = None
        self.stopped = False


JOBS: dict[str, Job] = {}
_lock = threading.Lock()


def _running() -> Job | None:
    return next((j for j in JOBS.values() if j.exit_code is None), None)


def _worker(job: Job) -> None:
    spec = COMMANDS[job.cmd_id]
    cwd = ROOT / spec.get("cwd", ".")
    env = {**os.environ, **spec.get("env", {})}
    job.proc = subprocess.Popen(
        spec["argv"],
        cwd=cwd,
        env=env,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        bufsize=1,
        start_new_session=True,
    )
    deadline = time.time() + spec["timeout"]
    if job.proc.stdout is None:
        raise RuntimeError("process started without stdout pipe")
    for line in job.proc.stdout:
        job.log.append(line.rstrip())
        if len(job.log) > 4000:
            job.log = job.log[-3000:]
        if time.time() > deadline:
            job.log.append("!! timeout reached — stopping")
            _kill(job)
            break
    job.exit_code = job.proc.wait()
    job.finished = datetime.now().isoformat(timespec="seconds")
    with (REPORTS / "qa_center_runs.jsonl").open("a") as fh:
        fh.write(
            json.dumps(
                {
                    "job": job.id,
                    "command": job.cmd_id,
                    "started": job.started,
                    "finished": job.finished,
                    "exit_code": job.exit_code,
                    "stopped": job.stopped,
                }
            )
            + "\n"
        )


def _kill(job: Job) -> None:
    if job.proc and job.proc.poll() is None:
        job.stopped = True
        (ROOT / ".run").mkdir(exist_ok=True)
        (ROOT / ".run" / "perf.stop").touch()
        os.killpg(job.proc.pid, signal.SIGTERM)


class RunIn(BaseModel):
    confirm: bool = False


@app.get("/api/commands")
def commands() -> list[dict[str, Any]]:
    return [{"id": k, "label": v["label"], "heavy": v["heavy"], "timeout": v["timeout"]} for k, v in COMMANDS.items()]


@app.post("/api/run/{cmd_id}")
def run(cmd_id: str, body: RunIn) -> dict[str, str]:
    if cmd_id not in COMMANDS:
        raise HTTPException(404, "Unknown command (only predefined commands are allowed)")
    if COMMANDS[cmd_id]["heavy"] and not body.confirm:
        raise HTTPException(428, "This command generates load / active scanning. Confirmation required.")
    with _lock:
        if _running():
            raise HTTPException(409, "Another job is running. Stop it or wait.")
        (ROOT / ".run" / "perf.stop").unlink(missing_ok=True)
        job = Job(cmd_id)
        JOBS[job.id] = job
    threading.Thread(target=_worker, args=(job,), daemon=True).start()
    return {"job_id": job.id}


@app.get("/api/jobs/{job_id}")
def job_status(job_id: str, since: int = 0) -> dict[str, Any]:
    job = JOBS.get(job_id)
    if not job:
        raise HTTPException(404, "Job not found")
    return {
        "id": job.id,
        "command": job.cmd_id,
        "started": job.started,
        "finished": job.finished,
        "exit_code": job.exit_code,
        "stopped": job.stopped,
        "lines": job.log[since:],
        "next": len(job.log),
    }


@app.post("/api/jobs/{job_id}/stop")
def stop(job_id: str) -> dict[str, str]:
    job = JOBS.get(job_id)
    if not job:
        raise HTTPException(404, "Job not found")
    _kill(job)
    return {"status": "stopping"}


@app.get("/api/jobs")
def jobs() -> list[dict[str, Any]]:
    return [{"id": j.id, "command": j.cmd_id, "started": j.started, "exit_code": j.exit_code} for j in JOBS.values()]


# ---------------------------------------------------------------- source viewer -----
@app.get("/api/source")
def source(path: str) -> dict[str, Any]:
    target = (ROOT / path).resolve()
    rel = target.relative_to(ROOT).as_posix() if target.is_relative_to(ROOT) else ""
    allowed = rel in ALLOWED_FILES or any(rel.startswith(d + "/") for d in ALLOWED_DIRS)
    if (
        not rel
        or not allowed
        or (target.suffix not in ALLOWED_EXT and target.name not in ALLOWED_FILES)
        or ".env" in target.name
    ):
        raise HTTPException(403, "File is not in the allowed list")
    if not target.is_file():
        raise HTTPException(404, "File not found")
    text = target.read_text(encoding="utf-8", errors="replace")
    return {"path": rel, "lines": text.count("\n") + 1, "content": text[:300_000]}


@app.get("/api/tree")
def tree() -> list[str]:
    files = []
    for d in ALLOWED_DIRS:
        base = ROOT / d
        if base.exists():
            files += [
                p.relative_to(ROOT).as_posix()
                for p in base.rglob("*")
                if p.is_file()
                and p.suffix in ALLOWED_EXT
                and "node_modules" not in p.parts
                and "__pycache__" not in p.parts
                and "results" not in p.parts
            ]
    files += [f for f in ALLOWED_FILES if (ROOT / f).exists()]
    return sorted(files)


# --------------------------------------------------------------------- reports -----
def _json(path: Path) -> Any:
    try:
        return json.loads(path.read_text())
    except (OSError, json.JSONDecodeError):
        return None


def _junit(path: Path) -> dict[str, int] | None:
    if not path.exists():
        return None
    root = ET.parse(path).getroot()
    suites = [root] if root.tag == "testsuite" else list(root)
    t = sum(int(s.get("tests", 0)) for s in suites)
    f = sum(int(s.get("failures", 0)) + int(s.get("errors", 0)) for s in suites)
    sk = sum(int(s.get("skipped", 0)) for s in suites)
    return {"total": t, "passed": t - f - sk, "failed": f, "skipped": sk}


def _playwright() -> dict[str, Any] | None:
    data = _json(REPORTS / "playwright" / "results.json")
    if not data:
        return None
    stats = data.get("stats", {})
    by_project: dict[str, dict[str, int]] = {}

    def walk(suite: dict) -> None:
        for spec in suite.get("specs", []):
            for test in spec.get("tests", []):
                p = by_project.setdefault(test["projectName"], {"passed": 0, "failed": 0, "skipped": 0})
                st = test.get("status")
                p["passed" if st == "expected" else "skipped" if st == "skipped" else "failed"] += 1
        for s in suite.get("suites", []):
            walk(s)

    for s in data.get("suites", []):
        walk(s)
    return {
        "expected": stats.get("expected", 0),
        "unexpected": stats.get("unexpected", 0),
        "skipped": stats.get("skipped", 0),
        "flaky": stats.get("flaky", 0),
        "duration_ms": stats.get("duration"),
        "started": stats.get("startTime"),
        "projects": by_project,
    }


@app.get("/api/dashboard")
def dashboard() -> dict[str, Any]:
    pytest_res = _json(REPORTS / "test_results.json")
    history = []
    hist_file = REPORTS / "history.jsonl"
    if hist_file.exists():
        for line in hist_file.read_text().splitlines()[-40:]:
            row = json.loads(line)
            suites = row["suites"]
            pick = (
                [suites["all_with_coverage"]] if suites.get("all_with_coverage") else [s for s in suites.values() if s]
            )
            tot = sum(int(s["total"]) for s in pick)
            passed = sum(int(s["passed"]) for s in pick)
            history.append(
                {"at": row["at"], "total": tot, "passed": passed, "rate": round(100 * passed / tot, 1) if tot else 0}
            )
    return {
        "generated_at": datetime.now().isoformat(timespec="seconds"),
        "pytest": pytest_res,
        "history": history,
        "playwright": _playwright(),
        "newman": _json(REPORTS / "postman" / "summary.json"),
        "performance": _json(REPORTS / "performance" / "summary.json"),
        "security": _json(REPORTS / "security" / "summary.json"),
        "static": _json(REPORTS / "static" / "summary.json"),
        "regression": _json(REPORTS / "regression" / "summary.json"),
        "ci": _json(REPORTS / "ci" / "summary.json"),
        "flaky": _json(REPORTS / "regression" / "flaky_detection.json"),
        "defects": _json(REPORTS / "defects.json"),
        "test_cases": _json(REPORTS / "test_cases.json"),
        "rtm": _json(REPORTS / "rtm.json"),
        "compliance": _json(REPORTS / "compliance.json"),
    }


@app.get("/api/tasks")
def tasks() -> list[dict[str, Any]]:
    return [{k: t[k] for k in ("n", "title", "short", "lecture")} for t in TASKS]


@app.get("/api/tasks/{n}")
def task(n: int) -> dict[str, Any]:
    t = next((x for x in TASKS if x["n"] == n), None)
    if not t:
        raise HTTPException(404, "Task not found")
    shots = sorted(
        p.relative_to(ROOT / "screenshots").as_posix()
        for pat in t.get("screenshots", [])
        for p in (ROOT / "screenshots").glob(pat)
    )
    reports = [
        {"label": r["label"], "path": r["path"], "exists": (ROOT / r["path"]).exists()} for r in t.get("reports", [])
    ]
    return {**t, "screenshot_files": shots, "report_links": reports}


@app.get("/api/openapi-proxy")
def openapi_proxy() -> Any:
    import urllib.request

    try:
        with urllib.request.urlopen("http://127.0.0.1:8000/openapi.json", timeout=3) as r:
            return json.loads(r.read())
    except OSError:
        raise HTTPException(503, "QonaqHub backend is not running on :8000") from None
