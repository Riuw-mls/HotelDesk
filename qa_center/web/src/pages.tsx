import { useEffect, useMemo, useState } from "react";
import { Link, useParams } from "react-router-dom";
import { get, num, pct, when, NOT_RUN, type Dashboard, type J } from "./api";
import { Badge, Card, Code, Kpi, NotRun, Runner, Shots, Table } from "./ui";
import {
  Bottleneck, CiResult, CoverageTable, FlakyResult, HistoryChart, NewmanFailures, NewmanResult, PerfCompareChart, PerfExperiments,
  PerfTable, PlaywrightResult, ProxyCheck, PytestSuites, RegressionResult, RtmView, SecurityResult, StaticResult, TaskResults,
  TestCaseStats, DbIntegrity, useDashboard,
} from "./results";

type TaskBrief = { n: number; title: string; short: string; lecture: number };

function Loading({ d }: { d: Dashboard | null }) {
  return d === null ? <div className="card">QA Center API (:8100) жауап бермейді. START_MAC.command арқылы іске қосыңыз.</div> : null;
}

// ------------------------------------------------------------- Dashboard -----
export function DashboardPage() {
  const d = useDashboard();
  const [tasks, setTasks] = useState<TaskBrief[]>([]);
  useEffect(() => {
    get<TaskBrief[]>("/api/tasks").then(setTasks).catch(() => setTasks([]));
  }, []);
  if (!d) return <Loading d={d} />;
  const all = d.pytest?.suites?.all_with_coverage;
  const k50 = d.performance?.runs?.k6_load_50;
  const zapHigh = d.security?.zap_baseline?.baseline?.high;
  const st = d.static?.after;
  const ciLast = d.ci?.runs?.at(-1);
  return (
    <>
      <h1>Басқару тақтасы</h1>
      <p className="muted">Барлық көрсеткіштер reports/ қалтасындағы нақты есеп файлдарынан алынады. Орындалмаған тексеру — «Not Run». Жаңартылды: {when(d.generated_at)}</p>
      <div className="kpis">
        <Kpi label="pytest тесттері" value={all ? `${all.passed}/${all.total}` : NOT_RUN} tone={all?.failed ? "bad" : "ok"} hint={all ? `${all.time_s} с` : undefined} />
        <Kpi label="Coverage" value={pct(d.pytest?.coverage_percent, 2)} tone={(d.pytest?.coverage_percent ?? 0) >= 80 ? "ok" : "bad"} hint="межесі 80 %" />
        <Kpi label="Playwright" value={d.playwright ? `${d.playwright.expected} өтті / ${d.playwright.unexpected} құлады` : NOT_RUN} tone={d.playwright?.unexpected ? "bad" : "ok"} />
        <Kpi label="Postman/Newman" value={d.newman?.runs?.api ? `${d.newman.runs.api.assertions - d.newman.runs.api.assertions_failed}/${d.newman.runs.api.assertions}` : NOT_RUN} hint="assertions" />
        <Kpi label="p95 @ 50 VU (k6)" value={k50 ? num(k50.p95_ms, "мс", 1) : NOT_RUN} hint={k50 ? `${k50.rps} RPS, ${k50.error_pct}% қате` : undefined} />
        <Kpi label="ZAP High" value={zapHigh ?? NOT_RUN} tone={zapHigh === 0 ? "ok" : zapHigh ? "bad" : undefined} />
        <Kpi label="Bandit / mypy" value={st ? `${st.bandit.issues} / ${st.mypy.errors}` : NOT_RUN} />
        <Kpi label="CI pipeline (локалды)" value={ciLast ? ciLast.result : NOT_RUN} tone={ciLast?.result === "success" ? "ok" : ciLast ? "bad" : undefined} />
      </div>
      <div className="grid2">
        <Card title="Тест жиындары"><PytestSuites d={d} /></Card>
        <Card title="Іске қосу тарихы (pass rate)"><HistoryChart d={d} /></Card>
        <Card title="Жүктеме: p95 салыстыру"><PerfCompareChart d={d} metric="p95_ms" label="p95, мс" /></Card>
        <Card title="Статикалық талдау: дейін / кейін"><StaticResult d={d} /></Card>
      </div>
      <Card title="19 практикалық тапсырма">
        <div className="taskgrid">
          {tasks.map((t) => (
            <Link key={t.n} to={`/tasks/${t.n}`} className="tasktile">
              <span className="tn">{t.n}</span>
              <span>
                <b>{t.short}</b>
                <small>{t.lecture}-дәріс</small>
              </span>
            </Link>
          ))}
        </div>
      </Card>
    </>
  );
}

