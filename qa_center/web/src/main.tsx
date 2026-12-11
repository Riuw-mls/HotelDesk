import { StrictMode, useEffect, useState } from "react";
import { createRoot } from "react-dom/client";
import { BrowserRouter, NavLink, Route, Routes, useLocation } from "react-router-dom";
import "./styles.css";
import {
  ApiExplorerPage, ApiReportsPage, BugsPage, CicdPage, CodePage, CoveragePage, DashboardPage, DefensePage, NotFound, PerformancePage,
  RegressionPage, RtmPage, RunnerPage, SecurityPage, TaskPage, TestCasesPage, TestManagementPage,
} from "./pages";

const NAV: [string, string][] = [
  ["/", "📊 Басқару тақтасы"],
  ["/defense", "🎓 Exam Defense Mode"],
  ["/test-management", "🧪 Test Management"],
  ["/test-cases", "📋 Test Case Repository"],
  ["/bugs", "🐞 Bug Tracker"],
  ["/rtm", "🔗 Requirements Traceability"],
  ["/api-explorer", "🔌 API Explorer"],
  ["/postman", "📮 Postman / Newman"],
  ["/coverage", "🧭 Coverage Explorer"],
  ["/performance", "⚡ Performance Analytics"],
  ["/security", "🛡 Security Reports"],
  ["/regression", "🔁 Regression"],
  ["/cicd", "🚀 CI/CD Monitor"],
  ["/runner", "▶ Тесттерді іске қосу"],
  ["/code", "💻 Бастапқы код"],
];

function Shell() {
  const [open, setOpen] = useState(false);
  const loc = useLocation();
  useEffect(() => setOpen(false), [loc.pathname]);
  return (
    <div className="app">
      <aside className={open ? "open" : ""}>
        <div className="brand">
          <img src="/favicon.svg" alt="" />
          <div>
            <b>QonaqHub</b>
            <small>QA Center</small>
          </div>
        </div>
        <nav>
          {NAV.map(([to, label]) => (
            <NavLink key={to} to={to} end={to === "/"}>{label}</NavLink>
          ))}
          <div className="navsep">Тапсырмалар</div>
          <div className="navtasks">
            {Array.from({ length: 19 }, (_, i) => i + 1).map((i) => (
              <NavLink key={i} to={`/tasks/${i}`}>{i}</NavLink>
            ))}
          </div>
        </nav>
        <div className="side-foot">
          <a href="http://localhost:5173" target="_blank">QonaqHub сайты :5173</a>
          <a href="http://localhost:8000/docs" target="_blank">Swagger :8000/docs</a>
          <a href="http://localhost:3000" target="_blank">Grafana :3000</a>
        </div>
      </aside>
      <button className="burger" onClick={() => setOpen(!open)} aria-label="Мәзір">☰</button>
      <main>
        <Routes>
          <Route path="/" element={<DashboardPage />} />
          <Route path="/tasks/:n" element={<TaskPage />} />
          <Route path="/defense" element={<DefensePage />} />
          <Route path="/test-management" element={<TestManagementPage />} />
          <Route path="/test-cases" element={<TestCasesPage />} />
          <Route path="/bugs" element={<BugsPage />} />
          <Route path="/rtm" element={<RtmPage />} />
          <Route path="/api-explorer" element={<ApiExplorerPage />} />
          <Route path="/postman" element={<ApiReportsPage />} />
          <Route path="/coverage" element={<CoveragePage />} />
          <Route path="/performance" element={<PerformancePage />} />
          <Route path="/security" element={<SecurityPage />} />
          <Route path="/regression" element={<RegressionPage />} />
          <Route path="/cicd" element={<CicdPage />} />
          <Route path="/runner" element={<RunnerPage />} />
          <Route path="/code" element={<CodePage />} />
          <Route path="*" element={<NotFound />} />
        </Routes>
        <footer>Мелс Фариза · АЖ-43 · «Талдау, тестілеу және түзету қосымшалары» · Деректер тек нақты есеп файлдарынан</footer>
      </main>
    </div>
  );
}

createRoot(document.getElementById("root")!).render(
  <StrictMode>
    <BrowserRouter>
      <Shell />
    </BrowserRouter>
  </StrictMode>,
);
