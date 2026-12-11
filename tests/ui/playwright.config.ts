import { defineConfig, devices } from "@playwright/test";

// Isolated environment: backend on :8002 uses the TEST database, frontend on :5175 talks to it.
const ROOT = "../..";
export default defineConfig({
  testDir: "./specs",
  timeout: 45_000,
  expect: { timeout: 8_000 },
  fullyParallel: false,
  workers: 2,
  retries: 0,
  outputDir: `${ROOT}/reports/playwright/artifacts`,
  reporter: [
    ["list"],
    ["html", { outputFolder: `${ROOT}/reports/playwright/html`, open: "never" }],
    ["junit", { outputFile: `${ROOT}/reports/playwright/junit.xml` }],
    ["json", { outputFile: `${ROOT}/reports/playwright/results.json` }],
  ],
  use: {
    baseURL: "http://127.0.0.1:5175",
    screenshot: "on",
    // PW_VIDEO=on / PW_TRACE=on record artifacts for every test (used for the headed demo run)
    video: (process.env.PW_VIDEO as "on" | undefined) ?? "retain-on-failure",
    trace: (process.env.PW_TRACE as "on" | undefined) ?? "retain-on-failure",
    locale: "kk-KZ",
  },
  projects: [
    { name: "chromium", use: { ...devices["Desktop Chrome"] } },
    { name: "firefox", use: { ...devices["Desktop Firefox"] } },
    { name: "webkit", use: { ...devices["Desktop Safari"] } },
    { name: "mobile-chrome", use: { ...devices["Pixel 7"] }, grep: /@responsive/ },
    { name: "tablet-safari", use: { ...devices["iPad (gen 7)"] }, grep: /@responsive/ },
  ],
  webServer: [
    {
      command: "../../.venv/bin/uvicorn app.main:app --port 8002 --app-dir ../../backend",
      url: "http://127.0.0.1:8002/api/health",
      reuseExistingServer: true,
      env: {
        DATABASE_URL: "postgresql+psycopg://qonaq:qonaq_local_dev@localhost:5442/qonaqhub_test",
        CORS_ORIGINS: "http://127.0.0.1:5175,http://localhost:5175",
        PASSWORD_HASH_ITERATIONS: "1000",
      },
    },
    {
      command: "npx vite --port 5175 --strictPort --host 127.0.0.1",
      cwd: "../../frontend",
      url: "http://127.0.0.1:5175",
      reuseExistingServer: true,
      env: { VITE_API_URL: "http://127.0.0.1:8002" },
    },
  ],
});
