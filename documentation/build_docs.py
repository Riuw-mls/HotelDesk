#!/usr/bin/env python3
"""Builds all Word documents (Kazakh) from the task content + REAL results in reports/.

documentation/practices/Practice_01..19.docx, Full_Report.docx, Exam_Defense.docx, Cheat_Sheet.docx,
Test_Plan.docx, Test_Strategy.docx, Bug_Report.docx, RTM.docx, Diagrams.docx, Test_Summary_Report.docx,
Quality_Assessment_Report.docx, Compliance_Table.docx (+ reports/compliance.json).
"""

from __future__ import annotations

import json
import re
import sys
from datetime import date
from glob import glob
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "qa_center"))
sys.path.insert(0, str(ROOT / "documentation"))

from content.tasks_kk import DISCIPLINE, GROUP, PROJECT, STUDENT, TASKS
from docx_kit import Report
from task_details_kk import ENV, TOOLS_DESC, D

R = ROOT / "reports"
SHOTS = ROOT / "screenshots"
DOCS = ROOT / "documentation"
NR = "Not Run"
TOP = ["ҚАЗАҚСТАН РЕСПУБЛИКАСЫ ҒЫЛЫМ ЖӘНЕ ЖОҒАРЫ БІЛІМ МИНИСТРЛІГІ", "", f"«{DISCIPLINE}» пәні"]


def load(p: str):
    f = R / p
    try:
        return json.loads(f.read_text())
    except (OSError, ValueError):
        return None


def excerpt(path: str, pattern: str, n: int) -> str:
    f = ROOT / path
    if not f.exists():
        return f"[файл табылмады: {path}]"
    lines = f.read_text(encoding="utf-8").splitlines()
    rx = re.compile(pattern)
    start = next((i for i, ln in enumerate(lines) if rx.search(ln)), 0)
    return "\n".join(lines[start : start + n])


def fmt(v, unit=""):
    return NR if v is None else f"{v}{unit}"


# ------------------------------------------------------------------ results -----
def res_pytest(rep: Report, only: list[str] | None = None) -> list[str]:
    t = load("test_results.json")
    if not t:
        rep.p("pytest нәтижелері: Not Run.")
        return []
    rows = [
        [k, v["total"], v["passed"], v["failed"], v["skipped"], f"{v['time_s']} с"]
        for k, v in t["suites"].items()
        if not only or k in only
    ]
    rep.table(
        f"pytest нәтижелері ({t['generated_at']}, Python {t['python']})",
        ["Жиын", "Барлығы", "Өтті", "Құлады", "Өткізілді", "Уақыт"],
        rows,
    )
    a = t["suites"].get("all_with_coverage", {})
    return [
        f"Толық іске қосуда {a.get('total')} тесттің {a.get('passed')} өтті, {a.get('failed')} құлады; statement+branch coverage — {t['coverage_percent']:.2f} %."
    ]


def res_coverage(rep: Report, top: int = 25) -> list[str]:
    t = load("test_results.json")
    if not t:
        return []
    cov = sorted(t["coverage_by_file"].items(), key=lambda x: x[1])[:top]
    rep.table(
        "Модульдер бойынша coverage (ең төменгілері бірінші)",
        ["Файл", "Coverage, %"],
        [[k, f"{v:.1f}"] for k, v in cov],
    )
    low = [k for k, v in cov if v < 80]
    return [
        f"Жалпы coverage {t['coverage_percent']:.2f} % (Quality Gate межесі 80 %). "
        + (f"80 %-дан төмен файлдар: {', '.join(low)}." if low else "Барлық файлдар 80 %-дан жоғары.")
    ]


def res_perf(rep: Report, tools=("k6",)) -> list[str]:
    p = load("performance/summary.json")
    if not p:
        rep.p("Өнімділік нәтижелері: Not Run.")
        return []
    runs = p["runs"]
    out = []
    for tool in tools:
        rows = [
            [
                r["vus"],
                r["avg_ms"],
                r["median_ms"],
                r["p90_ms"],
                r["p95_ms"],
                r["p99_ms"],
                r["rps"],
                r["error_pct"],
                r["requests"],
                r.get("resources", {}).get("api_cpu_avg_pct", NR),
                r.get("resources", {}).get("api_ram_max_mb", NR),
            ]
            for k, r in sorted(runs.items(), key=lambda kv: kv[1].get("vus", 0))
            if k.startswith(f"{tool}_load_")
        ]
        if rows:
            rep.table(
                f"{tool}: Users | Average RT | p95 | RPS | Error % (мс)",
                ["VU", "Avg", "Med", "p90", "p95", "p99", "RPS", "Err %", "Сұрау", "CPU %", "RAM МБ"],
                rows,
                size=10,
            )
    exp = [
        (k, n)
        for k, n in [
            ("k6_load2min_50", "Load A: 50 VU × 2 мин"),
            ("k6_stress", "Stress B"),
            ("k6_spike", "Spike"),
            ("k6_soak", "Soak (қысқартылған)"),
        ]
        if k in runs
    ]
    if exp and "k6" in tools:
        rep.table(
            "Эксперименттер",
            ["Эксперимент", "Avg, мс", "p95, мс", "p99, мс", "RPS", "Error %", "Сұрау", "Recovery"],
            [
                [
                    n,
                    runs[k]["avg_ms"],
                    runs[k]["p95_ms"],
                    runs[k]["p99_ms"],
                    runs[k]["rps"],
                    runs[k]["error_pct"],
                    runs[k]["requests"],
                    "health {health_status}, ілінген {stuck_idle_in_transaction}".format(**runs[k]["recovery"])
                    if runs[k].get("recovery")
                    else NR,
                ]
                for k, n in exp
            ],
            size=10,
        )
        st = runs.get("k6_stress", {}).get("stages")
        if st:
            rep.table(
                "Stress B: әр сатыдағы көрсеткіштер (30 с тұрақты жүктеме)",
                ["Саты", "Сұрау", "RPS", "Avg, мс", "p95, мс", "p99, мс", "Error %"],
                [
                    [s["stage"], s["requests"], s["rps"], s["avg_ms"], s["p95_ms"], s["p99_ms"], s["error_pct"]]
                    for s in st
                ],
            )
    a = load("performance/analysis.json")
    if a:
        out += a["findings_kk"]
    env = p.get("environment", {})
    out.append(
        f"Орта: {env.get('machine')}, {env.get('cpu_count')} логикалық CPU; мақсат {env.get('target')}; {env.get('backend')}."
    )
    return out


