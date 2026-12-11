// Result widgets. Every value is read from a real report file; a missing file is shown as "Not Run".
import { useEffect, useState } from "react";
import {
  Bar, BarChart, CartesianGrid, Cell, Legend, Line, LineChart, Pie, PieChart, ResponsiveContainer, Tooltip, XAxis, YAxis,
} from "recharts";
import { get, num, pct, when, NOT_RUN, MANUAL, type Dashboard, type J } from "./api";
import { Badge, Card, Kpi, NotRun, Table } from "./ui";

const C = { navy: "#14213d", teal: "#2ec4b6", sand: "#d9c5a0", red: "#d1495b", amber: "#e9a23b", grey: "#8d99ae", blue: "#3d5a80" };
const SUITE_KK: Record<string, string> = {
  unit: "Unit", integration: "Integration", system: "System", acceptance: "Acceptance", api: "API", security: "Security",
  regression: "Regression", all_with_coverage: "Барлығы (coverage)",
};

export function useReport(path: string): [J, boolean] {
  const [d, setD] = useState<J>(null);
  const [done, setDone] = useState(false);
  useEffect(() => {
    fetch(path).then((r) => (r.ok ? r.json() : null)).then(setD).catch(() => setD(null)).finally(() => setDone(true));
  }, [path]);
  return [d, done];
}

export function useDashboard(): Dashboard | null {
  const [d, setD] = useState<Dashboard | null>(null);
  useEffect(() => {
    get<Dashboard>("/api/dashboard").then(setD).catch(() => setD(null));
  }, []);
  return d;
}

// ------------------------------------------------------------------ pytest -----
export function PytestSuites({ d, only }: { d: Dashboard; only?: string[] }) {
  const p = d.pytest;
  if (!p) return <NotRun what="pytest әлі іске қосылмаған" how="python RUN_ALL_TESTS.py" />;
  const rows = Object.entries(p.suites as Record<string, J>)
    .filter(([k]) => !only || only.includes(k))
    .map(([k, s]) => [SUITE_KK[k] ?? k, s.total, s.passed, s.failed, s.skipped, `${s.time_s} с`, <Badge s={s.failed ? "failed" : "passed"} />,
      <a href={`/reports/pytest/${k === "all_with_coverage" ? "all" : k}.html`} target="_blank">HTML</a>]);
  return (
    <>
      <Table cols={["Жиын", "Барлығы", "Өтті", "Құлады", "Өткізілді", "Уақыт", "Нәтиже", "Есеп"]} rows={rows} />
      <p className="muted small">Соңғы іске қосу: {when(p.generated_at)} · Python {p.python} · coverage {pct(p.coverage_percent, 2)}</p>
    </>
  );
}

export function HistoryChart({ d }: { d: Dashboard }) {
  if (!d.history.length) return <NotRun what="Іске қосу тарихы жоқ" />;
  const data = d.history.map((h, i) => ({ ...h, run: `#${i + 1}` }));
  return (
    <ResponsiveContainer width="100%" height={220}>
      <LineChart data={data}>
        <CartesianGrid strokeDasharray="3 3" stroke="#e6e1d6" />
        <XAxis dataKey="run" />
        <YAxis yAxisId="l" />
        <YAxis yAxisId="r" orientation="right" domain={[0, 100]} unit="%" />
        <Tooltip />
        <Legend />
        <Line yAxisId="l" dataKey="total" name="Тесттер саны" stroke={C.navy} />
        <Line yAxisId="l" dataKey="passed" name="Өтті" stroke={C.teal} />
        <Line yAxisId="r" dataKey="rate" name="Pass rate %" stroke={C.amber} />
      </LineChart>
    </ResponsiveContainer>
  );
}

