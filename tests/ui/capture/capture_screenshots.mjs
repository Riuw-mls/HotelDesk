// Captures REAL screenshots of generated reports and running local services (no mock-ups).
//   node tests/ui/capture/capture_screenshots.mjs [reports|services|qa|all]
import { chromium } from "@playwright/test";
import fs from "node:fs";
import path from "node:path";
import { pathToFileURL } from "node:url";

const ROOT = path.resolve(import.meta.dirname, "../../..");
const S = (p) => { const f = path.join(ROOT, "screenshots", p); fs.mkdirSync(path.dirname(f), { recursive: true }); return f; };
const R = (p) => pathToFileURL(path.join(ROOT, "reports", p)).href;
const what = process.argv[2] || "all";
const browser = await chromium.launch();
const page = await browser.newPage({ viewport: { width: 1366, height: 900 } });
const done = [];

async function grab(url, file, { full = false, wait = 600, height } = {}) {
  try {
    if (height) await page.setViewportSize({ width: 1366, height });
    await page.goto(url, { waitUntil: "networkidle", timeout: 30000 });
    await page.waitForTimeout(wait);
    await page.screenshot({ path: S(file), fullPage: full });
    done.push(file);
  } catch (e) {
    console.log("skip", file, String(e).split("\n")[0]);
  } finally {
    await page.setViewportSize({ width: 1366, height: 900 });
  }
}

if (what === "reports" || what === "all") {
  for (const f of ["all", "api", "integration", "security", "regression", "system", "acceptance"])
    if (fs.existsSync(path.join(ROOT, "reports/pytest", `${f}.html`))) await grab(R(`pytest/${f}.html`), `reports/pytest_${f}.png`);
  await grab(R("coverage/html/index.html"), "reports/coverage_html.png");
  await grab(R("security/bandit.html"), "static/bandit_report.png");
  for (const f of ["zap_baseline", "zap_baseline_docs", "zap_api"]) await grab(R(`security/${f}.html`), `zap/${f}.png`, { height: 1400 });
  if (fs.existsSync(path.join(ROOT, "reports/security/before_bug006/zap_api.html")))
    await grab(R("security/before_bug006/zap_api.html"), "zap/zap_api_before_BUG-006.png", { height: 1400 });
  for (const f of ["api", "chain", "failure"]) await grab(R(`postman/${f}.html`), `postman/newman_${f}.png`, { wait: 1500 });
  if (fs.existsSync(path.join(ROOT, "reports/playwright/html/index.html"))) await grab(R("playwright/html/index.html"), "ui/playwright_html_report.png", { wait: 1500 });
}
if (what === "services" || what === "all") {
  await grab("http://localhost:8000/docs", "swagger_docs.png", { wait: 2000 });
  await grab("http://localhost:3000/d/qonaqhub/qonaqhub?orgId=1&from=now-30m&to=now&kiosk", "grafana_dashboard.png", { wait: 4000 });
  await grab("http://localhost:9090/targets", "prometheus_targets.png", { wait: 2000 });
}
if (what === "qa" || what === "all") {
  const qa = [["/", "dashboard"], ["/defense", "defense"], ["/test-cases", "testcases"], ["/rtm", "rtm"], ["/bugs", "bugs"],
    ["/performance", "performance"], ["/security", "security"], ["/regression", "regression"], ["/cicd", "cicd"], ["/runner", "runner"],
    ["/api-explorer", "api_explorer"], ["/coverage", "coverage"], ["/postman", "postman"], ["/code", "code"]];
  for (const [u, n] of qa) await grab(`http://localhost:5174${u}`, `qa_center/${n}.png`, { wait: 1500 });
  for (let i = 1; i <= 19; i++) await grab(`http://localhost:5174/tasks/${i}`, `qa_center/task_${String(i).padStart(2, "0")}.png`, { wait: 1500 });
}
await browser.close();
console.log(`captured ${done.length}:`, done.join(", "));