// ------------------------------------------------------------------ Task -----
export function TaskPage() {
  const { n } = useParams();
  const d = useDashboard();
  const [t, setT] = useState<J>(null);
  const [file, setFile] = useState<string>("");
  useEffect(() => {
    get(`/api/tasks/${n}`).then((x) => {
      setT(x);
      setFile(x.code?.[0]?.path ?? "");
    });
    window.scrollTo(0, 0);
  }, [n]);
  if (!t) return <div className="card">Жүктелуде…</div>;
  const cur = t.code.find((c: J) => c.path === file);
  return (
    <>
      <div className="crumbs"><Link to="/">QA Center</Link> / {t.n}-тапсырма · {t.lecture}-дәріс</div>
      <h1>{t.n}. {t.title}</h1>
      <div className="grid2">
        <Card title="🎯 Мақсаты"><p>{t.goal}</p></Card>
        <Card title="🛠 Құралдар"><ul>{t.tools.map((x: string) => <li key={x}>{x}</li>)}</ul></Card>
      </div>
      <Card title="📚 Теориялық негіз">{t.theory.map((p: string, i: number) => <p key={i}>{p}</p>)}</Card>
      <Card title="🪜 Орындау қадамдары"><ol>{t.steps.map((s: string, i: number) => <li key={i}>{s}</li>)}</ol></Card>
      <Card title="💻 Бағдарлама коды" extra={
        <select value={file} onChange={(e) => setFile(e.target.value)}>{t.code.map((c: J) => <option key={c.path}>{c.path}</option>)}</select>}>
        {cur && <p className="explain">{cur.explain}</p>}
        {file && <Code path={file} />}
      </Card>
      {t.run?.length > 0 && <Card title="▶ Іске қосу және журнал"><Runner ids={t.run} /></Card>}
      <Card title="📊 Нақты нәтижелер">{d ? <TaskResults n={t.n} d={d} /> : <Loading d={d} />}</Card>
      <Card title="🖼 Скриншоттар"><Shots files={t.screenshot_files} /></Card>
      <Card title="📎 Есептер мен файлдар">
        <ul>{t.report_links.map((r: J) => <li key={r.path}>{r.exists ? <a href={`/${r.path}`} target="_blank">{r.label}</a> : r.label} <code>{r.path}</code> {!r.exists && <Badge s={NOT_RUN} />}</li>)}</ul>
        <p className="small">Word есебі: <code>documentation/practices/Practice_{String(t.n).padStart(2, "0")}.docx</code></p>
      </Card>
      <Card title="✅ Қорытынды"><p>{t.conclusion}</p></Card>
      <Card title="🎤 Ауызша қорғау мәтіні"><p className="defense">{t.defense}</p></Card>
      <Card title="❓ Мүмкін сұрақтар">
        {t.questions.map((q: J, i: number) => (
          <details key={i}><summary>{q.q}</summary><p>{q.a}</p></details>
        ))}
      </Card>
      <div className="pager">
        {t.n > 1 && <Link className="btn" to={`/tasks/${t.n - 1}`}>← {t.n - 1}-тапсырма</Link>}
        {t.n < 19 && <Link className="btn" to={`/tasks/${t.n + 1}`}>{t.n + 1}-тапсырма →</Link>}
      </div>
    </>
  );
}

// -------------------------------------------------------- Test Management -----
export function TestManagementPage() {
  const d = useDashboard();
  if (!d) return <Loading d={d} />;
  return (
    <>
      <h1>Test Management</h1>
      <Card title="Тест жиындары (pytest)"><PytestSuites d={d} /></Card>
      <Card title="Тарих"><HistoryChart d={d} /></Card>
      <Card title="UI (Playwright)"><PlaywrightResult d={d} /></Card>
      <Card title="Flaky тесттер"><FlakyResult d={d} /></Card>
      <Card title="Іске қосу"><Runner ids={["unit", "integration", "system", "api", "security_tests", "regression", "smoke", "all", "ui_chromium"]} /></Card>
    </>
  );
}