export function CoverageTable({ d, limit }: { d: Dashboard; limit?: number }) {
  const files = Object.entries((d.pytest?.coverage_by_file ?? {}) as Record<string, number>).sort((a, b) => a[1] - b[1]);
  if (!files.length) return <NotRun what="Coverage есебі жоқ" how="python RUN_ALL_TESTS.py" />;
  const data = files.slice(0, limit ?? files.length).map(([f, v]) => ({ file: f.replace("app/", ""), v }));
  return (
    <>
      <ResponsiveContainer width="100%" height={Math.max(220, data.length * 22)}>
        <BarChart data={data} layout="vertical" margin={{ left: 120 }}>
          <CartesianGrid strokeDasharray="3 3" stroke="#e6e1d6" />
          <XAxis type="number" domain={[0, 100]} unit="%" />
          <YAxis type="category" dataKey="file" width={200} tick={{ fontSize: 11 }} />
          <Tooltip />
          <Bar dataKey="v" name="Coverage %">
            {data.map((x) => <Cell key={x.file} fill={x.v >= 90 ? C.teal : x.v >= 80 ? C.amber : C.red} />)}
          </Bar>
        </BarChart>
      </ResponsiveContainer>
      <p className="small">
        Жалпы coverage (statement + branch): <b>{pct(d.pytest?.coverage_percent, 2)}</b> · Quality Gate межесі: 80 % ·{" "}
        <a href="/reports/coverage/html/index.html" target="_blank">Coverage HTML ашу</a>
      </p>
    </>
  );
}

// -------------------------------------------------------------- playwright -----
export function PlaywrightResult({ d }: { d: Dashboard }) {
  const p = d.playwright;
  if (!p) return <NotRun what="Playwright тесттері әлі іске қосылмаған" how="cd tests/ui && npx playwright test" />;
  const rows = Object.entries(p.projects as Record<string, J>).map(([k, v]) => [k, v.passed, v.failed, v.skipped, <Badge s={v.failed ? "failed" : "passed"} />]);
  return (
    <>
      <div className="kpis">
        <Kpi label="Өтті" value={p.expected} tone="ok" />
        <Kpi label="Құлады" value={p.unexpected} tone={p.unexpected ? "bad" : "ok"} />
        <Kpi label="Flaky" value={p.flaky} />
        <Kpi label="Ұзақтығы" value={num((p.duration_ms ?? 0) / 1000, "с", 1)} />
      </div>
      <Table cols={["Жоба (браузер/құрылғы)", "Өтті", "Құлады", "Өткізілді*", "Нәтиже"]} rows={rows} />
      <p className="muted small">
        * Өткізілген: бейімделгіштік тесті тек mobile/tablet жобаларында, қалғандары тек desktop браузерлерде орындалады. Іске қосылған уақыты: {when(p.started)} ·{" "}
        <a href="/reports/playwright/html/index.html" target="_blank">Playwright HTML есебі</a>
      </p>
    </>
  );
}

// ----------------------------------------------------------------- newman -----
export function NewmanResult({ d, which }: { d: Dashboard; which?: string[] }) {
  const n = d.newman;
  if (!n) return <NotRun what="Newman іске қосылмаған" how="python postman/run_newman.py" />;
  const rows = Object.entries(n.runs as Record<string, J>)
    .filter(([k]) => !which || which.includes(k))
    .map(([k, r]) => [k, r.collection, r.requests, r.assertions, r.assertions_failed, num(r.avg_response_ms, "мс", 1),
      <Badge s={k === "failure" ? `${r.assertions_failed} failed (expected)` : r.assertions_failed ? "failed" : "passed"} />,
      <a href={`/reports/postman/${k}.html`} target="_blank">HTML</a>]);
  return (
    <>
      <Table cols={["Іске қосу", "Коллекция", "Сұраулар", "Assertions", "Құлаған", "Орташа уақыт", "Нәтиже", "Есеп"]} rows={rows} />
      <p className="muted small">Орындалған уақыты: {when(n.executed_at)} · baseUrl {n.base_url}</p>
    </>
  );
}

