#!/usr/bin/env python3
"""Secret scan of every file tracked by git (and the whole git history) → reports/security/secrets_scan.json.

Demo credentials of the local seed data are documented in README (localhost only) and reported separately
as "documented demo credentials", not hidden.
"""

from __future__ import annotations

import json
import re
import subprocess
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PATTERNS = {
    "private_key": r"-----BEGIN (?:RSA |EC |OPENSSH |DSA )?PRIVATE KEY-----",
    "aws_access_key": r"AKIA[0-9A-Z]{16}",
    "github_token": r"gh[pousr]_[A-Za-z0-9]{36,}",
    "slack_token": r"xox[baprs]-[A-Za-z0-9-]{10,}",
    "google_api_key": r"AIza[0-9A-Za-z_\-]{35}",
    "stripe_live_key": r"sk_live_[0-9A-Za-z]{20,}",
    "jwt_secret_assignment": (
        r"JWT_SECRET\s*[=:]\s*['\"]?(?!change-me|replace-with|example|\$\{|<|$)[A-Za-z0-9_\-]{24,}"
    ),
    "generic_secret_assignment": r"(?i)(?:api_key|secret_key|access_token)\s*[=:]\s*['\"][A-Za-z0-9_\-]{24,}['\"]",
}
DEMO = ["QonaqAdmin2026!", "QonaqUser2026!", "LoadTest2026!", "qonaq_local_dev"]


SELF_REPORT = "reports/security/secrets_scan.json"


def git(*a: str) -> str:
    return subprocess.run(["git", *a], cwd=ROOT, capture_output=True, text=True, check=False).stdout


def main() -> int:
    files = [
        f
        for f in git("ls-files").splitlines()
        if not f.endswith((".png", ".jpg", ".zip", ".webm", ".docx", ".xlsx", ".pdf"))
        and f != SELF_REPORT  # the scanner's own output quotes truncated matches
    ]
    findings, demo_hits = [], {}
    for f in files:
        try:
            text = (ROOT / f).read_text(encoding="utf-8", errors="ignore")
        except OSError:
            continue
        for name, pat in PATTERNS.items():
            for m in re.finditer(pat, text):
                findings.append(
                    {"file": f, "rule": name, "line": text[: m.start()].count("\n") + 1, "match": m.group(0)[:12] + "…"}
                )
        for d in DEMO:
            if d in text:
                demo_hits.setdefault(d, []).append(f)
    history = git("log", "--all", "-p", "--no-color", "--", ".", f":!{SELF_REPORT}")
    hist_matches = sorted({(name, m.group(0)) for name, pat in PATTERNS.items() for m in re.finditer(pat, history)})
    placeholder = re.compile(r"change-me|not-used|ci-only|replace-with|example", re.I)
    hist_findings = [{"rule": n, "value": v, "placeholder": bool(placeholder.search(v))} for n, v in hist_matches]
    real_hist = [h for h in hist_findings if not h["placeholder"]]
    env_tracked = ".env" in git("ls-files").splitlines()
    env_in_history = bool(git("log", "--all", "--format=%h", "--", ".env").strip())
    result = {
        "executed_at": datetime.now().isoformat(timespec="seconds"),
        "files_scanned": len(files),
        "commits_scanned": len(git("rev-list", "--all").split()),
        "findings": findings,
        "history_matches": hist_findings,
        ".env_tracked": env_tracked,
        ".env_in_history": env_in_history,
        "documented_demo_credentials": {k: len(v) for k, v in demo_hits.items()},
        "note": (
            "Demo passwords belong to locally seeded demo accounts (README, localhost only); "
            "JWT secret is generated into .env (gitignored)."
        ),
        "result": "PASS" if not findings and not real_hist and not env_tracked and not env_in_history else "FAIL",
    }
    out = ROOT / SELF_REPORT
    out.write_text(json.dumps(result, ensure_ascii=False, indent=1))
    print(json.dumps({k: v for k, v in result.items() if k != "findings"}, ensure_ascii=False, indent=1))
    for f in findings:
        print(f)
    return 0 if result["result"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