def res_static(rep: Report) -> list[str]:
    s = load("static/summary.json")
    if not s:
        rep.p("Статикалық талдау: Not Run.")
        return []
    b, a = s.get("before"), s.get("after")
    g = lambda d, f: f(d) if d else NR
    rep.table(
        "Статикалық талдау: дейін және кейін",
        ["Құрал / көрсеткіш", "Дейін", "Кейін"],
        [
            ["Ruff — ескертулер", g(b, lambda d: d["ruff"]["issues"]), g(a, lambda d: d["ruff"]["issues"])],
            [
                "Pylint — баға (/10)",
                g(b, lambda d: round(d["pylint"]["score"], 2)),
                g(a, lambda d: round(d["pylint"]["score"], 2)),
            ],
            ["Pylint — хабарламалар", g(b, lambda d: d["pylint"]["issues"]), g(a, lambda d: d["pylint"]["issues"])],
            ["mypy --strict — қателер", g(b, lambda d: d["mypy"]["errors"]), g(a, lambda d: d["mypy"]["errors"])],
            ["Bandit — ескертулер", g(b, lambda d: d["bandit"]["issues"]), g(a, lambda d: d["bandit"]["issues"])],
            [
                "pip-audit — осалдықтар",
                g(b, lambda d: d.get("pip_audit", {}).get("vulnerabilities", NR)),
                g(a, lambda d: d.get("pip_audit", {}).get("vulnerabilities", NR)),
            ],
        ],
    )
    if b:
        rep.table(
            "Бірінші өтуде табылған мәселелер (ережелер бойынша)",
            ["Құрал", "Ереже/код", "Саны"],
            [["Ruff", k, v] for k, v in b["ruff"]["by_rule"].items()]
            + [["mypy", k, v] for k, v in b["mypy"]["by_code"].items()]
            + [["Pylint", k, v] for k, v in b["pylint"]["by_symbol"].items()]
            + [
                ["Bandit", x["rule"] + " " + x["severity"], x["file"] + ":" + str(x["line"])]
                for x in b["bandit"]["top"]
            ],
        )
        rep.table(
            "Мәселелер мысалдары (бірінші өту)",
            ["Ереже", "Файл:жол", "Хабарлама"],
            [
                [x["rule"], f"{x['file']}:{x['line']}", x["message"][:120]]
                for x in (b["ruff"]["top"][:15] + b["pylint"]["top"][:10])
            ],
            size=9,
        )
    return [
        f"Ruff: {g(b, lambda d: d['ruff']['issues'])} → {g(a, lambda d: d['ruff']['issues'])}; mypy: {g(b, lambda d: d['mypy']['errors'])} → {g(a, lambda d: d['mypy']['errors'])}; "
        f"Pylint бағасы: {g(b, lambda d: round(d['pylint']['score'], 2))} → {g(a, lambda d: round(d['pylint']['score'], 2))}; Bandit: {g(b, lambda d: d['bandit']['issues'])} → {g(a, lambda d: d['bandit']['issues'])}."
    ]


def res_security(rep: Report) -> list[str]:
    out = res_pytest(rep, ["security"])
    s = load("security/summary.json") or {}
    alerts = [
        (k, a) for k in ("baseline", "baseline_docs") for a in s.get("zap_baseline", {}).get(k, {}).get("alerts", [])
    ] + [("api", a) for a in s.get("zap_api", {}).get("alerts", [])]
    if alerts:
        rep.table(
            "OWASP ZAP ескертулері (нақты сканерлеу)",
            ["Скан", "Ескерту", "Тәуекел", "CWE", "Даналар"],
            [[k, a["name"], a["risk"], a["cweid"], a["count"]] for k, a in alerts],
            [2.6, 8.4, 2.4, 1.4, 1.6],
            size=10,
        )
        hi = sum(1 for _, a in alerts if a["riskcode"] == "3")
        out.append(f"ZAP: барлығы {len(alerts)} ескерту түрі, оның ішінде High — {hi}.")
    else:
        rep.p("OWASP ZAP: Not Run.")
    if (R / "security/before_bug006/zap_api.json").exists():
        out.append(
            "DAST нақты ақау тапты (BUG-006): ZAP API Scan «A Server Error response code was returned» — "
            "GET /api/hotels/8344676290098970843 → 500 (PostgreSQL INTEGER шегінен асқан id). Түзетуден кейін (DbId, 422) "
            "қайта сканерлеуде бұл ескерту жоқ; дейінгі есеп reports/security/before_bug006/ қалтасында сақталды."
        )
    st = (load("static/summary.json") or {}).get("after") or (load("static/summary.json") or {}).get("before")
    if st:
        out.append(
            f"Bandit: {st['bandit']['issues']} ескерту"
            + (f" ({st['bandit']['by_severity']})" if st["bandit"]["by_severity"] else "")
            + "; "
            + f"pip-audit: {st.get('pip_audit', {}).get('vulnerabilities', NR)} осалдық."
        )
        if st.get("pip_audit", {}).get("items"):
            rep.table(
                "pip-audit табылған осалдықтар",
                ["Пакет", "Нұсқа", "ID", "Түзетілген нұсқа"],
                [
                    [i["package"], i["version"], i["id"], ", ".join(i.get("fix_versions", []))]
                    for i in st["pip_audit"]["items"]
                ],
            )
    return out


def res_regression(rep: Report) -> list[str]:
    r = load("regression/summary.json")
    if not r:
        rep.p("Регрессиялық эксперимент: Not Run.")
        return []
    rows = []
    for i, b in enumerate(r["baseline"]):
        d, f = r["with_defect"][i], r["after_fix"][i]
        rows.append(
            [
                b["tag"].split("_", 1)[1],
                f"{b['passed']}/{b['total']}",
                f"{d['passed']}/{d['total']} ({d['failed']} failed)",
                f"{f['passed']}/{f['total']}",
            ]
        )
    rep.table(
        "Маркерленген жиындар: baseline → ақаумен → түзетуден кейін",
        ["Жиын", "Baseline", "MAX_NIGHTS=20", "Түзетуден кейін"],
        rows,
    )
    fd = r.get("with_defect_full_suite", {})
    rep.table(
        "Ақаулы билдте құлаған тесттер (толық жиын)",
        ["Тест", "Хабарлама"],
        [[t["id"], t["message"][:140]] for t in fd.get("failed_tests", [])],
        size=9,
    )
    fl = load("regression/flaky_detection.json")
    if fl:
        rep.table(
            f"Flaky іздеу: толық жиын {fl['runs']} рет",
            ["Іске қосу", "Барлығы", "Өтті", "Құлады", "Уақыт, с"],
            [[x["tag"], x["total"], x["passed"], x["failed"], x["wall_seconds"]] for x in fl["per_run"]],
        )
    tia = r.get("with_defect_selected_by_tia", {})
    return [
        f"Ақау коммиті {r.get('defect_commit')} ({r.get('defect_branch')}); толық жиында {fd.get('failed')} тест құлады, {fd.get('passed')} өтті.",
        f"Test Impact Analysis {len(r.get('test_impact_analysis', {}).get('selected_test_files', []))} файл таңдады; онда {tia.get('failed')} құлады / {tia.get('total')} — ақауды табу үшін толық жиынның барлығын іске қосу қажет болмады.",
        f"Retesting: {r.get('retesting', {}).get('passed')}/{r.get('retesting', {}).get('total')}; Retest-All: {r.get('retest_all', {}).get('passed')}/{r.get('retest_all', {}).get('total')}.",
        f"Flaky: {fl['conclusion'] if fl else NR}",
    ]