export function NewmanFailures({ d }: { d: Dashboard }) {
  const f = d.newman?.runs?.failure;
  if (!f) return <NotRun what="Қате талдау коллекциясы іске қосылмаған" />;
  return <Table cols={["Сұрау", "Тест", "Қате хабарламасы"]} rows={f.failures.map((x: J) => [x.request, x.test, <code>{x.message}</code>])} />;
}

export function DbIntegrity() {
  const [d, done] = useReport("/reports/postman/db_integrity.json");
  if (!done) return null;
  if (!d) return <NotRun what="PostgreSQL тұтастық тексеруі орындалмаған" how="python postman/run_newman.py chain" />;
  return (
    <>
      <p className="small">booking_id = {d.booking_id}, user_id = {d.user_id} · өтті {d.passed}, құлады {d.failed}</p>
      <Table cols={["Тексеру", "Нәтиже", "Дерек"]} rows={d.checks.map((c: J) => [c.check, <Badge s={c.result} />, <code>{JSON.stringify(c.detail)}</code>])} />
    </>
  );
}

// ------------------------------------------------------------ performance -----
function perfRows(runs: Record<string, J>, prefix: string) {
  return Object.entries(runs).filter(([k]) => k.startsWith(prefix)).map(([, r]) => r).sort((a, b) => a.vus - b.vus);
}

export function PerfTable({ d, tool }: { d: Dashboard; tool: "k6" | "jmeter" | "locust" }) {
  const runs = d.performance?.runs;
  if (!runs) return <NotRun what="Жүктеме тесттері іске қосылмаған" how="python performance/run_performance.py all" />;
  const rows = perfRows(runs, `${tool}_load_`).map((r) => [r.vus, num(r.avg_ms, "мс", 1), num(r.median_ms, "мс", 1), num(r.p90_ms, "мс", 1),
    num(r.p95_ms, "мс", 1), num(r.p99_ms, "мс", 1), num(r.rps, "", 1), `${r.error_pct} %`, num(r.requests),
    r.resources ? `${r.resources.api_cpu_avg_pct}% / ${r.resources.api_cpu_max_pct}%` : NOT_RUN, r.resources ? `${r.resources.api_ram_max_mb} МБ` : NOT_RUN]);
  return <Table cols={["VU", "Average", "Median", "p90", "p95", "p99", "RPS", "Error %", "Сұраулар", "API CPU орт/макс", "API RAM"]} rows={rows} empty={`${tool} нәтижесі жоқ`} />;
}

export function PerfCompareChart({ d, metric, label }: { d: Dashboard; metric: string; label: string }) {
  const runs = d.performance?.runs;
  if (!runs) return <NotRun what="Жүктеме нәтижелері жоқ" />;
  const data = [10, 50, 100, 200].map((v) => ({
    vus: `${v} VU`,
    k6: runs[`k6_load_${v}`]?.[metric],
    JMeter: runs[`jmeter_load_${v}`]?.[metric],
    Locust: runs[`locust_load_${v}`]?.[metric],
  }));
  return (
    <ResponsiveContainer width="100%" height={240}>
      <BarChart data={data}>
        <CartesianGrid strokeDasharray="3 3" stroke="#e6e1d6" />
        <XAxis dataKey="vus" />
        <YAxis />
        <Tooltip />
        <Legend />
        <Bar dataKey="k6" name={`k6 ${label}`} fill={C.teal} />
        <Bar dataKey="JMeter" name={`JMeter ${label}`} fill={C.navy} />
        <Bar dataKey="Locust" name={`Locust ${label}`} fill={C.sand} />
      </BarChart>
    </ResponsiveContainer>
  );
}

