import { useEffect, useRef, useState, type ReactNode } from "react";
import hljs from "highlight.js/lib/core";
import python from "highlight.js/lib/languages/python";
import typescript from "highlight.js/lib/languages/typescript";
import javascript from "highlight.js/lib/languages/javascript";
import yaml from "highlight.js/lib/languages/yaml";
import json from "highlight.js/lib/languages/json";
import xml from "highlight.js/lib/languages/xml";
import sql from "highlight.js/lib/languages/sql";
import bash from "highlight.js/lib/languages/bash";
import ini from "highlight.js/lib/languages/ini";
import markdown from "highlight.js/lib/languages/markdown";
import "highlight.js/styles/github.css";
import { get, post, NOT_RUN, type J } from "./api";

hljs.registerLanguage("python", python);
hljs.registerLanguage("typescript", typescript);
hljs.registerLanguage("javascript", javascript);
hljs.registerLanguage("yaml", yaml);
hljs.registerLanguage("json", json);
hljs.registerLanguage("xml", xml);
hljs.registerLanguage("sql", sql);
hljs.registerLanguage("bash", bash);
hljs.registerLanguage("ini", ini);
hljs.registerLanguage("markdown", markdown);

const LANG: Record<string, string> = {
  py: "python", ts: "typescript", tsx: "typescript", js: "javascript", yml: "yaml", yaml: "yaml", json: "json",
  jmx: "xml", sql: "sql", command: "bash", bat: "bash", toml: "ini", ini: "ini", md: "markdown", mako: "python",
};

export function Card({ title, children, extra }: { title?: ReactNode; children: ReactNode; extra?: ReactNode }) {
  return (
    <section className="card">
      {(title || extra) && (
        <header className="card-h">
          <h3>{title}</h3>
          {extra}
        </header>
      )}
      {children}
    </section>
  );
}

export function Kpi({ label, value, hint, tone }: { label: string; value: ReactNode; hint?: ReactNode; tone?: "ok" | "bad" | "warn" | "muted" }) {
  const isNotRun = value === NOT_RUN;
  return (
    <div className={`kpi ${isNotRun ? "muted" : tone ?? ""}`}>
      <span className="kpi-l">{label}</span>
      <strong className="kpi-v">{value}</strong>
      {hint && <span className="kpi-h">{hint}</span>}
    </div>
  );
}

export function Badge({ s }: { s: string | null | undefined }) {
  const v = (s ?? NOT_RUN).toString();
  const low = v.toLowerCase();
  const tone = /pass|success|ok|fixed|closed|done|green|орындалды/.test(low)
    ? "ok"
    : /fail|high|error|open|critical|red/.test(low)
      ? "bad"
      : /manual|medium|warn|skip|expected/.test(low)
        ? "warn"
        : "muted";
  return <span className={`badge ${tone}`}>{v}</span>;
}

export function NotRun({ what, how }: { what: string; how?: string }) {
  return (
    <div className="notrun">
      <Badge s={NOT_RUN} /> <span>{what}</span>
      {how && <code>{how}</code>}
    </div>
  );
}

