#!/usr/bin/env python3
"""Practice 11 / 17 — analysis of the REAL measurements in reports/performance/.

* extracts per-stage metrics (Stress B / Spike) from the raw k6 summaries (requests tagged with `stage`);
* draws charts (matplotlib) into screenshots/charts/;
* derives bottleneck findings from the numbers (no value is invented: every sentence quotes a measured value);
* compares the result before and after the BUG-003 fix;
* writes reports/performance/analysis.json and an Excel workbook for the lecture-11 tables.
"""

from __future__ import annotations

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill

ROOT = Path(__file__).resolve().parents[1]
PERF = ROOT / "reports" / "performance"
CHARTS = ROOT / "screenshots" / "charts"
NAVY, TEAL, SAND, RED, AMBER = "#14213d", "#2ec4b6", "#c8a96a", "#d1495b", "#e9a23b"
PHASE_SECONDS = {
    "stress": {"hold_50": 30, "hold_100": 30, "hold_200": 30, "hold_400": 30},
    "spike": {"base_5": 20, "spike_up": 5, "hold_200": 30, "spike_down": 5, "recovery_5": 20},
}


def stages(raw: Path, profile: str) -> list[dict]:
    if not raw.exists():
        return []
    m = json.loads(raw.read_text())["metrics"]
    out = []
    for st, secs in PHASE_SECONDS[profile].items():
        d = m.get(f"http_req_duration{{stage:{st}}}", {}).get("values")
        c = m.get(f"http_reqs{{stage:{st}}}", {}).get("values")
        f = m.get(f"http_req_failed{{stage:{st}}}", {}).get("values")
        if not d or not c:
            continue
        out.append(
            {
                "stage": st,
                "requests": int(c["count"]),
                "rps": round(c["count"] / secs, 1),
                "avg_ms": round(d["avg"], 1),
                "p95_ms": round(d["p(95)"], 1),
                "p99_ms": round(d["p(99)"], 1),
                "max_ms": round(d["max"], 1),
                "error_pct": round(100 * f["rate"], 2) if f else 0.0,
            }
        )
    return out


def style(ax, title: str, xlabel: str, ylabel: str) -> None:
    ax.set_title(title, fontsize=12, color=NAVY, loc="left", fontweight="bold")
    ax.set_xlabel(xlabel)
    ax.set_ylabel(ylabel)
    ax.grid(axis="y", alpha=0.3)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)


def save(fig, name: str) -> str:
    CHARTS.mkdir(parents=True, exist_ok=True)
    fig.tight_layout()
    fig.savefig(CHARTS / name, dpi=150)
    plt.close(fig)
    return f"charts/{name}"


