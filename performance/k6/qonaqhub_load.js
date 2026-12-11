// Grafana k6 load scenario for QonaqHub (Practice 11 & 17).
// Usage: k6 run -e VUS=50 -e DURATION=60s -e BASE=http://127.0.0.1:8000 k6/qonaqhub_load.js
//        k6 run -e PROFILE=stress k6/qonaqhub_load.js   (load|stress|spike|soak)
import http from "k6/http";
import { check, sleep } from "k6";
import { Rate, Trend } from "k6/metrics";
import exec from "k6/execution";

const BASE = __ENV.BASE || "http://127.0.0.1:8000";
const PROFILE = __ENV.PROFILE || "load";
const VUS = Number(__ENV.VUS || 10);
const DURATION = __ENV.DURATION || "60s";
const errors = new Rate("qonaq_errors");
const searchTrend = new Trend("qonaq_search_ms", true);

const PROFILES = {
  load: { executor: "constant-vus", vus: VUS, duration: DURATION },
  // Stepwise stress (Lecture 11, experiment B): ramp 10 s, then HOLD 30 s at 50 → 100 → 200 → 400 VU.
  stress: { executor: "ramping-vus", startVUs: 0, stages: [
    { duration: "10s", target: 50 }, { duration: "30s", target: 50 },
    { duration: "10s", target: 100 }, { duration: "30s", target: 100 },
    { duration: "10s", target: 200 }, { duration: "30s", target: 200 },
    { duration: "10s", target: 400 }, { duration: "30s", target: 400 },
    { duration: "10s", target: 0 }] },
  spike: { executor: "ramping-vus", startVUs: 5, stages: [
    { duration: "20s", target: 5 }, { duration: "5s", target: 200 }, { duration: "30s", target: 200 },
    { duration: "5s", target: 5 }, { duration: "20s", target: 5 }] },
  soak: { executor: "constant-vus", vus: 20, duration: __ENV.DURATION || "10m" },
};

// Phase boundaries (seconds from scenario start) used to tag every request with its stage,
// so p95 / RPS / errors are reported per stage (sub-metrics in the summary).
const PHASES = {
  stress: [[10, "ramp"], [40, "hold_50"], [50, "ramp"], [80, "hold_100"], [90, "ramp"], [120, "hold_200"], [130, "ramp"], [160, "hold_400"], [1e9, "ramp_down"]],
  spike: [[20, "base_5"], [25, "spike_up"], [55, "hold_200"], [60, "spike_down"], [1e9, "recovery_5"]],
};
const STAGE_NAMES = PHASES[PROFILE] ? [...new Set(PHASES[PROFILE].map((p) => p[1]))] : [];

function stageNow() {
  const phases = PHASES[PROFILE];
  if (!phases) return PROFILE;
  const t = (Date.now() - exec.scenario.startTime) / 1000;
  return phases.find((p) => t < p[0])[1];
}

const thresholds = {
  http_req_duration: ["p(95)<800"],
  http_req_failed: ["rate<0.01"],
  qonaq_errors: ["rate<0.01"],
};
for (const st of STAGE_NAMES) {
  thresholds[`http_req_duration{stage:${st}}`] = ["p(95)<800"];
  thresholds[`http_reqs{stage:${st}}`] = ["count>=0"];
  thresholds[`http_req_failed{stage:${st}}`] = ["rate<0.01"];
}

export const options = {
  scenarios: { main: PROFILES[PROFILE] },
  thresholds,
  summaryTrendStats: ["avg", "min", "med", "max", "p(90)", "p(95)", "p(99)"],
};

const CITIES = ["astana", "almaty", "shymkent", "aktau", "turkestan", "karaganda", "kokshetau", "burabay"];

export default function () {
  const stage = stageNow();
  const city = CITIES[Math.floor(Math.random() * CITIES.length)];
  const r1 = http.get(`${BASE}/api/hotels?city=${city}&sort=price_asc`, { tags: { name: "search", stage } });
  searchTrend.add(r1.timings.duration);
  const ok1 = check(r1, { "search 200": (r) => r.status === 200, "has items": (r) => r.json("total") > 0 });
  const hotelId = 1 + Math.floor(Math.random() * 32);
  const r2 = http.get(`${BASE}/api/hotels/${hotelId}`, { tags: { name: "hotel", stage } });
  const ok2 = check(r2, { "hotel 200": (r) => r.status === 200 });
  const r3 = http.get(`${BASE}/api/cities`, { tags: { name: "cities", stage } });
  const ok3 = check(r3, { "cities 200": (r) => r.status === 200 });
  errors.add(!(ok1 && ok2 && ok3));
  sleep(1); // think time
}

export function handleSummary(data) {
  const out = __ENV.OUT || `../../reports/performance/k6_${PROFILE}_${VUS}.json`;
  return { [out]: JSON.stringify(data, null, 2), stdout: textSummary(data) };
}

function textSummary(data) {
  const d = data.metrics.http_req_duration.values;
  return `\nk6 ${PROFILE} VUS=${VUS}: avg=${d.avg.toFixed(1)}ms p95=${d["p(95)"].toFixed(1)}ms ` +
    `reqs=${data.metrics.http_reqs.values.count} rps=${data.metrics.http_reqs.values.rate.toFixed(1)} ` +
    `fail=${(data.metrics.http_req_failed.values.rate * 100).toFixed(2)}%\n`;
}
