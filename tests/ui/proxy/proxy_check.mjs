// Practice 18: real browsers through the two ZAP proxies (local only).
//   Chromium → local OWASP ZAP (ZAP.app, daemon)  127.0.0.1:8080
//   WebKit   → OWASP ZAP in Docker                 127.0.0.1:8090
// Evidence: screenshots/proxy/*.png and reports/security/proxy_browser_check.json (ZAP History read via ZAP API).
import { chromium, webkit } from "@playwright/test";
import fs from "node:fs";
import path from "node:path";

const ROOT = path.resolve(import.meta.dirname, "../../..");
const SHOTS = path.join(ROOT, "screenshots", "proxy");
fs.mkdirSync(SHOTS, { recursive: true });

async function zap(port, p) {
  const r = await fetch(`http://127.0.0.1:${port}${p}`);
  return r.json();
}

async function historyPage(browser, port, base, file) {
  // render the ZAP History (read from the ZAP API) as an HTML table and screenshot it
  const msgs = (await zap(port, `/JSON/core/view/messages/?baseurl=${encodeURIComponent(base)}`)).messages;
  const sites = (await zap(port, "/JSON/core/view/sites/")).sites;
  const alerts = (await zap(port, `/JSON/alert/view/alertsSummary/?baseurl=${encodeURIComponent(base)}`)).alertsSummary;
  const version = (await zap(port, "/JSON/core/view/version/")).version;
  const rows = msgs.slice(-25).map((m) => `<tr><td>${m.id}</td><td>${m.requestHeader.split("\r\n")[0]}</td><td>${m.responseHeader.split("\r\n")[0]}</td><td>${m.rtt} ms</td></tr>`).join("");
  const html = `<html><body style="font-family:-apple-system;padding:16px"><h2>OWASP ZAP ${version} @ 127.0.0.1:${port} — History (from ZAP API)</h2>
    <p><b>Sites:</b> ${sites.join(", ")}</p><p><b>Alerts summary:</b> ${JSON.stringify(alerts)}</p>
    <table border="1" cellpadding="4" style="border-collapse:collapse;font-size:12px"><tr><th>#</th><th>Request</th><th>Response</th><th>RTT</th></tr>${rows}</table></body></html>`;
  const page = await browser.newPage();
  await page.setContent(html);
  await page.screenshot({ path: path.join(SHOTS, file), fullPage: true });
  await page.close();
  return msgs.length;
}

const checks = [];
async function run(name, launcher, port, urls, extraArgs) {
  let browser;
  try {
    browser = await launcher.launch({ proxy: { server: `http://127.0.0.1:${port}`, bypass: "" }, args: extraArgs });
  } catch (e) {
    checks.push({ browser: name, proxy: `127.0.0.1:${port}`, pages: 0, history_entries: 0, error: String(e).slice(0, 200) });
    return;
  }
  const ctx = await browser.newContext({ viewport: { width: 1280, height: 800 } });
  const page = await ctx.newPage();
  let opened = 0;
  for (const [i, u] of urls.entries()) {
    try {
      await page.goto(u, { waitUntil: "networkidle", timeout: 30000 });
      await page.screenshot({ path: path.join(SHOTS, `${name}_via_${port}_${i + 1}.png`) });
      opened++;
    } catch (e) {
      console.log(name, u, String(e).slice(0, 160));
    }
  }
  const base = new URL(urls[0]).origin;
  let hist = 0;
  try {
    hist = await historyPage(browser, port, base, `${name}_zap_history_${port}.png`);
  } catch (e) {
    console.log("zap api", String(e).slice(0, 160));
  }
  checks.push({ browser: name, proxy: `127.0.0.1:${port}`, pages: opened, history_entries: hist, urls });
  await browser.close();
}

const which = process.argv[2] || "both";
if (which !== "docker") {
  await run("chromium", chromium, 8080, ["http://localhost:5173/", "http://localhost:5173/hotels?city=almaty", "http://localhost:8000/docs"], ["--proxy-bypass-list=<-loopback>"]);
}
if (which === "docker-chromium") {
  await run("chromium-docker", chromium, 8090, ["http://host.docker.internal:8000/docs", "http://host.docker.internal:8000/api/hotels?city=almaty&sort=rating"], []);
} else if (which !== "local") {
  await run("webkit", webkit, 8090, ["http://host.docker.internal:8000/docs", "http://host.docker.internal:8000/api/hotels?city=almaty&sort=rating"], []);
}
const out = path.join(ROOT, "reports", "security", "proxy_browser_check.json");
const prev = fs.existsSync(out) ? JSON.parse(fs.readFileSync(out, "utf8")).checks : [];
const merged = [...prev.filter((p) => !checks.some((c) => c.browser === p.browser)), ...checks];
fs.writeFileSync(out, JSON.stringify({ executed_at: new Date().toISOString(), checks: merged }, null, 2));
console.log(JSON.stringify(checks, null, 1));