// -------------------------------------------------------- Test Case Repo -----
export function TestCasesPage() {
  const d = useDashboard();
  const [q, setQ] = useState("");
  const [mod, setMod] = useState("");
  const cases: J[] = d?.test_cases?.cases ?? [];
  const mods = useMemo(() => [...new Set(cases.map((c) => c.module))], [cases]);
  const list = cases.filter((c) => (!mod || c.module === mod) && (!q || JSON.stringify(c).toLowerCase().includes(q.toLowerCase())));
  if (!d) return <Loading d={d} />;
  return (
    <>
      <h1>Test Case Repository</h1>
      <TestCaseStats d={d} />
      <div className="filters">
        <input placeholder="Іздеу…" value={q} onChange={(e) => setQ(e.target.value)} />
        <select value={mod} onChange={(e) => setMod(e.target.value)}>
          <option value="">Барлық модульдер</option>
          {mods.map((m) => <option key={m}>{m}</option>)}
        </select>
        <a className="btn" href="/documentation/Test_Cases.xlsx">⬇ Test_Cases.xlsx</a>
      </div>
      <Table cols={["ID", "Req", "Модуль", "Сценарий", "Қадамдар", "Күтілетін нәтиже", "Нақты нәтиже", "Priority", "Severity", "Status", "Auto"]}
        rows={list.map((c) => [c.id, c.req, c.module, c.scenario, <span className="small pre">{c.steps}</span>, <span className="small">{c.expected}</span>,
          <span className="small">{c.actual}</span>, c.priority, c.severity, <Badge s={c.status} />, c.automation])} />
    </>
  );
}

// -------------------------------------------------------------- Bug Tracker -----
export function BugsPage() {
  const d = useDashboard();
  if (!d) return <Loading d={d} />;
  const bugs: J[] = d.defects?.defects ?? [];
  const groups: [string, string][] = [["real", "Нақты ақаулар (әзірлеу/тестілеу кезінде табылған)"], ["educational", "Оқу ақаулары (әдейі енгізілген, бөлек файлдар/ветка)"]];
  return (
    <>
      <h1>Bug Tracker</h1>
      {!d.defects && <NotRun what="defects.json әлі жасалмаған" how="python documentation/build_excel.py" />}
      {groups.map(([k, title]) => (
        <Card key={k} title={title}>
          <Table cols={["ID", "Атауы", "Severity", "Priority", "Күйі", "Модуль", "Қайталау қадамдары", "Күтілген / Нақты", "Түзету", "Дәлел"]}
            rows={bugs.filter((b) => b.kind === k).map((b) => [b.id, b.title, <Badge s={b.severity} />, b.priority, <Badge s={b.status} />, b.module,
              <span className="small pre">{b.steps}</span>, <span className="small">{b.expected} / {b.actual}</span>, <span className="small">{b.fix}</span>, <code className="small">{b.evidence}</code>])} />
        </Card>
      ))}
    </>
  );
}

export function RtmPage() {
  const d = useDashboard();
  if (!d) return <Loading d={d} />;
  return (<><h1>Requirements Traceability Matrix</h1><Card><RtmView d={d} /></Card></>);
}

