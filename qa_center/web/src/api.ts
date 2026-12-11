// QA Center API client. All numbers shown in the UI come from real report files via the QA Center server.
// eslint-disable-next-line @typescript-eslint/no-explicit-any
export type J = any;

export async function get<T = J>(path: string): Promise<T> {
  const r = await fetch(path);
  if (!r.ok) throw new Error(`${r.status} ${(await r.text()).slice(0, 200)}`);
  return r.json() as Promise<T>;
}

export async function post<T = J>(path: string, body: unknown = {}): Promise<{ status: number; data: T }> {
  const r = await fetch(path, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body) });
  const data = (await r.json().catch(() => ({}))) as T;
  return { status: r.status, data };
}

export const NOT_RUN = "Not Run";
export const MANUAL = "Requires Manual Action";

export function pct(n: number | null | undefined, digits = 1): string {
  return n === null || n === undefined || Number.isNaN(n) ? NOT_RUN : `${n.toFixed(digits)} %`;
}

export function num(n: number | null | undefined, unit = "", digits = 0): string {
  return n === null || n === undefined ? NOT_RUN : `${n.toLocaleString("ru-RU", { maximumFractionDigits: digits })}${unit ? " " + unit : ""}`;
}

export function when(iso?: string | null): string {
  if (!iso) return NOT_RUN;
  return new Date(iso).toLocaleString("kk-KZ", { dateStyle: "short", timeStyle: "short" });
}

export type Dashboard = {
  generated_at: string;
  pytest: J | null;
  history: { at: string; total: number; passed: number; rate: number }[];
  playwright: J | null;
  newman: J | null;
  performance: J | null;
  security: J | null;
  static: J | null;
  regression: J | null;
  ci: J | null;
  flaky: J | null;
  defects: J | null;
  test_cases: J | null;
  rtm: J | null;
  compliance: J | null;
};