export function PerfExperiments({ d }: { d: Dashboard }) {
  const runs = d.performance?.runs;
  if (!runs) return <NotRun what="Эксперименттер іске қосылмаған" />;
  const exps: [string, string][] = [["k6_load2min_50", "Load A: 50 VU × 2 мин"], ["k6_stress", "Stress B: 50→100→200→400"],
    ["k6_spike", "Spike: 5→200→5"], ["k6_soak", "Soak: 20 VU (қысқартылған)"]];
  const rows = exps.map(([k, name]) => {
    const r = runs[k];
    return r ? [name, num(r.avg_ms, "мс", 1), num(r.p95_ms, "мс", 1), num(r.p99_ms, "мс", 1), num(r.rps, "", 1), `${r.error_pct} %`, num(r.requests),
      <Badge s={r.thresholds_ok ? "passed" : "failed"} />] : [name, NOT_RUN, "", "", "", "", "", <Badge s={NOT_RUN} />];
  });
  const stages = runs.k6_stress?.stages as J[] | undefined;
  return (
    <>
      <Table cols={["Эксперимент", "Average", "p95", "p99", "RPS", "Error %", "Сұраулар", "Thresholds"]} rows={rows} />
      {stages && (
        <>
          <h4>Stress B — әр сатыдағы p95 (тұрақты ұстау фазалары)</h4>
          <Table cols={["Саты", "p95", "Average", "RPS", "Error %", "Сұраулар"]}
            rows={stages.map((s) => [s.stage, num(s.p95_ms, "мс", 1), num(s.avg_ms, "мс", 1), num(s.rps, "", 1), `${s.error_pct} %`, num(s.requests)])} />
          <ResponsiveContainer width="100%" height={220}>
            <LineChart data={stages}>
              <CartesianGrid strokeDasharray="3 3" stroke="#e6e1d6" />
              <XAxis dataKey="stage" />
              <YAxis yAxisId="l" unit=" мс" />
              <YAxis yAxisId="r" orientation="right" />
              <Tooltip />
              <Legend />
              <Line yAxisId="l" dataKey="p95_ms" name="p95, мс" stroke={C.red} />
              <Line yAxisId="r" dataKey="rps" name="RPS" stroke={C.teal} />
            </LineChart>
          </ResponsiveContainer>
        </>
      )}
    </>
  );
}

export function Bottleneck() {
  const [a, done] = useReport("/reports/performance/analysis.json");
  if (!done) return null;
  if (!a) return <NotRun what="Bottleneck талдауы әлі жасалмаған" how="python performance/analyze_performance.py" />;
  return (
    <>
      <ul className="findings">{a.findings_kk.map((f: string, i: number) => <li key={i}>{f}</li>)}</ul>
      <h4>Ұсыныстар</h4>
      <ul>{a.recommendations_kk.map((f: string, i: number) => <li key={i}>{f}</li>)}</ul>
      <div className="shots">
        {(a.charts as string[]).map((c) => (
          <figure key={c}><img src={`/screenshots/${c}`} alt={c} /><figcaption>{c.split("/").pop()}</figcaption></figure>
        ))}
      </div>
    </>
  );
}