def res_ci(rep: Report) -> list[str]:
    c = load("ci/summary.json")
    if not c:
        rep.p("Локалды CI: Not Run.")
        return []
    for run in c["runs"]:
        rep.table(
            f"Pipeline «{run['tag']}» — {run['branch']}@{run['commit']} ({run['result']})",
            ["Кезең", "Күйі", "Уақыт, с"],
            [[s["stage"], s["status"], s["seconds"]] for s in run["stages"]],
        )
    return [f"{r['tag']}: {r['result']} ({r['duration_seconds']} с) — «{r['commit_message']}»" for r in c["runs"]] + [
        "GitHub Actions: Requires Manual Action — репозиторийді жүктеу үшін GitHub авторизациясы қажет (documentation/GITHUB_SETUP_KK.md)."
    ]


def res_newman(rep: Report, which=None) -> list[str]:
    n = load("postman/summary.json")
    if not n:
        rep.p("Newman: Not Run.")
        return []
    rep.table(
        "Newman (Collection Runner) нәтижелері",
        ["Іске қосу", "Сұрау", "Assertions", "Құлаған", "Орт. уақыт, мс"],
        [
            [k, r["requests"], r["assertions"], r["assertions_failed"], r["avg_response_ms"]]
            for k, r in n["runs"].items()
            if not which or k in which
        ],
    )
    out = []
    if "failure" in n["runs"] and (not which or "failure" in which):
        rep.table(
            "Қате талдау коллекциясы: құлаған тексерулер (әдейі)",
            ["Сұрау", "Тест", "Хабарлама"],
            [[f["request"], f["test"], (f["message"] or "")[:110]] for f in n["runs"]["failure"]["failures"]],
            size=10,
        )
        out.append(
            "F-1 қате URL 404 береді, F-2 қалалар саны 9 емес 8, F-3 рейтинг сан емес жол (Decimal JSON-да жол түрінде) — құлау себептері тест күтілімінде, қосымшада емес."
        )
    db = load("postman/db_integrity.json")
    if db and (not which or "chain" in which):
        rep.table(
            "PostgreSQL тұтастық тексерісі",
            ["Тексеру", "Нәтиже", "Дерек"],
            [[c["check"], c["result"], str(c["detail"])[:80]] for c in db["checks"]],
            size=10,
        )
        out.append(f"Тұтастық: {db['passed']} тексеру өтті, {db['failed']} құлады (booking_id={db['booking_id']}).")
    return out


def res_playwright(rep: Report) -> list[str]:
    pw = load("playwright/results.json")
    if not pw:
        rep.p("Playwright: Not Run.")
        return []
    rows: dict[str, dict[str, int]] = {}
    tests = []

    def walk(s):
        for sp in s.get("specs", []):
            for te in sp.get("tests", []):
                st = te.get("status")
                k = "passed" if st == "expected" else "skipped" if st == "skipped" else "failed"
                rows.setdefault(te["projectName"], {"passed": 0, "failed": 0, "skipped": 0})[k] += 1
                if k != "skipped":
                    dur = sum(r.get("duration", 0) for r in te.get("results", []))
                    tests.append([sp["title"][:60], te["projectName"], k, round(dur / 1000, 1)])
        for x in s.get("suites", []):
            walk(x)

    for s in pw.get("suites", []):
        walk(s)
    configured = ["chromium", "firefox", "webkit", "mobile-chrome", "tablet-safari"]
    not_run = [p for p in configured if p not in rows]
    rep.table(
        "Playwright: жобалар бойынша",
        ["Жоба", "Өтті", "Құлады", "Өткізілді"],
        [[k, v["passed"], v["failed"], v["skipped"]] for k, v in rows.items()]
        + [[p, "Not Run", "Not Run", "Not Run"] for p in not_run],
    )
    if not_run:
        rep.p(
            "Not Run: "
            + ", ".join(not_run)
            + " — Firefox қозғалтқышы (firefox-1586) бұл ортада іске қосылмады: тест коды басталмай тұрып "
            "browserType.launch «Could not find profile folder» қатесімен аяқталады (бинарды тікелей іске қосқанда да). "
            "Бұл QonaqHub ақауы емес, сондықтан нәтиже «failed» емес, Not Run деп көрсетілді. Дәлел: "
            "reports/playwright/firefox_not_run.txt. Қайталау: npx playwright install --force firefox && "
            "npx playwright test --project=firefox."
        )
    demo = R / "playwright/headed_demo"
    if demo.exists():
        rep.p(
            "Headed режимі: WEB-19 chromium-да --headed арқылы көрінетін браузерде орындалды (өтті); "
            "видео мен трасса reports/playwright/headed_demo/ қалтасында (WEB-19_headed_video.webm, WEB-19_trace.zip). "
            "Headless режимі — жоғарыдағы толық прогон."
        )
    rep.table(
        "Playwright: тесттер (chromium)",
        ["Тест", "Жоба", "Нәтиже", "Уақыт, с"],
        [t for t in tests if t[1] == "chromium"],
        size=10,
    )
    st = pw["stats"]
    return [
        f"Playwright: {st.get('expected')} өтті, {st.get('unexpected')} құлады, {st.get('flaky')} flaky, {st.get('skipped')} өткізілді; ұзақтығы {round(st.get('duration', 0) / 1000)} с."
    ]