export function Table({ cols, rows, empty }: { cols: string[]; rows: ReactNode[][]; empty?: string }) {
  if (!rows.length) return <NotRun what={empty ?? "Деректер жоқ"} />;
  return (
    <div className="tbl-wrap">
      <table className="tbl">
        <thead>
          <tr>{cols.map((c) => <th key={c}>{c}</th>)}</tr>
        </thead>
        <tbody>
          {rows.map((r, i) => (
            <tr key={i}>{r.map((c, j) => <td key={j}>{c}</td>)}</tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}

export function Code({ path, maxHeight = 520 }: { path: string; maxHeight?: number }) {
  const [src, setSrc] = useState<J>(null);
  const [err, setErr] = useState("");
  const ref = useRef<HTMLElement>(null);
  useEffect(() => {
    setSrc(null);
    setErr("");
    get(`/api/source?path=${encodeURIComponent(path)}`).then(setSrc).catch((e) => setErr(String(e)));
  }, [path]);
  useEffect(() => {
    if (src && ref.current) {
      const ext = path.split(".").pop() ?? "";
      const lang = LANG[ext];
      ref.current.innerHTML = lang
        ? hljs.highlight(src.content, { language: lang }).value
        : src.content.replace(/[&<>]/g, (c: string) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;" })[c] as string);
    }
  }, [src, path]);
  return (
    <div className="code">
      <div className="code-h">
        <span>📄 {path}</span>
        {src && <span className="muted">{src.lines} жол</span>}
      </div>
      {err ? <div className="err">{err}</div> : (
        <pre style={{ maxHeight }}>
          <code ref={ref} className="hljs" />
        </pre>
      )}
    </div>
  );
}

type Cmd = { id: string; label: string; heavy: boolean; timeout: number };

export function Runner({ ids }: { ids?: string[] }) {
  const [cmds, setCmds] = useState<Cmd[]>([]);
  const [job, setJob] = useState<J>(null);
  const [lines, setLines] = useState<string[]>([]);
  const [msg, setMsg] = useState("");
  const next = useRef(0);
  const logRef = useRef<HTMLPreElement>(null);

  useEffect(() => {
    get<Cmd[]>("/api/commands").then((c) => setCmds(ids ? c.filter((x) => ids.includes(x.id)) : c)).catch(() => setMsg("QA Center API (:8100) іске қосылмаған"));
  }, [ids]);

  useEffect(() => {
    if (!job || job.exit_code !== null) return;
    const t = setInterval(async () => {
      const s = await get(`/api/jobs/${job.id}?since=${next.current}`);
      next.current = s.next;
      setLines((l) => [...l, ...s.lines].slice(-1500));
      if (s.exit_code !== null) setJob(s);
    }, 1000);
    return () => clearInterval(t);
  }, [job]);

  useEffect(() => {
    logRef.current?.scrollTo(0, logRef.current.scrollHeight);
  }, [lines]);

  async function run(c: Cmd) {
    let confirm = false;
    if (c.heavy) {
      confirm = window.confirm(
        `«${c.label}» локалды QonaqHub серверіне жүктеме/белсенді тексеру жібереді (тек 127.0.0.1).\n` +
          `Шектеу: ${Math.round(c.timeout / 60)} мин. Кез келген уақытта «Тоқтату» батырмасымен тоқтатуға болады.\n\nІске қосуды растайсыз ба?`,
      );
      if (!confirm) return;
    }
    const r = await post<J>(`/api/run/${c.id}`, { confirm });
    if (r.status !== 200) {
      setMsg(r.data.detail ?? `HTTP ${r.status}`);
      return;
    }
    setMsg("");
    next.current = 0;
    setLines([]);
    setJob({ id: r.data.job_id, command: c.id, exit_code: null });
  }

  async function stop() {
    if (job) await post(`/api/jobs/${job.id}/stop`);
  }

  const running = job && job.exit_code === null;
  return (
    <div className="runner">
      <div className="runner-btns">
        {cmds.map((c) => (
          <button key={c.id} className={`btn ${c.heavy ? "warn" : ""}`} disabled={!!running} onClick={() => run(c)}>
            ▶ {c.label}
            {c.heavy && " ⚠"}
          </button>
        ))}
        {running && (
          <button className="btn danger" onClick={stop}>
            ■ Тоқтату
          </button>
        )}
      </div>
      {msg && <div className="err">{msg}</div>}
      {job && (
        <div className="joblog">
          <div className="joblog-h">
            <span>Журнал · {job.command}</span>
            {running ? <span className="badge warn">орындалуда…</span> : <Badge s={job.exit_code === 0 ? "passed" : job.stopped ? "stopped" : `failed (exit ${job.exit_code})`} />}
          </div>
          <pre ref={logRef}>{lines.join("\n")}</pre>
        </div>
      )}
      <p className="muted small">
        Тек алдын ала анықталған командалар ғана орындалады (ақ тізім). Ерікті жүйелік команда енгізу мүмкін емес. ⚠ — растау қажет.
      </p>
    </div>
  );
}

export function Shots({ files }: { files: string[] }) {
  const [open, setOpen] = useState<string | null>(null);
  if (!files.length) return <NotRun what="Скриншот әлі жасалмаған" />;
  return (
    <>
      <div className="shots">
        {files.map((f) => (
          <figure key={f} onClick={() => setOpen(f)}>
            <img src={`/screenshots/${f}`} alt={f} loading="lazy" />
            <figcaption>{f.split("/").pop()}</figcaption>
          </figure>
        ))}
      </div>
      {open && (
        <div className="lightbox" onClick={() => setOpen(null)}>
          <img src={`/screenshots/${open}`} alt={open} />
        </div>
      )}
    </>
  );
}