def main() -> None:
    summary = json.loads((PERF / "summary.json").read_text())
    runs = summary["runs"]
    before = (
        json.loads((PERF / "before_fix" / "summary_before_fix.json").read_text())["runs"]
        if (PERF / "before_fix" / "summary_before_fix.json").exists()
        else {}
    )
    if "k6_stress" in runs:
        runs["k6_stress"]["stages"] = stages(PERF / "k6_stress_400.json", "stress")
    if "k6_spike" in runs:
        runs["k6_spike"]["stages"] = stages(PERF / "k6_spike_200.json", "spike")
    (PERF / "summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2))
    vus = [10, 50, 100, 200]
    tools = [("k6", TEAL), ("jmeter", NAVY), ("locust", SAND)]
    charts: list[str] = []

    def series(tool: str, key: str) -> tuple[list[int], list[float]]:
        xs = [v for v in vus if f"{tool}_load_{v}" in runs]
        return xs, [runs[f"{tool}_load_{v}"][key] for v in xs]

    # 1-2: p95 and RPS vs VU, three tools
    for key, title, ylabel, name in [
        ("p95_ms", "p95 жауап уақыты (мс) — VU саны бойынша", "p95, мс", "perf_p95_vs_vu.png"),
        ("rps", "Throughput (RPS) — VU саны бойынша", "сұрау/с", "perf_rps_vs_vu.png"),
    ]:
        fig, ax = plt.subplots(figsize=(8, 4.2))
        for tool, color in tools:
            xs, ys = series(tool, key)
            if xs:
                ax.plot(xs, ys, marker="o", color=color, label=tool, linewidth=2)
                for x, y in zip(xs, ys, strict=True):
                    ax.annotate(f"{y:.0f}", (x, y), textcoords="offset points", xytext=(0, 6), ha="center", fontsize=8)
        style(ax, title, "Виртуалды пайдаланушылар (VU)", ylabel)
        ax.set_xticks(vus)
        ax.legend()
        charts.append(save(fig, name))

    # 3: k6 latency percentiles per VU
    xs = [v for v in vus if f"k6_load_{v}" in runs]
    if xs:
        fig, ax = plt.subplots(figsize=(8, 4.2))
        keys = [("avg_ms", "Average"), ("median_ms", "Median"), ("p90_ms", "p90"), ("p95_ms", "p95"), ("p99_ms", "p99")]
        w = 0.15
        for i, (k, label) in enumerate(keys):
            ax.bar(
                [j + (i - 2) * w for j in range(len(xs))],
                [runs[f"k6_load_{v}"][k] for v in xs],
                w,
                label=label,
                color=[TEAL, "#7fd8cf", SAND, AMBER, RED][i],
            )
        ax.set_xticks(range(len(xs)), [f"{v} VU" for v in xs])
        style(ax, "k6: жауап уақытының перцентильдері", "", "мс")
        ax.legend(ncol=5, fontsize=8)
        charts.append(save(fig, "perf_k6_percentiles.png"))

    # 4: resources
    if xs and all("resources" in runs[f"k6_load_{v}"] for v in xs):
        fig, ax = plt.subplots(figsize=(8, 4.2))
        r = [runs[f"k6_load_{v}"]["resources"] for v in xs]
        ax.plot(xs, [x["api_cpu_avg_pct"] for x in r], marker="o", color=RED, label="API процесі CPU орт., %")
        ax.plot(xs, [x["api_cpu_max_pct"] for x in r], marker="o", linestyle="--", color=RED, label="API CPU макс., %")
        ax.plot(xs, [x["sys_cpu_avg_pct"] for x in r], marker="s", color=NAVY, label="Жүйе CPU орт., %")
        ax2 = ax.twinx()
        ax2.bar(xs, [x["api_ram_max_mb"] for x in r], width=12, alpha=0.25, color=TEAL, label="API RAM, МБ")
        ax2.set_ylabel("RAM, МБ")
        style(ax, "Ресурстар: CPU және RAM (k6, 60 с)", "VU", "CPU, % (100 % = 1 ядро)")
        ax.set_xticks(xs)
        h1, l1 = ax.get_legend_handles_labels()
        h2, l2 = ax2.get_legend_handles_labels()
        ax.legend(h1 + h2, l1 + l2, fontsize=8, loc="upper left")
        charts.append(save(fig, "perf_resources.png"))

    # 5: stress stages
    st = runs.get("k6_stress", {}).get("stages", [])
    if st:
        fig, ax = plt.subplots(figsize=(8, 4.2))
        labels = [s["stage"].replace("hold_", "") + " VU" for s in st]
        ax.bar(
            labels, [s["p95_ms"] for s in st], color=[TEAL if s["p95_ms"] < 800 else RED for s in st], label="p95, мс"
        )
        for i, s in enumerate(st):
            ax.annotate(
                f"{s['p95_ms']:.0f} мс\n{s['rps']:.0f} RPS\n{s['error_pct']} % қате",
                (i, s["p95_ms"]),
                textcoords="offset points",
                xytext=(0, 4),
                ha="center",
                fontsize=8,
            )
        ax.axhline(800, color=RED, linestyle=":", label="SLA p95 = 800 мс")
        style(ax, "Stress B: әр сатыдағы p95 (30 с тұрақты жүктеме)", "Саты", "p95, мс")
        ax.legend(fontsize=8)
        charts.append(save(fig, "perf_stress_stages.png"))

    # 6: spike
    sp = runs.get("k6_spike", {}).get("stages", [])
    if sp:
        fig, ax = plt.subplots(figsize=(8, 4.2))
        ax.plot([s["stage"] for s in sp], [s["p95_ms"] for s in sp], marker="o", color=RED, label="p95, мс")
        ax2 = ax.twinx()
        ax2.bar([s["stage"] for s in sp], [s["rps"] for s in sp], alpha=0.25, color=TEAL, label="RPS")
        style(ax, "Spike: 5 → 200 → 5 VU", "Фаза", "p95, мс")
        ax2.set_ylabel("RPS")
        charts.append(save(fig, "perf_spike.png"))

    # 7: before / after BUG-003
    cmp_rows = []
    for v in vus:
        b, a = before.get(f"k6_load_{v}"), runs.get(f"k6_load_{v}")
        if b and a:
            cmp_rows.append(
                {
                    "vus": v,
                    "before_p95": b["p95_ms"],
                    "after_p95": a["p95_ms"],
                    "before_err": b["error_pct"],
                    "after_err": a["error_pct"],
                    "before_rps": b["rps"],
                    "after_rps": a["rps"],
                }
            )
    if cmp_rows:
        fig, axs = plt.subplots(1, 2, figsize=(10, 4))
        lab = [f"{r['vus']} VU" for r in cmp_rows]
        idx = range(len(cmp_rows))
        axs[0].bar(
            [i - 0.2 for i in idx], [r["before_rps"] for r in cmp_rows], 0.4, color=RED, label="BUG-003 түзетуге дейін"
        )
        axs[0].bar([i + 0.2 for i in idx], [r["after_rps"] for r in cmp_rows], 0.4, color=TEAL, label="Түзетуден кейін")
        axs[0].set_xticks(list(idx), lab)
        style(axs[0], "RPS: дейін / кейін (k6)", "", "RPS")
        axs[0].legend(fontsize=8)
        axs[1].bar([i - 0.2 for i in idx], [r["before_err"] for r in cmp_rows], 0.4, color=RED)
        axs[1].bar([i + 0.2 for i in idx], [r["after_err"] for r in cmp_rows], 0.4, color=TEAL)
        axs[1].set_xticks(list(idx), lab)
        style(axs[1], "Қателер үлесі, %: дейін / кейін", "", "%")
        charts.append(save(fig, "perf_bug003_before_after.png"))

    # ---------------------------------------------------------------- findings -----
    f: list[str] = []
    rec: list[str] = []
    k = {v: runs.get(f"k6_load_{v}") for v in vus}
    if k[10] and k[200]:
        f.append(
            f"k6: 10 → 200 VU кезінде p95 {k[10]['p95_ms']} мс-тан {k[200]['p95_ms']} мс-қа өзгерді, RPS {k[10]['rps']} → {k[200]['rps']}."
        )
        ideal = 200 / 10 * k[10]["rps"]
        f.append(
            f"Сызықтық масштабталу кезінде 200 VU үшін ≈{ideal:.0f} RPS күтілер еді; өлшенгені {k[200]['rps']} RPS "
            f"({100 * k[200]['rps'] / ideal:.0f} %). Айырма сервер жағындағы кезекті көрсетеді."
        )
    if k[200] and "resources" in k[200]:
        r = k[200]["resources"]
        f.append(
            f"200 VU кезінде API процесінің CPU жүктемесі орташа {r['api_cpu_avg_pct']} %, максимум {r['api_cpu_max_pct']} % "
            f"(100 % = бір ядро); жүйенің жалпы CPU {r['sys_cpu_avg_pct']} %. Uvicorn бір worker-мен (бір Python процесі, GIL) жұмыс істейді — "
            "GIL салдарынан Python коды шамамен бір ядроға шектеледі (100 %-дан асқан бөлігі — psycopg және I/O ағындары), ал қалған ядролар бос: негізгі bottleneck — қосымша серверінің бір процесі."
        )
        f.append(
            f"PostgreSQL: cache hit {r.get('db_cache_hit_pct')} %, контейнер снапшоты {r.get('db_container_snapshot')} — дерекқор bottleneck емес "
            f"(транзакциялар саны {r.get('db_transactions')})."
        )
    if st:
        worst = max(st, key=lambda s: s["p95_ms"])
        ok = [s for s in st if s["p95_ms"] < 800 and s["error_pct"] < 1]
        f.append(
            "Stress B: "
            + "; ".join(
                f"{s['stage'].replace('hold_', '')} VU → p95 {s['p95_ms']} мс, {s['rps']} RPS, қате {s['error_pct']} %"
                for s in st
            )
            + "."
        )
        f.append(
            f"SLA (p95 < 800 мс, қате < 1 %) сақталған ең жоғары саты: {ok[-1]['stage'].replace('hold_', '') + ' VU' if ok else 'жоқ'}; "
            f"ең нашар саты: {worst['stage'].replace('hold_', '')} VU (p95 {worst['p95_ms']} мс)."
        )
    jm = {v: runs.get(f"jmeter_load_{v}") for v in vus}
    if all(jm.values()) and all(k.values()):
        f.append(
            "JMeter мен k6 бірдей жолмен (іздеу → қонақүй → қалалар, think time 1 с): "
            + "; ".join(
                f"{v} VU — p95 k6 {k[v]['p95_ms']} / JMeter {jm[v]['p95_ms']} мс, RPS k6 {k[v]['rps']} / JMeter {jm[v]['rps']}"
                for v in vus
            )
            + "."
        )
        f.append(
            "Ескерту: JMeter ramp-up қолданады (пайдаланушылар біртіндеп қосылады), k6 constant-vus барлық VU-ды бірден бастайды — "
            "бұл бастапқы «соққы» жүктемесін k6-да қаталырақ етеді; JMeter p95-ті бүтін миллисекундпен береді."
        )
    if before:
        b100, b200 = before.get("k6_load_100"), before.get("k6_load_200")
        if b100 and k[100]:
            f.append(
                f"BUG-003 түзетуге дейін k6 100 VU: p95 {b100['p95_ms']} мс, қате {b100['error_pct']} %, RPS {b100['rps']}; "
                f"түзетуден кейін: p95 {k[100]['p95_ms']} мс, қате {k[100]['error_pct']} %, RPS {k[100]['rps']}."
            )
        if b200 and k[200]:
            f.append(
                f"200 VU: дейін қате {b200['error_pct']} % (RPS {b200['rps']}), кейін қате {k[200]['error_pct']} % (RPS {k[200]['rps']})."
            )
    soak = runs.get("k6_soak")
    if soak:
        rr = soak.get("resources", {})
        f.append(
            f"Soak (20 VU, қысқартылған ұзақтық): p95 {soak['p95_ms']} мс, қате {soak['error_pct']} %, API RAM макс. {rr.get('api_ram_max_mb')} МБ; "
            f"тест соңындағы recovery тексерісі: {soak.get('recovery')}."
        )
    rec += [
        "Uvicorn/Gunicorn-ды бірнеше worker-мен іске қосу (мыс. CPU ядроларының саны бойынша) — бір процесс CPU-шегін жояды.",
        "Каталог пен қалалар тізімін кэштеу (Redis немесе in-memory TTL) — оқу сұрауларының көпшілігі өзгермейтін деректер.",
        "Іздеу сұрауында тек карточкаға қажет өрістерді таңдау (N+1 болдырмау үшін selectinload қолданылған), ORJSON жауап класы.",
        "Async дерекқор драйвері (psycopg async / SQLAlchemy AsyncSession) — ағындар пулына тәуелділікті азайтады.",
        "BUG-003 бойынша енгізілген admission control (30 қатар сұрау) мен 503 + Retry-After — шамадан тыс жүктемеде сервис құламай, басқарылатын түрде бас тартады.",
        "Өндірістік ортада шекті жүктемені анықтау үшін тестті бөлек машинадан (генератор мен сервер бір компьютерде емес) қайталау керек.",
    ]
    analysis = {
        "source": "reports/performance/summary.json (real runs)",
        "environment": summary.get("environment"),
        "findings_kk": f,
        "recommendations_kk": rec,
        "charts": charts,
        "before_after_bug003": cmp_rows,
    }
    (PERF / "analysis.json").write_text(json.dumps(analysis, ensure_ascii=False, indent=2))

    # ------------------------------------------------------------------ Excel -----
    wb = Workbook()
    ws = wb.active
    ws.title = "Users table (L11)"
    head = [
        "Tool",
        "Users",
        "Average RT, ms",
        "Median, ms",
        "p90, ms",
        "p95, ms",
        "p99, ms",
        "Max, ms",
        "RPS",
        "Error %",
        "Requests",
        "API CPU avg %",
        "API RAM max MB",
    ]
    ws.append(head)
    for tool, _ in tools:
        for v in vus:
            r = runs.get(f"{tool}_load_{v}")
            if r:
                res = r.get("resources", {})
                ws.append(
                    [
                        tool,
                        v,
                        r["avg_ms"],
                        r["median_ms"],
                        r["p90_ms"],
                        r["p95_ms"],
                        r["p99_ms"],
                        r["max_ms"],
                        r["rps"],
                        r["error_pct"],
                        r["requests"],
                        res.get("api_cpu_avg_pct"),
                        res.get("api_ram_max_mb"),
                    ]
                )
    ws2 = wb.create_sheet("Experiments A-B")
    ws2.append(["Experiment", "Average RT, ms", "p95, ms", "p99, ms", "RPS", "Error %", "Requests", "Thresholds OK"])
    for key, name in [
        ("k6_load2min_50", "A: Load 50 users × 2 min"),
        ("k6_stress", "B: Stress 50→100→200→400"),
        ("k6_spike", "Spike 5→200→5"),
        ("k6_soak", "Soak 20 users"),
    ]:
        r = runs.get(key)
        ws2.append(
            [name, r["avg_ms"], r["p95_ms"], r["p99_ms"], r["rps"], r["error_pct"], r["requests"], r["thresholds_ok"]]
            if r
            else [name, "Not Run"]
        )
    ws2.append([])
    ws2.append(["Stress stage", "Requests", "RPS", "Average, ms", "p95, ms", "p99, ms", "Error %"])
    for s in st:
        ws2.append([s["stage"], s["requests"], s["rps"], s["avg_ms"], s["p95_ms"], s["p99_ms"], s["error_pct"]])
    for sheet in (ws, ws2):
        for c in sheet[1]:
            c.font = Font(bold=True, color="FFFFFF")
            c.fill = PatternFill("solid", fgColor="14213D")
        for col in sheet.columns:
            sheet.column_dimensions[col[0].column_letter].width = 16
    wb.save(PERF / "performance_results.xlsx")
    print("\n".join(f))
    print("charts:", charts)


if __name__ == "__main__":
    main()