def res_debug(rep: Report) -> list[str]:
    d = load("debugging/debugging_results.json")
    if not d:
        rep.p("Debugging: Not Run.")
        return []
    rep.table(
        "Оқу ақауларын іске қосу нәтижелері",
        ["Мысал", "Exit code", "Соңғы шығыс жолы"],
        [
            [k, v["exit_code"], ((v["stderr"] or v["stdout"]).strip().splitlines() or [""])[-1][:90]]
            for k, v in d.items()
            if "_buggy" in k or "_fixed" in k
        ],
        size=10,
    )
    rep.code(d["pdb_session"]["stdout"][-3000:], "pdb сессиясының нақты жазбасы (reports/debugging)", max_lines=60)
    return [
        "Buggy нұсқалардың төртеуі нөлдік емес exit code-пен аяқталды (stack trace бар), логикалық қате exit 0 береді, бірақ нәтиже 75000 — сондықтан ол тек тестпен табылады; барлық fixed нұсқалар exit 0."
    ]


def res_tc(rep: Report) -> list[str]:
    tc = load("test_cases.json")
    if not tc:
        return []
    rep.table(
        "Тест-кейстер (үзінді, толық тізім — Test_Cases.xlsx)",
        ["ID", "Req", "Модуль", "Сценарий", "Күтілетін", "Күйі"],
        [[c["id"], c["req"], c["module"], c["scenario"][:45], c["expected"][:45], c["status"]] for c in tc["cases"]],
        size=9,
    )
    from collections import Counter

    c = Counter(x["status"] for x in tc["cases"])
    return [f"Барлығы {len(tc['cases'])} тест-кейс: " + ", ".join(f"{k} — {v}" for k, v in c.items()) + "."]


def res_rtm(rep: Report) -> list[str]:
    r = load("rtm.json")
    if not r:
        return []
    rep.table(
        "Requirements Traceability Matrix",
        ["Талап", "Сипаттама", "ISO 25010", "Тәуекел", "Кейстер", "Күйі"],
        [
            [q["id"], q["title"][:60], q["iso"], q["risk"], ", ".join(q["cases"]), q["status"]]
            for q in r["requirements"]
        ],
        size=9,
    )
    return [
        f"{len(r['requirements'])} талаптың {sum(1 for q in r['requirements'] if q['status'] == 'Passed')} толық өтті."
    ]


def res_proxy(rep: Report) -> list[str]:
    p = load("security/zap_proxy_check.json")
    if not p:
        rep.p("Docker прокси тексерісі: Not Run.")
        return []
    rep.table(
        "ZAP History: Docker прокси (8090) арқылы өткен сұраулар",
        ["#", "Сұрау", "Жауап", "RTT, мс"],
        [[h["id"], h["request_line"][:70], h["status_line"], h["rtt_ms"]] for h in p["zap_history"]],
        size=10,
    )
    out = [
        f"ZAP {p['zap_version']}: {len(p['requests_sent_via_proxy'])} сұрау жіберілді, History-де {len(p['zap_history'])} жазба, Sites: {', '.join(p['zap_sites'])}."
    ]
    b = load("security/proxy_browser_check.json")
    if b:
        rep.table(
            "Браузерлер арқылы прокси тексерісі",
            ["Браузер", "Прокси", "Ашылған беттер", "ZAP History-дегі жазбалар"],
            [[x["browser"], x["proxy"], x["pages"], x["history_entries"]] for x in b["checks"]],
        )
        out.append(
            "Браузер деңгейіндегі тексеріс: "
            + "; ".join(f"{x['browser']} → {x['proxy']}: {x['history_entries']} жазба" for x in b["checks"])
            + "."
        )
    return out


RESULTS = {
    1: lambda r: res_rtm(r),
    2: lambda r: res_pytest(r) + res_tc(r)[:1],
    3: lambda r: res_pytest(r, ["unit", "integration", "system", "acceptance"]),
    4: lambda r: res_pytest(r, ["unit"]) + res_coverage(r),
    5: lambda r: res_tc(r),
    6: lambda r: res_pytest(r, ["unit", "all_with_coverage"]) + res_coverage(r),
    7: lambda r: res_debug(r),
    8: lambda r: res_static(r),
    9: lambda r: res_pytest(r, ["api"]) + res_newman(r, ["api"]),
    10: lambda r: res_playwright(r),
    11: lambda r: res_perf(r, ("k6", "locust")),
    12: lambda r: res_security(r),
    13: lambda r: res_regression(r),
    14: lambda r: res_ci(r) + res_pytest(r, ["all_with_coverage"]),
    15: lambda r: res_newman(r),
    16: lambda r: res_playwright(r) + res_manual(r),
    17: lambda r: res_perf(r, ("k6", "jmeter")),
    18: lambda r: res_proxy(r),
    19: lambda r: res_security(r),
}


def res_manual(rep: Report) -> list[str]:
    m = load("manual/manual_checklist.json")
    if not m:
        rep.p("Қолмен тестілеу чек-листі: Not Run.")
        return []
    rep.table(
        "Қолмен тестілеу (чек-лист) нәтижелері",
        ["Аймақ", "Тексеру", "Нәтиже", "Ескерту"],
        [[i["area"], i["item"], i["result"], i.get("note", "")] for i in m["items"]],
        [3.0, 5.0, 2.4, 6.6],
        size=10,
    )
    return [
        f"Қолмен тестілеу: {sum(1 for i in m['items'] if i['result'] == 'Passed')}/{len(m['items'])} тексеру өтті ({m.get('executed_by', '')})."
    ]


def shots_for(patterns: list[str]) -> list[Path]:
    out: list[Path] = []
    for pat in patterns:
        out += sorted(Path(p) for p in glob(str(SHOTS / pat)))
    seen, uniq = set(), []
    for p in out:
        if p not in seen:
            seen.add(p)
            uniq.append(p)
    return uniq[:12]