// --------------------------------------------------------------- security -----
export function SecurityResult({ d }: { d: Dashboard }) {
  const s = d.security;
  const st = d.static?.after ?? d.static?.before;
  const zap = s?.zap_baseline?.baseline;
  const api = s?.zap_api;
  const suites = d.pytest?.suites?.security;
  const alerts: J[] = [...(zap?.alerts ?? []), ...(s?.zap_baseline?.baseline_docs?.alerts ?? []), ...(api?.alerts ?? [])];
  const byRisk: Record<string, number> = {};
  alerts.forEach((a) => (byRisk[a.risk] = (byRisk[a.risk] ?? 0) + 1));
  const pie = Object.entries(byRisk).map(([name, value]) => ({ name, value }));
  const colors: Record<string, string> = { High: C.red, Medium: C.amber, Low: C.sand, Informational: C.grey };
  return (
    <>
      <div className="kpis">
        <Kpi label="OWASP pytest" value={suites ? `${suites.passed}/${suites.total}` : NOT_RUN} tone={suites?.failed ? "bad" : "ok"} />
        <Kpi label="ZAP High" value={zap ? (zap.high ?? 0) + (api?.high ?? 0) : NOT_RUN} tone={zap && !(zap.high + (api?.high ?? 0)) ? "ok" : "bad"} />
        <Kpi label="ZAP ескертулер" value={zap ? alerts.length : NOT_RUN} />
        <Kpi label="Bandit (SAST)" value={st ? st.bandit.issues : NOT_RUN} hint={st ? JSON.stringify(st.bandit.by_severity) : undefined} />
        <Kpi label="pip-audit (SCA)" value={st?.pip_audit?.vulnerabilities ?? NOT_RUN} hint={st?.pip_audit ? `${st.pip_audit.packages} пакет` : undefined} />
      </div>
      {pie.length > 0 && (
        <ResponsiveContainer width="100%" height={220}>
          <PieChart>
            <Pie data={pie} dataKey="value" nameKey="name" outerRadius={80} label>
              {pie.map((p) => <Cell key={p.name} fill={colors[p.name] ?? C.blue} />)}
            </Pie>
            <Tooltip />
            <Legend />
          </PieChart>
        </ResponsiveContainer>
      )}
      <Table cols={["Ескерту (ZAP)", "Тәуекел", "CWE", "Даналар", "Сайт", "Ұсыныс"]}
        rows={alerts.map((a) => [a.name, <Badge s={a.risk} />, a.cweid, a.count, a.site, <span className="small">{a.solution.slice(0, 160)}</span>])}
        empty="ZAP есебі жоқ (python security/run_zap.py baseline)" />
      {st && (
        <Table cols={["Bandit ереже", "Ауырлық", "Файл", "Жол", "Сипаттама"]}
          rows={st.bandit.top.map((b: J) => [b.rule, <Badge s={b.severity} />, b.file, b.line, b.message])} empty="Bandit ескертулері жоқ" />
      )}
      <p className="small">
        Есептер: <a href="/reports/security/zap_baseline.html" target="_blank">ZAP Baseline HTML</a> ·{" "}
        <a href="/reports/security/zap_baseline.json" target="_blank">JSON</a> · <a href="/reports/security/zap_api.html" target="_blank">ZAP API scan</a> ·{" "}
        <a href="/reports/security/bandit.html" target="_blank">Bandit HTML</a> · <a href="/reports/security/pip_audit.json" target="_blank">pip-audit JSON</a>
      </p>
    </>
  );
}

export function ProxyCheck() {
  const [p, done] = useReport("/reports/security/zap_proxy_check.json");
  const [b] = useReport("/reports/security/proxy_browser_check.json");
  if (!done) return null;
  if (!p) return <NotRun what="Docker ZAP прокси тексерісі орындалмаған" how="python security/run_zap.py proxy-up && python security/run_zap.py proxy-check" />;
  return (
    <>
      {b && (
        <Table cols={["Браузер", "Прокси", "Ашылған беттер", "ZAP History жазбалары", "Қате"]}
          rows={b.checks.map((c: J) => [c.browser, c.proxy, c.pages, c.history_entries, c.error ?? ""])} />
      )}
      <p className="small">ZAP {p.zap_version} · прокси {p.proxy} · {when(p.executed_at)}</p>
      <Table cols={["ZAP History #", "Сұрау жолы", "Жауап", "RTT"]} rows={p.zap_history.map((h: J) => [h.id, <code>{h.request_line}</code>, h.status_line, `${h.rtt_ms} мс`])} />
    </>
  );
}

