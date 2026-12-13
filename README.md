# QonaqHub — Қазақстан қонақүйлерін іздеу және брондау жүйесі + QA Center

Емтихан жұмысы: «Талдау, тестілеу және түзету қосымшалары» · Мелс Фариза, АЖ-43.
Жоба нөлден әзірленген: басқа жобалардың коды, дизайны мен архитектурасы қолданылмаған.

> **Маңызды.** Каталогтағы қонақүйлер, бағалар мен рейтингтер — **ойдан шығарылған демо деректер**, нақты нарық деректері емес.
> Төлем — тек **тест режиміндегі имитация** (карта деректері сұралмайды және сақталмайды).
> Қонақүй суреттері — кодпен салынған SVG иллюстрациялар (лицензиялық шектеусіз).

## Бір батырмамен іске қосу
* macOS: `START_MAC.command` (екі рет басу) · тоқтату: `STOP_MAC.command` (тек QonaqHub іске қосқан процестер)
* Windows: `START_WINDOWS.bat`
* Талаптар: Docker Desktop, Python 3.12+, Node.js 20+.

| Сервис | Адрес |
|---|---|
| QonaqHub сайты | http://localhost:5173 |
| QA Center (Exam Defense Mode: `/defense`) | http://localhost:5174 |
| Backend API / Swagger | http://localhost:8000 · http://localhost:8000/docs |
| PostgreSQL (Docker) | 127.0.0.1:5442 (`qonaqhub`, тест үшін `qonaqhub_test`) |
| Grafana / Prometheus | `docker compose --profile monitoring up -d` → http://localhost:3000 · :9090 |
| OWASP ZAP proxy (Docker) | `python security/run_zap.py proxy-up` → 127.0.0.1:8090 |

Порт бос болмаса, скрипт бөтен процесті тоқтатпайды — бос балама портты ұсынады.

### Демо аккаунттар (тек локалды демо үшін)
| Рөл | Email | Құпиясөз |
|---|---|---|
| Admin | admin@qonaqhub.kz | QonaqAdmin2026! |
| User | aigerim@qonaqhub.kz | QonaqUser2026! |
| Load test | loadtest01…50@qonaqhub.kz | LoadTest2026! |

## Стек
React 19 + TypeScript + Vite · FastAPI · PostgreSQL 16 · SQLAlchemy 2 · Alembic · JWT · pytest/HTTPX · Postman/Newman ·
Playwright · Ruff/Pylint/mypy · k6/JMeter/Locust · OWASP ZAP/Bandit/pip-audit · Docker · GitHub Actions · Prometheus/Grafana · Recharts.

## Құрылым
```
backend/app        FastAPI: routers, services (pricing, booking_state, booking_service), security, models (14 кесте)
migrations/        Alembic (0001 schema, 0002 EXCLUDE constraint — қос брондаудан қорғау)
frontend/          QonaqHub сайты (kk/ru/en)
qa_center/         QA Center: server (FastAPI :8100, тек ақ тізімдегі командалар) + web (React :5174) + content (19 тапсырма)
tests/             unit, integration, system, acceptance, api, security, regression, ui (Playwright)
postman/           коллекциялар, environment, Newman runner, PostgreSQL тұтастық тексерісі
performance/       k6, JMeter, Locust сценарийлері, runner, талдау
security/          статикалық талдау, ZAP runner, прокси нұсқаулығы
debugging/         оқу ақаулары (buggy/) және түзетулер (fixed/)
documentation/     Word/Excel генераторлары және дайын құжаттар
reports/           НАҚТЫ нәтижелер (JUnit XML, JSON, HTML) — QA Center мен құжаттар тек осыдан оқиды
screenshots/       нақты скриншоттар, графиктер, диаграммалар
```

## Емтиханға дайындық құжаттары

- `documentation/Theory_Answers.docx` — **теориялық сұрақтарға жауаптар**: 15 дәріс тақырыбы, «Емтихан сұрақтары» құжатындағы барлық сұрақтар (113 жауап), QonaqHub-тан нақты мысалдармен. Генератор: `documentation/build_theory.py` (мазмұны `theory_kk_1..3.py`).
- `documentation/practices/Practice_01…19.docx` — 19 зертханалық жұмыс есебі.
- `documentation/Exam_Defense.docx`, `documentation/Cheat_Sheet.docx` — қорғауға арналған нұсқаулық және шпаргалка.

## Негізгі командалар
```bash
python RUN_ALL_TESTS.py                        # pytest барлық жиын + coverage → reports/
cd tests/ui && npx playwright test             # UI: chromium, firefox, webkit, mobile, tablet
python postman/run_newman.py                   # Postman коллекциялары + PostgreSQL тұтастығы
python performance/run_performance.py all      # k6/JMeter/Locust (тек 127.0.0.1), ~25 мин
python performance/analyze_performance.py      # графиктер + bottleneck талдауы
python security/run_static_analysis.py         # Ruff, Pylint, mypy, Bandit, pip-audit
python security/run_zap.py baseline            # OWASP ZAP Baseline (Docker)
python tests/regression/run_regression_experiment.py 5
python ci_local.py --demo                      # CI pipeline: failed → fixed
python documentation/build_excel.py && python documentation/build_charts.py && python documentation/build_docs.py
```

## Нәтижелердің шынайылығы
Барлық сандар (тест саны, coverage, уақыт, p95, RPS, осалдықтар) `reports/` ішіндегі нақты файлдардан алынады.
Орындалмаған тексеру — **Not Run**, пайдаланушы әрекетін қажет ететін қадам — **Requires Manual Action** (мысалы, GitHub-қа push: `documentation/GITHUB_SETUP_KK.md`).
Нақты табылған ақаулар: `reports/real_defects_log.md` — BUG-001…BUG-007 (өнім ақаулары) және TS-001…TS-004 (тест/инфрақұрылым ақаулары); барлығы түзетілді, әрқайсысына «дейін» дәлелі сақталған.

Ашық қалған ескертулер (қолмен тестілеу, түзетілмеген): MAN-01…MAN-04 (`reports/manual/manual_checklist.json`).

Орындалмаған / қолмен әрекет қажет:
- Playwright: chromium, webkit, mobile-chrome, tablet-safari — 51 өтті, 0 құлады (3 skipped — әдейі). firefox — **Not Run**: қозғалтқыш бұл ортада іске қосылмады (`reports/playwright/firefox_not_run.txt`).
- GitHub Actions, PR — **Requires Manual Action** (`documentation/GITHUB_SETUP_KK.md`).
- ZAP прокси: Chromium→8080, Chromium→8090 және WebKit (Safari қозғалтқышы)→8090 орындалды; Safari қосымшасы жүйелік прокси арқылы — **Requires Manual Action** (`security/PROXY_SETUP_KK.md`).
- Құпия деректерді іздеу: `python security/scan_secrets.py` → `reports/security/secrets_scan.json`.
- Word құжаттарының мазмұнын толтыру: `/Applications/LibreOffice.app/Contents/Resources/python documentation/update_toc.py documentation/practices/*.docx documentation/*.docx`.