# ------------------------------------------------------------------- practice -----
def practice(t: dict, rep: Report | None = None, standalone: bool = True) -> Report:
    n = t["n"]
    d = D[n]
    rep = rep or Report()
    if standalone:
        rep.title_page(
            TOP,
            f"{n}-ПРАКТИКАЛЫҚ ТАПСЫРМА",
            t["title"],
            [f"Орындаған: {STUDENT}, {GROUP} тобы", "Тексерген: ____________________"],
            f"{date.today().year}",
        )
        rep.toc()
    rep.h1(f"{n}-тапсырма. {t['title']}")
    rep.h2("1. Тақырып")
    rep.p(
        f"Тақырыбы: «{t['title']}». Жұмыс {PROJECT} жобасында орындалды. Тапсырма {t['lecture']}-дәріс материалына негізделген."
    )
    rep.h2("2. Жұмыстың мақсаты")
    rep.p(t["goal"])
    rep.p(
        "Жұмыс барысында барлық сандық нәтижелер нақты іске қосулардан алынды; орындалмаған тексерулер «Not Run», ал пайдаланушының қатысуын қажет ететін әрекеттер «Requires Manual Action» деп белгіленді."
    )
    rep.h2("3. Теориялық мәліметтер")
    for para in t["theory"]:
        rep.p(para)
    rep.h2("4. Қолданылған құралдар")
    rep.table(
        "Қолданылған құралдар және олардың мақсаты",
        ["Құрал", "Мақсаты"],
        [
            [x, next((v for k, v in TOOLS_DESC.items() if k.lower() in x.lower()), "Жобада қолданылатын көмекші құрал")]
            for x in t["tools"]
        ],
    )
    rep.p("Жұмыс ортасы:")
    rep.bullets(ENV)
    rep.h2("5. Жұмыстың орындалу барысы")
    rep.bullets(t["steps"], numbered=True)
    for para in d["process"]:
        rep.p(para)
    if d.get("commands"):
        rep.p("Қолданылған командалар:")
        rep.code("\n".join(d["commands"]), "Іске қосу командалары")
    rep.h2("6. Бағдарламалық код")
    for path, pat, nlines, cap, _ in d["code"]:
        rep.code(excerpt(path, pat, nlines), f"{cap} ({path})")
    rep.h2("7. Кодтың толық түсіндірмесі")
    for c in t["code"]:
        rep.rich([(c["path"] + " — ", True), (c["explain"], False)])
    for path, _pat, _n, cap, notes in d["code"]:
        if notes:
            rep.p(f"{cap} ({path}):", bold=True, indent=False)
            rep.bullets(notes)
    rep.h2("8. Тестілеу нәтижелері")
    findings = RESULTS[n](rep)
    rep.h2("9. Кестелер")
    rep.p("Нәтижелер кестелері 8-бөлімде берілді; төмендегі кесте тапсырманың есептік файлдарын көрсетеді.")
    rep.table(
        "Есеп файлдары",
        ["Атауы", "Жолы", "Күйі"],
        [[r["label"], r["path"], "бар" if (ROOT / r["path"]).exists() else NR] for r in t["reports"]],
    )
    rep.h2("10. Графиктер мен диаграммалар")
    drawn = 0
    for ch in d.get("charts", []):
        drawn += rep.image(SHOTS / ch, Path(ch).stem.replace("_", " "))
    if not drawn:
        rep.p("Бұл тапсырма үшін график әлі жасалмаған (Not Run).")
    rep.h2("11. Нақты скриншоттар")
    drawn_charts = {(SHOTS / ch).resolve() for ch in d.get("charts", [])}
    # section 11 = real screenshots; charts/diagrams are already in section 10
    shots = [
        s
        for s in shots_for(d.get("shots", []) + t.get("screenshots", []))
        if s.resolve() not in drawn_charts and "charts" not in s.parts and "diagrams" not in s.parts
    ]
    for s in shots:
        label = "Сақталған нақты консоль шығысының бейнесі" if "debugging" in s.parts else "Скриншот"
        rep.image(s, f"{label}: {s.relative_to(SHOTS)}", width_cm=15)
    if not shots:
        rep.p("Скриншоттар: Not Run (сәйкес тексеру әлі орындалмаған немесе скриншот жасалмаған).")
    rep.h2("12. Нәтижелерді талдау")
    for f in findings or ["Талдау үшін нақты нәтиже жоқ (Not Run)."]:
        rep.p(f)
    rep.h2("13. Қорытынды")
    rep.p(t["conclusion"])
    rep.h2("Қосымша. Ауызша қорғауға арналған мәтін")
    rep.p(t["defense"])
    for q in t["questions"]:
        rep.rich([("Сұрақ: ", True), (q["q"], False)])
        rep.rich([("Жауап: ", True), (q["a"], False)])
    if standalone:
        rep.save(DOCS / "practices" / f"Practice_{n:02d}.docx")
    return rep


# ------------------------------------------------------------------ other docs -----
def doc_simple(name: str, title: str, sections: list[tuple[str, list]]) -> None:
    rep = Report()
    rep.title_page(TOP, title, PROJECT, [f"Дайындаған: {STUDENT}, {GROUP}"], str(date.today().year))
    for h, body in sections:
        rep.h1(h)
        for item in body:
            if isinstance(item, str):
                rep.p(item)
            elif isinstance(item, tuple) and item[0] == "bullets":
                rep.bullets(item[1])
            elif isinstance(item, tuple) and item[0] == "table":
                rep.table(item[1], item[2], item[3])
            elif isinstance(item, tuple) and item[0] == "image":
                rep.image(SHOTS / item[1], item[2])
            elif callable(item):
                for f in item(rep):
                    rep.p(f)
    rep.save(DOCS / f"{name}.docx")


