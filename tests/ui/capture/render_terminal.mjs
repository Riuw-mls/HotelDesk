// Renders REAL saved console output (reports/debugging/*) as terminal-style PNG images.
// Text is taken verbatim from the files; nothing is typed or edited by hand.
import { chromium } from "@playwright/test";
import fs from "node:fs";

const ROOT = "../..";
const txt = fs.readFileSync(`${ROOT}/reports/debugging/debugging_results.txt`, "utf8");
const block = (name) => {
  const m = txt.split(/^===== /m).find((b) => b.startsWith(name));
  return m ? "===== " + m.trimEnd() : `[${name}: Not Run]`;
};
const shots = [
  ["debug_pdb_session.png", "python -m pdb  ·  stdin: b calculate_nights / c / bt / p check_in, check_out / n / p nights / p (check_out - check_in).days / c / q", block("pdb_session")],
  ["debug_runtime_traceback.png", "Runtime error before / after fix", block("e2_runtime_error_buggy") + "\n\n" + block("e2_runtime_error_fixed")],
  ["debug_logging_log.png", "reports/debugging/logging_demo.log", fs.readFileSync(`${ROOT}/reports/debugging/logging_demo.log`, "utf8").trimEnd()],
];
const esc = (s) => s.replace(/&/g, "&amp;").replace(/</g, "&lt;");
const b = await chromium.launch();
const p = await b.newPage({ viewport: { width: 1200, height: 400 }, deviceScaleFactor: 1.5 });
fs.mkdirSync(`${ROOT}/screenshots/debugging`, { recursive: true });
for (const [file, title, body] of shots) {
  await p.setContent(`<body style="margin:0;background:#1e1e1e"><div style="background:#333;color:#ccc;font:13px -apple-system;padding:6px 12px">● ● ●&nbsp;&nbsp; ${esc(title)}</div>
  <pre style="margin:0;padding:14px;color:#e6e6e6;font:13px/1.45 Menlo,monospace;white-space:pre-wrap">${esc(body.replaceAll(process.env.HOME, "~"))}</pre></body>`);
  await p.screenshot({ path: `${ROOT}/screenshots/debugging/${file}`, fullPage: true });
  console.log("rendered", file);
}
await b.close();