// ----------------------------------------------------------------- static -----
export function StaticResult({ d }: { d: Dashboard }) {
  const s = d.static;
  if (!s) return <NotRun what="Статикалық талдау іске қосылмаған" how="python security/run_static_analysis.py --label before" />;
  const b = s.before, a = s.after;
  const v = (x: J, f: (y: J) => J) => (x ? f(x) : NOT_RUN);
  const rows = [
    ["Ruff (ескертулер)", v(b, (x) => x.ruff.issues), v(a, (x) => x.ruff.issues)],
    ["Pylint (баға /10)", v(b, (x) => x.pylint.score?.toFixed(2)), v(a, (x) => x.pylint.score?.toFixed(2))],
    ["Pylint (хабарламалар)", v(b, (x) => x.pylint.issues), v(a, (x) => x.pylint.issues)],
    ["mypy --strict (қателер)", v(b, (x) => x.mypy.errors), v(a, (x) => x.mypy.errors)],
    ["Bandit (ескертулер)", v(b, (x) => x.bandit.issues), v(a, (x) => x.bandit.issues)],
  ];
  const chart = [
    { tool: "Ruff", before: b?.ruff.issues, after: a?.ruff.issues },
    { tool: "Pylint", before: b?.pylint.issues, after: a?.pylint.issues },
    { tool: "mypy", before: b?.mypy.errors, after: a?.mypy.errors },
    { tool: "Bandit", before: b?.bandit.issues, after: a?.bandit.issues },
  ];
  return (
    <>
      <Table cols={["Көрсеткіш", "Дейін (before)", "Кейін (after)"]} rows={rows} />
      <ResponsiveContainer width="100%" height={220}>
        <BarChart data={chart}>
          <CartesianGrid strokeDasharray="3 3" stroke="#e6e1d6" />
          <XAxis dataKey="tool" />
          <YAxis />
          <Tooltip />
          <Legend />
          <Bar dataKey="before" name="Дейін" fill={C.red} />
          <Bar dataKey="after" name="Кейін" fill={C.teal} />
        </BarChart>
      </ResponsiveContainer>
      {b && (
        <>
          <h4>Бірінші өтуде табылған мәселелер (ережелер бойынша)</h4>
          <Table cols={["Ruff ережесі", "Саны"]} rows={Object.entries(b.ruff.by_rule).map(([k, n]) => [k, n as number])} empty="Ruff ескертуі жоқ" />
          <Table cols={["mypy коды", "Саны"]} rows={Object.entries(b.mypy.by_code).map(([k, n]) => [k, n as number])} empty="mypy қатесі жоқ" />
        </>
      )}
    </>
  );
}

// ------------------------------------------------------------- regression -----
export function RegressionResult({ d }: { d: Dashboard }) {
  const r = d.regression;
  if (!r) return <NotRun what="Регрессиялық эксперимент жүргізілмеген" how="python tests/regression/run_regression_experiment.py 5" />;
  const phase = (arr: J[]) => Object.fromEntries((arr ?? []).map((x) => [x.tag.split("_").slice(1).join(" "), x]));
  const base = phase(r.baseline), def = phase(r.with_defect), fix = phase(r.after_fix);
  const keys = Object.keys(base);
  const chart = keys.map((k) => ({ suite: k, baseline: base[k]?.failed, defect: def[k]?.failed, fixed: fix[k]?.failed }));
  return (
    <>
      <p className="small">
        Ветка <code>{r.defect_branch}</code> · ақау коммиті <code>{r.defect_commit}</code> · түзету коммиті <code>{r.fix_commit}</code> · {when(r.executed_at)}
      </p>
      <Table cols={["Жиын", "Baseline (өтті/барлығы)", "Ақаумен", "Түзетуден кейін"]}
        rows={keys.map((k) => [k, `${base[k].passed}/${base[k].total}`, <span>{def[k]?.passed}/{def[k]?.total} {def[k]?.failed ? <Badge s={`${def[k].failed} failed`} /> : null}</span>, `${fix[k]?.passed}/${fix[k]?.total}`])} />
      <ResponsiveContainer width="100%" height={220}>
        <BarChart data={chart}>
          <CartesianGrid strokeDasharray="3 3" stroke="#e6e1d6" />
          <XAxis dataKey="suite" />
          <YAxis allowDecimals={false} />
          <Tooltip />
          <Legend />
          <Bar dataKey="baseline" name="Құлаған (baseline)" fill={C.grey} />
          <Bar dataKey="defect" name="Құлаған (ақаумен)" fill={C.red} />
          <Bar dataKey="fixed" name="Құлаған (түзетуден кейін)" fill={C.teal} />
        </BarChart>
      </ResponsiveContainer>
      <h4>Ақаумен толық жиын: құлаған тесттер</h4>
      <Table cols={["Тест", "Хабарлама"]} rows={(r.with_defect_full_suite?.failed_tests ?? []).map((t: J) => [<code>{t.id}</code>, <span className="small">{t.message}</span>])} />
      <div className="kpis">
        <Kpi label="Retesting (тек құлағандар)" value={r.retesting?.total ? `${r.retesting.passed}/${r.retesting.total}` : NOT_RUN} tone="ok" />
        <Kpi label="Retest-All" value={r.retest_all ? `${r.retest_all.passed}/${r.retest_all.total}` : NOT_RUN} tone={r.retest_all?.failed ? "bad" : "ok"} />
        <Kpi label="TIA таңдаған файлдар" value={r.test_impact_analysis?.selected_test_files?.length ?? NOT_RUN} />
        <Kpi label="TIA жиыны: құлады" value={r.with_defect_selected_by_tia ? `${r.with_defect_selected_by_tia.failed}/${r.with_defect_selected_by_tia.total}` : NOT_RUN} />
      </div>
      <FlakyResult d={d} />
    </>
  );
}

