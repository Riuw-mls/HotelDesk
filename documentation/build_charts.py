#!/usr/bin/env python3
"""Charts from real report files → screenshots/charts/*.png. A missing report means the chart is skipped (Not Run)."""

from __future__ import annotations

import json
from collections import Counter
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
R = ROOT / "reports"
OUT = ROOT / "screenshots" / "charts"
NAVY, TEAL, SAND, RED, AMBER, GREY = "#14213d", "#2ec4b6", "#c8a96a", "#d1495b", "#e9a23b", "#8d99ae"


def load(p: str):
    f = R / p
    return json.loads(f.read_text()) if f.exists() else None


def style(ax, title, xl="", yl=""):
    ax.set_title(title, loc="left", color=NAVY, fontweight="bold", fontsize=12)
    ax.set_xlabel(xl)
    ax.set_ylabel(yl)
    ax.grid(axis="y", alpha=0.3)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)


def save(fig, name):
    OUT.mkdir(parents=True, exist_ok=True)
    fig.tight_layout()
    fig.savefig(OUT / name, dpi=150)
    plt.close(fig)
    print("chart", name)


def label_bars(ax, bars, fmt="{:.0f}"):
    for b in bars:
        ax.annotate(
            fmt.format(b.get_height()),
            (b.get_x() + b.get_width() / 2, b.get_height()),
            ha="center",
            va="bottom",
            fontsize=8,
        )


def debug_chart() -> None:
    d = load("debugging/debugging_results.json")
    if not d:
        return
    names = sorted({k.rsplit("_", 1)[0] for k in d if k.endswith(("_buggy", "_fixed"))})
    fig, ax = plt.subplots(figsize=(9, 4))
    xs = range(len(names))
    for off, kind, color, lab in (
        (-0.2, "buggy", RED, "Түзетуге дейін (buggy)"),
        (0.2, "fixed", TEAL, "Түзетуден кейін (fixed)"),
    ):
        vals = [d.get(f"{n}_{kind}", {}).get("exit_code", 0) for n in names]
        bars = ax.bar([x + off for x in xs], [v + 0.04 for v in vals], width=0.38, color=color, label=lab)
        for b, n in zip(bars, names, strict=True):
            out = (d.get(f"{n}_{kind}", {}).get("stdout") or "").strip().splitlines()
            ax.annotate(
                out[-1][:10] if out else "",
                (b.get_x() + b.get_width() / 2, b.get_height()),
                ha="center",
                va="bottom",
                fontsize=7,
            )
    ax.set_xticks(list(xs), [n.replace("_error", "").replace("_", " ") for n in names])
    ax.set_yticks([0, 1], ["0 (OK)", "1 (қате)"])
    ax.legend(fontsize=8)
    style(ax, "Debugging: процестің exit code-ы және соңғы шығыс жолы (нақты іске қосу)", "", "exit code")
    save(fig, "debugging_before_after.png")