def compliance() -> list[dict]:
    rows = []
    checks = {
        1: ("reports/rtm.json", "documentation/Test_Cases.xlsx"),
        2: ("documentation/Test_Plan.docx", "reports/test_results.json"),
        3: ("reports/pytest/integration.xml", "reports/pytest/system.xml"),
        4: ("reports/coverage/coverage.json", "tests/unit/test_blackbox.py"),
        5: ("documentation/Test_Cases.xlsx", "reports/defects.json"),
        6: ("reports/pytest/unit.xml", "reports/coverage/html/index.html"),
        7: ("reports/debugging/debugging_results.json", "debugging/fixed"),
        8: ("reports/static/summary.json", ".github/pull_request_template.md"),
        9: ("reports/postman/api.json", "reports/pytest/api.xml"),
        10: ("reports/playwright/results.json", "reports/playwright/html/index.html"),
        11: ("reports/performance/summary.json", "reports/performance/analysis.json"),
        12: ("reports/security/summary.json", "reports/pytest/security.xml"),
        13: ("reports/regression/summary.json", "reports/regression/flaky_detection.json"),
        14: ("reports/ci/summary.json", ".github/workflows/ci.yml"),
        15: ("reports/postman/chain.json", "reports/postman/db_integrity.json"),
        16: ("reports/manual/manual_checklist.json", "reports/playwright/results.json"),
        17: ("reports/performance/summary.json", "reports/performance/performance_results.xlsx"),
        18: ("reports/security/zap_proxy_check.json", "security/PROXY_SETUP_KK.md"),
        19: ("reports/security/zap_baseline.json", ".github/workflows/security.yml"),
    }
    for t in TASKS:
        files = checks[t["n"]]
        have = [f for f in files if (ROOT / f).exists()]
        status = "Орындалды" if len(have) == len(files) else "Ішінара" if have else NR
        if t["n"] in (14, 19):
            status += " (GitHub Actions: Requires Manual Action)"
        if t["n"] == 18:
            pbc = load("security/proxy_browser_check.json") or {}
            engines = json.dumps(pbc, ensure_ascii=False)
            if "webkit" in engines:
                status += " (Chromium→8080, Chromium→8090, WebKit→8090 орындалды; Safari қосымшасы жүйелік прокси арқылы — Requires Manual Action)"
            else:
                status += " (Safari/WebKit жүйелік прокси арқылы: Requires Manual Action; Chromium 8080 және 8090 — орындалды)"
        if t["n"] in (10, 16):
            pw = load("playwright/results.json") or {}
            projects = set(re.findall(r'"projectName": "([^"]+)"', json.dumps(pw)))
            missing = [p for p in ("firefox", "webkit") if p not in projects]
            if missing:
                status += f" (Playwright {', '.join(missing)}: Not Run — қозғалтқыш іске қосылмады, reports/playwright/firefox_not_run.txt)"
        rows.append(
            {
                "n": t["n"],
                "title": t["title"],
                "status": status,
                "files": list(files),
                "present": have,
                "report": f"documentation/practices/Practice_{t['n']:02d}.docx",
                "qa_center": f"http://localhost:5174/tasks/{t['n']}",
            }
        )
    (R / "compliance.json").write_text(
        json.dumps({"generated_at": date.today().isoformat(), "rows": rows}, ensure_ascii=False, indent=1)
    )
    return rows


def main() -> None:
    only = [int(x) for x in sys.argv[1:] if x.isdigit()]
    for t in TASKS:
        if not only or t["n"] in only:
            practice(t)
            print("Practice", t["n"])
    if only:
        return
    comp = compliance()
    # Full report: all 19 tasks in one document
    full = Report()
    full.title_page(
        TOP,
        "ЖАЛПЫ ЕСЕП",
        f"19 практикалық тапсырма — {PROJECT}",
        [f"Орындаған: {STUDENT}, {GROUP} тобы", "Тексерген: ____________________"],
        str(date.today().year),
    )
    full.toc()
    full.h1("Кіріспе")
    full.p(
        f"Бұл есепте {PROJECT} жобасында орындалған 19 практикалық тапсырма біріктірілген. Жоба нөлден әзірленді: FastAPI + PostgreSQL backend, React frontend, бөлек QA Center. Барлық нәтижелер нақты іске қосулардан алынды."
    )
    full.image(SHOTS / "diagrams/architecture.png", "Жүйе архитектурасы")
    full.image(SHOTS / "diagrams/er_diagram.png", "ER диаграммасы", width_cm=16.5)
    for t in TASKS:
        practice(t, full, standalone=False)
        full.page_break()
    full.h1("Сәйкестік кестесі")
    full.table(
        "19 тапсырманың оқытушы талаптарына сәйкестігі",
        ["№", "Тапсырма", "Күйі", "Растайтын файлдар"],
        [[r["n"], r["title"][:60], r["status"], ", ".join(r["present"]) or NR] for r in comp],
        [1, 6, 3.5, 6],
    )
    full.save(DOCS / "Full_Report.docx")
    print("Full report")
    build_extra(comp)