export function FlakyResult({ d }: { d: Dashboard }) {
  const f = d.flaky;
  if (!f) return <NotRun what="Flaky іздеу жүргізілмеген" />;
  return (
    <>
      <h4>Flaky тесттерді іздеу: {f.runs} қайталау</h4>
      <Table cols={["Іске қосу", "Барлығы", "Өтті", "Құлады", "Уақыт"]} rows={f.per_run.map((r: J) => [r.tag, r.total, r.passed, r.failed, `${r.wall_seconds} с`])} />
      <p><Badge s={f.flaky_tests.length ? `${f.flaky_tests.length} flaky` : "0 flaky"} /> {f.conclusion}</p>
    </>
  );
}

// ------------------------------------------------------------------ CI/CD -----
export function CiResult({ d }: { d: Dashboard }) {
  const c = d.ci;
  return (
    <>
      {!c ? <NotRun what="Локалды pipeline іске қосылмаған" how="python ci_local.py --demo" /> : (
        c.runs.map((r: J) => (
          <div key={r.tag} className="pipeline">
            <div className="pipeline-h">
              <b>{r.tag}</b> <code>{r.branch}@{r.commit}</code> <span className="small">{r.commit_message}</span> <Badge s={r.result} />
              <span className="muted small">{r.duration_seconds} с · {when(r.started_at)}</span>
            </div>
            <div className="stages">
              {r.stages.map((s: J) => (
                <div key={s.stage} className={`stage ${s.status}`}>
                  <span>{s.stage}</span>
                  <small>{s.status}{s.seconds ? ` · ${s.seconds} с` : ""}</small>
                </div>
              ))}
            </div>
          </div>
        ))
      )}
      <div className="notrun">
        <Badge s={MANUAL} /> GitHub Actions: репозиторийді GitHub-қа жүктеу үшін сіздің GitHub авторизацияңыз қажет. Нұсқаулық:{" "}
        <code>documentation/GITHUB_SETUP_KK.md</code>
      </div>
    </>
  );
}

// -------------------------------------------------------------- debugging -----
export function DebuggingResult() {
  const [d, done] = useReport("/reports/debugging/debugging_results.json");
  if (!done) return null;
  if (!d) return <NotRun what="Debugging демо іске қосылмаған" how="python debugging/run_debugging_demo.py" />;
  const rows = Object.entries(d as Record<string, J>).filter(([k]) => /_buggy|_fixed/.test(k)).map(([k, v]) => [
    k.replace(/_(buggy|fixed)$/, ""), k.endsWith("buggy") ? "buggy" : "fixed", v.exit_code,
    <pre className="mini">{(v.stderr || v.stdout).trim().split("\n").slice(-3).join("\n")}</pre>]);
  return (
    <>
      <Table cols={["Мысал", "Нұсқа", "Exit code", "Шығыс (соңғы жолдар)"]} rows={rows} />
      <h4>pdb сессиясы (нақты жазба)</h4>
      <pre className="mini">{d.pdb_session?.stdout}</pre>
    </>
  );
}