// ------------------------------------------------------------- API Explorer -----
export function ApiExplorerPage() {
  const [spec, setSpec] = useState<J>(null);
  const [err, setErr] = useState("");
  const [sel, setSel] = useState<J>(null);
  const [resp, setResp] = useState<J>(null);
  const [params, setParams] = useState("");
  useEffect(() => {
    get("/api/openapi-proxy").then(setSpec).catch((e) => setErr(String(e)));
  }, []);
  const ops: J[] = spec ? Object.entries(spec.paths).flatMap(([p, m]: [string, J]) => Object.entries(m).map(([meth, o]: [string, J]) => ({ path: p, method: meth.toUpperCase(), ...o }))) : [];
  async function tryIt() {
    const url = `http://127.0.0.1:8000${sel.path}${params ? "?" + params : ""}`;
    const t = performance.now();
    try {
      const r = await fetch(url);
      const body = await r.text();
      setResp({ status: r.status, ms: Math.round(performance.now() - t), headers: [...r.headers.entries()], body: body.slice(0, 5000) });
    } catch (e) {
      setResp({ status: "network error", body: String(e) });
    }
  }
  return (
    <>
      <h1>API Explorer</h1>
      <p className="muted">OpenAPI сипаттамасы жұмыс істеп тұрған QonaqHub backend-тен (:8000) алынады. Тек параметрсіз-path GET сұраулары браузерден тікелей орындалады. Толық интерактив: <a href="http://localhost:8000/docs" target="_blank">Swagger /docs</a></p>
      {err && <NotRun what="Backend қолжетімсіз" how="START_MAC.command" />}
      <div className="grid2">
        <Card title={`Endpoints (${ops.length})`}>
          <div className="oplist">
            {ops.map((o) => (
              <button key={o.method + o.path} className={`op ${sel === o ? "on" : ""}`} onClick={() => { setSel(o); setResp(null); setParams(""); }}>
                <span className={`m ${o.method}`}>{o.method}</span> {o.path}
              </button>
            ))}
          </div>
        </Card>
        <Card title="Сұрау / жауап">
          {!sel ? <p className="muted">Endpoint таңдаңыз</p> : (
            <>
              <p><span className={`m ${sel.method}`}>{sel.method}</span> <code>{sel.path}</code></p>
              <p className="small">{sel.summary} · tags: {sel.tags?.join(", ")} · security: {sel.security ? "JWT Bearer" : "жоқ"}</p>
              <p className="small">Жауап кодтары: {Object.keys(sel.responses ?? {}).join(", ")}</p>
              {sel.method === "GET" && !sel.path.includes("{") && (
                <>
                  <input placeholder="query, мыс.: city=almaty&sort=rating" value={params} onChange={(e) => setParams(e.target.value)} />
                  <button className="btn" onClick={tryIt}>Жіберу</button>
                </>
              )}
              {resp && (
                <>
                  <p><Badge s={String(resp.status)} /> {resp.ms} мс</p>
                  <pre className="mini">{resp.body}</pre>
                </>
              )}
            </>
          )}
        </Card>
      </div>
    </>
  );
}

export function CoveragePage() {
  const d = useDashboard();
  if (!d) return <Loading d={d} />;
  return (<><h1>Coverage Explorer</h1><Card><CoverageTable d={d} /></Card></>);
}

export function PerformancePage() {
  const d = useDashboard();
  if (!d) return <Loading d={d} />;
  const env = d.performance?.environment;
  return (
    <>
      <h1>Performance Analytics</h1>
      {env && <p className="muted small">Мақсат: {env.target} · {env.machine} · CPU {env.cpu_count} · {env.backend}</p>}
      <Card title="k6: 10 / 50 / 100 / 200 VU"><PerfTable d={d} tool="k6" /></Card>
      <Card title="JMeter: 10 / 50 / 100 / 200 VU"><PerfTable d={d} tool="jmeter" /></Card>
      <Card title="Locust"><PerfTable d={d} tool="locust" /></Card>
      <div className="grid2">
        <Card title="p95 салыстыру"><PerfCompareChart d={d} metric="p95_ms" label="p95" /></Card>
        <Card title="Throughput (RPS)"><PerfCompareChart d={d} metric="rps" label="RPS" /></Card>
      </div>
      <Card title="Load / Stress / Spike / Soak"><PerfExperiments d={d} /></Card>
      <Card title="Bottleneck талдауы"><Bottleneck /></Card>
      <Card title="Іске қосу (растау қажет)"><Runner ids={["perf_quick", "perf_full"]} /></Card>
    </>
  );
}

export function SecurityPage() {
  const d = useDashboard();
  if (!d) return <Loading d={d} />;
  return (
    <>
      <h1>Security Reports</h1>
      <Card title="SAST / SCA / DAST"><SecurityResult d={d} /></Card>
      <Card title="Docker ZAP прокси (8090) арқылы өткен трафик"><ProxyCheck /></Card>
      <Card title="Іске қосу"><Runner ids={["security_tests", "static", "zap_baseline"]} /></Card>
    </>
  );
}

