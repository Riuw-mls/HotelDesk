#!/usr/bin/env python3
"""Practice 7 — executes every buggy/fixed example and records REAL output to reports/debugging/.

* buggy/*.py  -> stack traces (SyntaxError, ZeroDivisionError, TypeError, NameError) or wrong value
* pdb session -> scripted commands (break, continue, p, bt, step) on the logical error
* breakpoint()-> same via PYTHONBREAKPOINT=pdb.set_trace
* fixed/*.py  -> correct output (retest)
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).parent
OUT = HERE.parent / "reports" / "debugging"
OUT.mkdir(parents=True, exist_ok=True)
PY = sys.executable


def run(args: list[str], stdin: str = "", env: dict | None = None) -> dict:
    p = subprocess.run(
        check=False, args=[PY, *args], input=stdin, capture_output=True, text=True, cwd=HERE, env=env, timeout=30
    )
    return {"cmd": "python " + " ".join(args), "exit_code": p.returncode, "stdout": p.stdout, "stderr": p.stderr}


def main() -> None:
    results: dict[str, dict] = {}
    for name in ("e1_syntax_error", "e2_runtime_error", "e3_logical_error", "e4_type_error", "e5_name_error"):
        results[f"{name}_buggy"] = run([f"buggy/{name}.py"])
        results[f"{name}_fixed"] = run([f"fixed/{name}.py"])
    # pdb: break on calculate_nights, inspect variables, show call stack
    results["pdb_session"] = run(
        ["-m", "pdb", "buggy/e3_logical_error.py"],
        stdin="b calculate_nights\nc\nbt\np check_in, check_out\nn\np nights\np (check_out - check_in).days\nc\nq\n",
    )
    # breakpoint(): same function, enabled through PYTHONBREAKPOINT
    code = (
        "import sys; sys.path.insert(0, 'buggy'); import e3_logical_error as m; from datetime import date;"
        "breakpoint(); n = m.calculate_nights(date(2027,3,10), date(2027,3,12)); print('nights =', n)"
    )
    results["breakpoint_session"] = run(
        ["-c", code], stdin="s\nn\np nights\nc\n", env={**os.environ, "PYTHONBREAKPOINT": "pdb.set_trace"}
    )
    results["logging_demo"] = run(["logging_demo.py"])
    (OUT / "debugging_results.json").write_text(json.dumps(results, indent=2, ensure_ascii=False))
    with (OUT / "debugging_results.txt").open("w") as fh:
        for k, v in results.items():
            fh.write(f"===== {k}  (exit {v['exit_code']})\n$ {v['cmd']}\n{v['stdout']}{v['stderr']}\n")
    for k, v in results.items():
        print(f"{k:28s} exit={v['exit_code']}")


if __name__ == "__main__":
    main()