def build_extra(comp: list[dict]) -> None:
    tr = load("test_results.json") or {}
    a = tr.get("suites", {}).get("all_with_coverage", {})
    defects = (load("defects.json") or {}).get("defects", [])
    real = [d for d in defects if d["kind"] == "real"]
    doc_simple(
        "Test_Plan",
        "TEST PLAN",
        [
            (
                "1. Кіріспе және ауқым",
                [
                    f"Тестілеу нысаны — {PROJECT}. Ауқымға кіреді: backend API, бизнес-логика, PostgreSQL, frontend UI, өнімділік, қауіпсіздік, CI/CD. Ауқымға кірмейді: нақты төлем жүйелері (тек имитация), өндірістік сервер, сыртқы email жіберу."
                ],
            ),
            ("2. Тестілеу нысандары мен талаптар", ["Талаптар FR-01…FR-20 және NFR-01…NFR-10 (RTM, Test_Cases.xlsx)."]),
            (
                "3. Тәсілдер",
                [
                    (
                        "bullets",
                        [
                            "Unit, Integration, System, Acceptance (pytest)",
                            "API (pytest + Postman/Newman)",
                            "UI (Playwright: Chromium, Firefox, WebKit, mobile)",
                            "Өнімділік (k6, JMeter, Locust)",
                            "Қауіпсіздік (OWASP pytest, Bandit, pip-audit, ZAP)",
                            "Регрессия (маркерлер, flaky іздеу)",
                            "Статикалық талдау (Ruff, Pylint, mypy)",
                        ],
                    )
                ],
            ),
            ("4. Орта", ENV),
            (
                "5. Entry criteria",
                [
                    (
                        "bullets",
                        [
                            "Docker PostgreSQL іске қосылған, миграциялар қолданылған",
                            "Backend /api/health = 200",
                            "Тест деректері (seed) жүктелген",
                            "Тест-кейстер дайын",
                        ],
                    )
                ],
            ),
            (
                "6. Exit criteria",
                [
                    (
                        "bullets",
                        [
                            "Жоспарланған тесттердің 100 % орындалды",
                            "Critical/Major ашық ақау жоқ",
                            "Coverage ≥ 80 %",
                            "50 VU кезінде p95 < 800 мс, қате < 1 %",
                            "ZAP High = 0",
                        ],
                    )
                ],
            ),
            (
                "7. Тоқтату және қайта бастау шарттары",
                [
                    "Орта қолжетімсіз болса немесе Critical ақау тестілеуді блоктаса — тоқтатылады; түзетуден кейін Retesting және Regression."
                ],
            ),
            (
                "8. Тәуекелдер",
                [
                    (
                        "table",
                        "Негізгі тәуекелдер",
                        ["Тәуекел", "Әсері", "Азайту"],
                        [
                            ["Қос брондау", "Critical", "FOR UPDATE + EXCLUDE, параллель тест"],
                            ["Жүктемеде ілініп қалу", "Critical", "BUG-003 түзетуі, stress тест"],
                            ["IDOR / RBAC", "Critical", "security тесттер"],
                            ["Баға қатесі", "High", "BVA, шешімдер кестесі"],
                        ],
                    )
                ],
            ),
            (
                "9. Нәтижелер (жеткізілімдер)",
                [
                    "Test_Cases.xlsx, pytest/Playwright/Newman есептері, өнімділік және қауіпсіздік есептері, Test Summary Report, Quality Assessment Report, 19 практикалық есеп."
                ],
            ),
        ],
    )
    doc_simple(
        "Test_Strategy",
        "TEST STRATEGY",
        [
            (
                "1. Тестілеу деңгейлері",
                [
                    ("image", "diagrams/test_pyramid.png", "Тест пирамидасы"),
                    "Unit — көп әрі жылдам; Integration — нақты PostgreSQL; System/E2E — толық сценарий; UI — пайдаланушы көзқарасы.",
                ],
            ),
            (
                "2. Тестілеу түрлері мен техникалары",
                [
                    (
                        "bullets",
                        [
                            "Black-box: EP, BVA (0/1/2/29/30/31 түн), шешімдер кестесі, күй ауысулары",
                            "White-box: statement, branch, condition, path coverage",
                            "Тәуекелге негізделген басымдық (p1–p3)",
                            "Регрессия: smoke → sanity → regression, Test Impact Analysis",
                        ],
                    )
                ],
            ),
            (
                "3. Автоматтандыру стратегиясы",
                [
                    "Барлық қайталанатын тексерулер автоматтандырылды; қолмен тестілеу UI/UX және зерттеу үшін қолданылды. CI-да әр коммитке pipeline."
                ],
            ),
            (
                "4. Орта және деректер",
                [
                    "Демо және тест дерекқорлары бөлінген; UI тесттері бөлек :8002/:5175 ортасында; жүктеме тек 127.0.0.1-ге."
                ],
            ),
            (
                "5. Ақауларды басқару",
                [
                    "Нақты ақаулар reports/real_defects_log.md және Bug Report-та; оқу ақаулары бөлек файлдарда/веткаларда."
                ],
            ),
            ("6. STLC", [("image", "diagrams/stlc.png", "STLC диаграммасы")]),
            ("7. CI/CD", [("image", "diagrams/cicd.png", "CI/CD диаграммасы")]),
        ],
    )
    doc_simple(
        "Bug_Report",
        "BUG REPORT",
        [
            (
                "1. Нақты ақаулар",
                [
                    (
                        "table",
                        "Нақты ақаулар (жүйені әзірлеу және тестілеу кезінде табылған)",
                        ["ID", "Тақырып", "Severity", "Күйі", "Түзету"],
                        [[d["id"], d["title"][:90], d["severity"], d["status"], d["fix"][:110]] for d in real],
                    )
                ],
            ),
            (
                "2. Оқу ақаулары",
                [
                    (
                        "table",
                        "Әдейі енгізілген оқу ақаулары",
                        ["ID", "Тақырып", "Орны", "Күйі"],
                        [
                            [d["id"], d["title"], d["module"], d["status"]]
                            for d in defects
                            if d["kind"] == "educational"
                        ],
                    )
                ],
            ),
            (
                "3. BUG-003 толық сипаттамасы",
                [
                    "Қадамдар: 1) backend :8000 (1 worker) іске қосу; 2) k6 run -e VUS=100 -e DURATION=60s; 3) /api/health тексеру.",
                    "Күтілген нәтиже: p95 < 800 мс, қате < 1 %. Нақты нәтиже (дейін): p95 = 60 с (k6 таймауты), 36 % қате; stress-тен кейін сервер мүлде жауап бермеді, PostgreSQL-да 40 сессия «idle in transaction».",
                    "Себебі: ағындар пулы (40) мен қосылымдар пулының (20+20) өзара блокталуы. Түзету: async get_db, транзакцияны ерте аяқтау, admission control (30), pool_timeout=5, 503 + Retry-After.",
                    "Retest: 100 VU / 20 с — 300 сұрау, p95 30 485 мс, 13,33 % қате → 4329 сұрау, p95 298 мс, 0 % қате. Регрессиялық тесттер: tests/integration/test_resilience.py.",
                    ("image", "charts/perf_bug003_before_after.png", "BUG-003: түзетуге дейін және кейін"),
                ],
            ),
        ],
    )
    doc_simple("RTM", "REQUIREMENTS TRACEABILITY MATRIX", [("RTM", [res_rtm])])
    doc_simple(
        "Diagrams",
        "ДИАГРАММАЛАР",
        [
            ("ER диаграммасы", [("image", "diagrams/er_diagram.png", "ER диаграммасы (14 кесте)")]),
            ("Архитектура", [("image", "diagrams/architecture.png", "Архитектуралық диаграмма")]),
            ("STLC", [("image", "diagrams/stlc.png", "STLC")]),
            ("CI/CD", [("image", "diagrams/cicd.png", "CI/CD")]),
            ("Security Architecture", [("image", "diagrams/security_architecture.png", "Қауіпсіздік архитектурасы")]),
            ("Брондау күйлері", [("image", "diagrams/booking_states.png", "State Transition")]),
            ("Прокси схемасы", [("image", "diagrams/proxy_scheme.png", "Browser → Proxy → Backend")]),
        ],
    )
    doc_simple(
        "Test_Summary_Report",
        "TEST SUMMARY REPORT",
        [
            ("1. Қорытынды көрсеткіштер", [res_pytest, res_coverage]),
            (
                "2. UI, API, өнімділік, қауіпсіздік",
                [
                    res_playwright,
                    lambda r: res_newman(r, ["api", "chain"]),
                    lambda r: res_perf(r, ("k6",)),
                    res_security,
                ],
            ),
            ("3. Ақаулар", [f"Нақты ақаулар саны: {len(real)}; олардың барлығының күйі Bug Report-та көрсетілген."]),
            (
                "4. Exit criteria бағалауы",
                [
                    f"Тесттер: {a.get('passed', NR)}/{a.get('total', NR)} өтті; coverage {tr.get('coverage_percent', NR)} %."
                ],
            ),
        ],
    )
    doc_simple(
        "Quality_Assessment_Report",
        "QUALITY ASSESSMENT REPORT",
        [
            (
                "1. ISO/IEC 25010 бойынша бағалау",
                [
                    (
                        "table",
                        "Сапа сипаттамалары және дәлелдер",
                        ["Сипаттама", "Метрика / дәлел", "Нәтиже"],
                        [
                            [
                                "Functional suitability",
                                "pytest + Playwright, RTM",
                                f"{a.get('passed', NR)}/{a.get('total', NR)} тест өтті",
                            ],
                            [
                                "Performance efficiency",
                                "k6 50 VU p95",
                                fmt(
                                    (load("performance/summary.json") or {})
                                    .get("runs", {})
                                    .get("k6_load_50", {})
                                    .get("p95_ms"),
                                    " мс",
                                ),
                            ],
                            [
                                "Reliability",
                                "BUG-003 түзетуі, recovery тексерісі",
                                "stress-тен кейін health = "
                                + str(
                                    (load("performance/summary.json") or {})
                                    .get("runs", {})
                                    .get("k6_stress", {})
                                    .get("recovery", {})
                                    .get("health_status", NR)
                                ),
                            ],
                            ["Security", "OWASP pytest, ZAP, Bandit, pip-audit", "Practice 12/19 есептерін қараңыз"],
                            [
                                "Maintainability",
                                "Ruff, mypy, Pylint, coverage",
                                f"coverage {tr.get('coverage_percent', NR)} %",
                            ],
                            ["Usability", "Playwright, қолмен чек-лист, 3 тіл", "Practice 10/16"],
                            [
                                "Compatibility",
                                "Playwright: Chromium, WebKit, Pixel 7, iPad; OpenAPI",
                                "51 өтті; Firefox — Not Run (қозғалтқыш іске қосылмады)",
                            ],
                            ["Portability", "Docker, docker-compose, CI", "Practice 14"],
                        ],
                    )
                ],
            ),
            (
                "2. Қорытынды",
                [
                    "QonaqHub функционалдық талаптарды толық орындайды; жүктеме тестілеуі нақты ақауды (BUG-003) анықтады, ол түзетіліп, қайта тексерілді. Қалған ашық ескертулер Bug Report пен қауіпсіздік есептерінде көрсетілген."
                ],
            ),
        ],
    )
    doc_simple(
        "Compliance_Table",
        "СӘЙКЕСТІК КЕСТЕСІ",
        [
            (
                "19 тапсырма",
                [
                    (
                        "table",
                        "Талаптарға сәйкестік",
                        ["№", "Тапсырма", "Күйі", "Файлдар", "Есеп"],
                        [
                            [r["n"], r["title"][:55], r["status"], ", ".join(r["present"]) or NR, r["report"]]
                            for r in comp
                        ],
                    )
                ],
            )
        ],
    )
    defense_docs()
    import build_theory  # theory answers are built together with the other documents

    build_theory.main()
    print("extra docs done")