export function CicdPage() {
  const d = useDashboard();
  if (!d) return <Loading d={d} />;
  return (
    <>
      <h1>CI/CD Monitor</h1>
      <Card title="Pipeline: Commit → Build → Test → Analysis → Security → Quality Gate → Docker → Deploy"><CiResult d={d} /></Card>
      <Card title=".github/workflows/ci.yml"><Code path=".github/workflows/ci.yml" maxHeight={420} /></Card>
      <Card title=".github/workflows/security.yml"><Code path=".github/workflows/security.yml" maxHeight={420} /></Card>
      <Card title="Іске қосу"><Runner ids={["ci_local"]} /></Card>
    </>
  );
}

export function RegressionPage() {
  const d = useDashboard();
  if (!d) return <Loading d={d} />;
  return (<><h1>Regression</h1><Card><RegressionResult d={d} /></Card></>);
}

export function ApiReportsPage() {
  const d = useDashboard();
  if (!d) return <Loading d={d} />;
  return (
    <>
      <h1>Postman / Newman</h1>
      <Card><NewmanResult d={d} /></Card>
      <Card title="PostgreSQL тұтастығы"><DbIntegrity /></Card>
      <Card title="Қате талдау"><NewmanFailures d={d} /></Card>
    </>
  );
}

export function RunnerPage() {
  return (<><h1>Тесттерді іске қосу</h1><Card><Runner /></Card></>);
}

// ------------------------------------------------------------ Code browser -----
export function CodePage() {
  const [tree, setTree] = useState<string[]>([]);
  const [f, setF] = useState("backend/app/services/pricing.py");
  const [q, setQ] = useState("");
  useEffect(() => {
    get<string[]>("/api/tree").then(setTree).catch(() => setTree([]));
  }, []);
  return (
    <>
      <h1>Бастапқы код</h1>
      <div className="codepage">
        <div className="tree">
          <input placeholder="Файл іздеу…" value={q} onChange={(e) => setQ(e.target.value)} />
          {tree.filter((x) => x.includes(q)).map((x) => (
            <button key={x} className={x === f ? "on" : ""} onClick={() => setF(x)}>{x}</button>
          ))}
        </div>
        <Code path={f} maxHeight={900} />
      </div>
    </>
  );
}

// ------------------------------------------------------------ Defense mode -----
export function DefensePage() {
  const [n, setN] = useState(1);
  const [t, setT] = useState<J>(null);
  const d = useDashboard();
  useEffect(() => {
    get(`/api/tasks/${n}`).then(setT);
  }, [n]);
  return (
    <div className="defense-mode">
      <div className="defense-pick">
        {Array.from({ length: 19 }, (_, i) => i + 1).map((i) => (
          <button key={i} className={i === n ? "on" : ""} onClick={() => setN(i)}>{i}</button>
        ))}
      </div>
      {t && (
        <>
          <h1>{t.n}. {t.title}</h1>
          <div className="grid2">
            <Card title="Не ашу керек">
              <ul>
                <li>QA Center → <Link to={`/tasks/${t.n}`}>{t.n}-тапсырма беті</Link></li>
                {t.code.map((c: J) => <li key={c.path}><code>{c.path}</code> — {c.explain}</li>)}
                {t.report_links.map((r: J) => <li key={r.path}>{r.label}: <code>{r.path}</code> {r.exists ? "" : <Badge s={NOT_RUN} />}</li>)}
              </ul>
            </Card>
            <Card title="Қай батырманы басу керек">
              {t.run?.length ? <Runner ids={t.run} /> : <p>Бұл тапсырма құжат пен кестелерге негізделген: Word есебі және QA Center беті.</p>}
            </Card>
          </div>
          <Card title="🎤 Айтылатын мәтін"><p className="defense big">{t.defense}</p></Card>
          <Card title="📊 Негізгі көрсеткіштер">{d && <TaskResults n={t.n} d={d} />}</Card>
          <Card title="❓ Сұрақтар мен жауаптар">
            {t.questions.map((q: J, i: number) => <details key={i} open><summary>{q.q}</summary><p>{q.a}</p></details>)}
          </Card>
        </>
      )}
    </div>
  );
}

export function NotFound() {
  return <Card title="404"><p>Бет табылмады. <Link to="/">Басты бетке</Link></p></Card>;
}

export { Kpi, SecurityResult, PerfExperiments };