def main() -> None:
    debug_chart()
    t = load("test_results.json")
    if t:
        s = {k: v for k, v in t["suites"].items() if k != "all_with_coverage"}
        fig, ax = plt.subplots(figsize=(8, 4))
        b1 = ax.bar(list(s), [v["passed"] for v in s.values()], color=TEAL, label="Өтті")
        ax.bar(
            list(s),
            [v["failed"] for v in s.values()],
            bottom=[v["passed"] for v in s.values()],
            color=RED,
            label="Құлады",
        )
        label_bars(ax, b1)
        style(
            ax,
            f"pytest: жиындар бойынша нәтиже (барлығы {t['suites'].get('all_with_coverage', {}).get('total', '—')})",
            "",
            "тест саны",
        )
        ax.legend()
        save(fig, "tests_by_suite.png")
        cov = sorted(t["coverage_by_file"].items(), key=lambda x: x[1])
        fig, ax = plt.subplots(figsize=(8, max(4, len(cov) * 0.28)))
        ax.barh(
            [c[0].replace("app/", "") for c in cov],
            [c[1] for c in cov],
            color=[TEAL if c[1] >= 90 else AMBER if c[1] >= 80 else RED for c in cov],
        )
        ax.axvline(80, color=RED, linestyle=":", label="Quality Gate 80 %")
        style(ax, f"Coverage файлдар бойынша (жалпы {t['coverage_percent']:.2f} %)", "%", "")
        ax.legend(loc="lower right")
        save(fig, "coverage_by_file.png")
    hist = R / "history.jsonl"
    if hist.exists():
        rows = [json.loads(x) for x in hist.read_text().splitlines() if x.strip()]
        tot = [r["suites"].get("all_with_coverage", {}).get("total") for r in rows]
        pas = [r["suites"].get("all_with_coverage", {}).get("passed") for r in rows]
        idx = [i for i, v in enumerate(tot) if v]
        if idx:
            fig, ax = plt.subplots(figsize=(8, 3.6))
            ax.plot(range(1, len(idx) + 1), [tot[i] for i in idx], marker="o", color=NAVY, label="Барлығы")
            ax.plot(range(1, len(idx) + 1), [pas[i] for i in idx], marker="o", color=TEAL, label="Өтті")
            style(ax, "RUN_ALL_TESTS.py іске қосу тарихы", "іске қосу №", "тест саны")
            ax.legend()
            save(fig, "test_history.png")
    tc = load("test_cases.json")
    if tc:
        c = Counter(x["status"] for x in tc["cases"])
        fig, ax = plt.subplots(figsize=(5.5, 4))
        ax.pie(
            list(c.values()),
            labels=[f"{k} ({v})" for k, v in c.items()],
            colors=[{"Passed": TEAL, "Failed": RED, "Not Run": GREY}.get(k, AMBER) for k in c],
            startangle=90,
            wedgeprops={"width": 0.45},
        )
        ax.set_title(f"Тест-кейстердің күйі ({len(tc['cases'])})", color=NAVY, fontweight="bold")
        save(fig, "testcases_status.png")
    st = load("static/summary.json")
    if st and "before" in st:
        a = st.get("after", {})
        names = ["Ruff", "Pylint msgs", "mypy", "Bandit"]
        get = lambda d: (
            [d["ruff"]["issues"], d["pylint"]["issues"], d["mypy"]["errors"], d["bandit"]["issues"]]
            if d
            else [0, 0, 0, 0]
        )
        fig, ax = plt.subplots(figsize=(8, 4))
        x = range(len(names))
        b1 = ax.bar([i - 0.2 for i in x], get(st["before"]), 0.4, color=RED, label="Дейін")
        b2 = ax.bar([i + 0.2 for i in x], get(a), 0.4, color=TEAL, label="Кейін")
        label_bars(ax, b1)
        label_bars(ax, b2)
        ax.set_xticks(list(x), names)
        style(
            ax,
            f"Статикалық талдау: дейін / кейін (Pylint {st['before']['pylint']['score']:.2f} → {a.get('pylint', {}).get('score', 0):.2f})",
            "",
            "мәселелер саны",
        )
        ax.legend()
        save(fig, "static_before_after.png")
    reg = load("regression/summary.json")
    if reg:
        tags = [x["tag"].split("_", 1)[1] for x in reg["baseline"]]
        fig, ax = plt.subplots(figsize=(8.5, 4))
        x = range(len(tags))
        for off, key, color, lab in (
            (-0.27, "baseline", GREY, "Baseline"),
            (0, "with_defect", RED, "Ақаумен (MAX_NIGHTS=20)"),
            (0.27, "after_fix", TEAL, "Түзетуден кейін"),
        ):
            bars = ax.bar([i + off for i in x], [r["failed"] for r in reg[key]], 0.27, color=color, label=lab)
            label_bars(ax, bars)
        ax.set_xticks(list(x), tags, fontsize=8)
        style(ax, "Регрессия: құлаған тесттер саны", "", "құлаған тесттер")
        ax.legend(fontsize=8)
        save(fig, "regression_before_after.png")
    fl = load("regression/flaky_detection.json")
    if fl:
        fig, ax = plt.subplots(figsize=(7, 3.6))
        runs = fl["per_run"]
        ax.bar(
            [r["tag"].replace("full_run_", "#") for r in runs], [r["passed"] for r in runs], color=TEAL, label="Өтті"
        )
        ax.bar(
            [r["tag"].replace("full_run_", "#") for r in runs],
            [r["failed"] for r in runs],
            bottom=[r["passed"] for r in runs],
            color=RED,
            label="Құлады",
        )
        ax2 = ax.twinx()
        ax2.plot(
            [r["tag"].replace("full_run_", "#") for r in runs],
            [r["wall_seconds"] for r in runs],
            color=NAVY,
            marker="o",
            label="уақыт, с",
        )
        ax2.set_ylabel("с")
        style(ax, f"Flaky іздеу: {fl['runs']} қайталау, flaky = {len(fl['flaky_tests'])}", "", "тест саны")
        save(fig, "flaky_runs.png")
    ci = load("ci/summary.json")
    if ci and ci.get("runs"):
        fig, ax = plt.subplots(figsize=(9, 1.2 + 1.1 * len(ci["runs"])))
        for i, r in enumerate(ci["runs"]):
            left = 0
            for s in r["stages"]:
                w = max(s["seconds"], 2)
                ax.barh(
                    i,
                    w,
                    left=left,
                    color={"passed": TEAL, "failed": RED, "skipped": "#dddddd"}[s["status"]],
                    edgecolor="white",
                )
                ax.text(left + w / 2, i, s["stage"].replace(" ", "\n"), ha="center", va="center", fontsize=6)
                left += w
        ax.set_yticks(range(len(ci["runs"])), [f"{r['tag']} ({r['result']})" for r in ci["runs"]])
        style(ax, "Локалды CI pipeline іске қосулары (кезең ұзақтығы, с)", "секунд")
        save(fig, "cicd_pipelines.png")
    sec = load("security/summary.json")
    if sec:
        alerts = [
            a for k in ("baseline", "baseline_docs") for a in sec.get("zap_baseline", {}).get(k, {}).get("alerts", [])
        ] + sec.get("zap_api", {}).get("alerts", [])
        c = Counter(a["risk"] for a in alerts)
        order = ["High", "Medium", "Low", "Informational"]
        fig, ax = plt.subplots(figsize=(7, 3.6))
        bars = ax.bar(order, [c.get(o, 0) for o in order], color=[RED, AMBER, SAND, GREY])
        label_bars(ax, bars)
        style(ax, "OWASP ZAP: ескертулер тәуекел деңгейі бойынша", "", "ескерту түрлері")
        save(fig, "security_findings.png")
    nm = load("postman/summary.json")
    if nm:
        runs = nm["runs"]
        fig, ax = plt.subplots(figsize=(7, 3.6))
        ok = [r["assertions"] - r["assertions_failed"] for r in runs.values()]
        bad = [r["assertions_failed"] for r in runs.values()]
        ax.bar(list(runs), ok, color=TEAL, label="Өткен assertions")
        ax.bar(list(runs), bad, bottom=ok, color=RED, label="Құлаған (failure — әдейі)")
        style(ax, "Newman: коллекциялар бойынша assertions", "", "саны")
        ax.legend(fontsize=8)
        save(fig, "newman_results.png")
    api = t["suites"].get("api") if t else None
    if api and nm and "api" in nm["runs"]:
        fig, ax = plt.subplots(figsize=(6, 3.4))
        bars = ax.bar(
            ["pytest API", "Newman API"],
            [api["passed"], nm["runs"]["api"]["assertions"] - nm["runs"]["api"]["assertions_failed"]],
            color=[NAVY, TEAL],
        )
        label_bars(ax, bars)
        style(ax, "API тестілеу: өткен тексерулер", "", "саны")
        save(fig, "api_results.png")
    pw = load("playwright/results.json")
    if pw:
        proj: dict[str, Counter] = {}

        def walk(sui):
            for sp in sui.get("specs", []):
                for te in sp.get("tests", []):
                    st_ = te.get("status")
                    proj.setdefault(te["projectName"], Counter())[
                        "passed" if st_ == "expected" else "skipped" if st_ == "skipped" else "failed"
                    ] += 1
            for x in sui.get("suites", []):
                walk(x)

        for s_ in pw.get("suites", []):
            walk(s_)
        fig, ax = plt.subplots(figsize=(8, 3.8))
        names = list(proj)
        ax.bar(names, [proj[n]["passed"] for n in names], color=TEAL, label="Өтті")
        ax.bar(
            names,
            [proj[n]["failed"] for n in names],
            bottom=[proj[n]["passed"] for n in names],
            color=RED,
            label="Құлады",
        )
        style(ax, "Playwright: жобалар (браузер/құрылғы) бойынша", "", "тест саны")
        ax.legend()
        save(fig, "playwright_by_project.png")


if __name__ == "__main__":
    main()