def defense_docs() -> None:
    rep = Report()
    rep.title_page(
        TOP,
        "QonaqHub — Емтиханның 19 практикалық тапсырмасын қорғау",
        "Қорғауға арналған толық нұсқаулық",
        [f"{STUDENT}, {GROUP}"],
        str(date.today().year),
    )
    rep.toc()
    rep.h1("Жалпы дайындық")
    rep.bullets(
        [
            "START_MAC.command файлын екі рет басу (немесе Терминалда ./START_MAC.command) — PostgreSQL, backend :8000, QonaqHub :5173, QA Center :5174 іске қосылады.",
            "Браузерде http://localhost:5174/defense — Exam Defense Mode: тапсырма нөмірін (1–19) таңдаңыз.",
            "Сайт: http://localhost:5173 · Swagger: http://localhost:8000/docs · Grafana: http://localhost:3000 (docker compose --profile monitoring up -d).",
            "Тоқтату: STOP_MAC.command — тек QonaqHub іске қосқан процестерді тоқтатады.",
        ]
    )
    for t in TASKS:
        d = D[t["n"]]
        rep.h1(f"{t['n']}-тапсырма. {t['title']}")
        rep.rich(
            [
                ("Не ашу керек: ", True),
                (
                    f"QA Center → http://localhost:5174/tasks/{t['n']} ; Word есебі documentation/practices/Practice_{t['n']:02d}.docx",
                    False,
                ),
            ]
        )
        rep.rich([("Файлдар: ", True), (", ".join(c["path"] for c in t["code"]), False)])
        rep.rich([("Батырма: ", True), (", ".join(t.get("run", [])) or "құжат/кесте негізінде (батырма жоқ)", False)])
        rep.rich([("Команда: ", True), ("; ".join(d.get("commands", [])) or "—", False)])
        rep.rich([("Мағынасы: ", True), (t["goal"], False)])
        rep.rich(
            [("Код қалай жұмыс істейді: ", True), (" ".join(n for *_x, notes in d["code"] for n in notes[:1]), False)]
        )
        rep.rich([("Күтілетін нәтиже: ", True), (t["conclusion"], False)])
        rep.rich(
            [
                ("Нақты көрсеткіштер: ", True),
                ("QA Center «Нақты нәтижелер» блогы және Word есебінің 8-бөлімі (reports/ файлдарынан).", False),
            ]
        )
        rep.rich([("Қалай түсіндіру керек: ", True), (t["defense"], False)])
        for q in t["questions"]:
            rep.rich([("Сұрақ: ", True), (q["q"], False)])
            rep.rich([("Жауап: ", True), (q["a"], False)])
    rep.save(DOCS / "Exam_Defense.docx")
    cs = Report()
    cs.p("QonaqHub — қысқа шпаргалка", align="center", bold=True, size=16, indent=False)
    cs.table(
        "Адрестер мен командалар",
        ["Не", "Қайда"],
        [
            ["Сайт", "http://localhost:5173"],
            ["QA Center", "http://localhost:5174 (/defense)"],
            ["Swagger", "http://localhost:8000/docs"],
            ["Grafana", "http://localhost:3000"],
            ["Барлық тест", "python RUN_ALL_TESTS.py"],
            ["UI тест", "cd tests/ui && npx playwright test"],
            ["Newman", "python postman/run_newman.py"],
            ["Жүктеме", "python performance/run_performance.py k6"],
            ["ZAP", "python security/run_zap.py baseline"],
            ["Демо кіру", "admin@qonaqhub.kz / aigerim@qonaqhub.kz (құпиясөздер README-де)"],
        ],
    )
    cs.table(
        "19 тапсырма — бір жолдан",
        ["№", "Негізгі ой"],
        [[t["n"], t["short"] + " — " + t["defense"].split(".")[0] + "."] for t in TASKS],
        size=10,
    )
    cs.save(DOCS / "Cheat_Sheet.docx")


if __name__ == "__main__":
    main()