// ---------------------------------------------------------- task mapping -----
export function TaskResults({ n, d }: { n: number; d: Dashboard }) {
  switch (n) {
    case 1:
      return <RtmView d={d} />;
    case 2:
      return (<><PytestSuites d={d} /><HistoryChart d={d} /></>);
    case 3:
      return <PytestSuites d={d} only={["unit", "integration", "system", "acceptance"]} />;
    case 4:
      return (<><PytestSuites d={d} only={["unit"]} /><CoverageTable d={d} /></>);
    case 5:
      return <TestCaseStats d={d} />;
    case 6:
      return (<><PytestSuites d={d} only={["unit", "all_with_coverage"]} /><CoverageTable d={d} limit={12} /></>);
    case 7:
      return <DebuggingResult />;
    case 8:
      return <StaticResult d={d} />;
    case 9:
      return (<><PytestSuites d={d} only={["api"]} /><NewmanResult d={d} which={["api"]} /></>);
    case 10:
    case 16:
      return <PlaywrightResult d={d} />;
    case 11:
      return (<><PerfTable d={d} tool="k6" /><PerfExperiments d={d} /><Bottleneck /></>);
    case 12:
      return <SecurityResult d={d} />;
    case 13:
      return <RegressionResult d={d} />;
    case 14:
      return <CiResult d={d} />;
    case 15:
      return (<><NewmanResult d={d} /><h4>PostgreSQL тұтастығы</h4><DbIntegrity /><h4>Қате талдау (9-дәріс, 4-тапсырма)</h4><NewmanFailures d={d} /></>);
    case 17:
      return (<><h4>k6</h4><PerfTable d={d} tool="k6" /><h4>JMeter</h4><PerfTable d={d} tool="jmeter" /><PerfCompareChart d={d} metric="p95_ms" label="p95, мс" /><PerfCompareChart d={d} metric="rps" label="RPS" /></>);
    case 18:
      return <ProxyCheck />;
    case 19:
      return <SecurityResult d={d} />;
    default:
      return null;
  }
}

export function TestCaseStats({ d }: { d: Dashboard }) {
  const t = d.test_cases;
  if (!t) return <NotRun what="Тест-кейстер файлы әлі жасалмаған" how="python documentation/build_excel.py" />;
  const by: Record<string, number> = {};
  t.cases.forEach((c: J) => (by[c.status] = (by[c.status] ?? 0) + 1));
  return (
    <div className="kpis">
      <Kpi label="Тест-кейстер" value={t.cases.length} />
      {Object.entries(by).map(([k, v]) => <Kpi key={k} label={k} value={v} tone={k === "Passed" ? "ok" : k === "Failed" ? "bad" : undefined} />)}
      <Kpi label="Автоматтандырылған" value={t.cases.filter((c: J) => c.automation === "Automated").length} />
    </div>
  );
}

export function RtmView({ d }: { d: Dashboard }) {
  const r = d.rtm;
  if (!r) return <NotRun what="RTM әлі жасалмаған" how="python documentation/build_excel.py" />;
  return (
    <Table cols={["Талап", "Сипаттама", "ISO 25010", "Тәуекел", "Тест-кейстер", "Автотесттер", "Күйі"]}
      rows={r.requirements.map((q: J) => [q.id, q.title, q.iso, <Badge s={q.risk} />, q.cases.join(", "), <span className="small">{q.tests.join(", ")}</span>, <Badge s={q.status} />])} />
  );
}

export { Card };
