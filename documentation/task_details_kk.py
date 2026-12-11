"""Additional Kazakh content for the Word reports: detailed process, code excerpts with explanations,
commands, charts and screenshots per task. Results are NOT written here — they are read from reports/."""

from __future__ import annotations

ENV = [
    "Компьютер: Apple MacBook Pro (Apple M1 Pro, 8 ядро), macOS; барлық тексерулер тек локалды QonaqHub жүйесінде орындалды.",
    "Python 3.15 (виртуалды орта .venv), FastAPI, SQLAlchemy 2.1, Alembic, PyJWT, pytest 9.",
    "PostgreSQL 16 (Docker контейнері qonaqhub-db, порт 5442), демо дерекқор qonaqhub және тест дерекқоры qonaqhub_test.",
    "Node.js 24, React 19, TypeScript 5.9, Vite 7, Playwright 1.66; k6, Apache JMeter, Locust; OWASP ZAP (Docker), Bandit, pip-audit.",
]

D: dict[int, dict] = {
    1: {
        "process": [
            "Алдымен жүйенің мүдделі тараптары анықталды: қонақ (тіркелмеген пайдаланушы), тіркелген пайдаланушы және әкімші. Әр рөл үшін қолдану сценарийлері жазылды: іздеу, қарау, брондау, төлеу, бас тарту, пікір қалдыру, жүйені басқару.",
            "Функционалдық талаптар FR-01…FR-20 және функционалдық емес талаптар NFR-01…NFR-10 ретінде тұжырымдалды. Әр талапқа ISO/IEC 25010 сипаттамасы мен тәуекел деңгейі берілді (Test_Cases.xlsx → RTM парағы).",
            "Талаптар өлшенетін болу үшін нақты шекаралар белгіленді: брондау ұзақтығы 1–30 түн, жалпы жеңілдік 30 %-дан аспайды, 50 қатар пайдаланушы кезінде p95 < 800 мс, қате үлесі < 1 %, coverage ≥ 80 %.",
            "Тәуекелдер матрицасы (ықтималдық × әсер) құрылды. Ең жоғары балл алған тәуекелдер — қос брондау, жүктеме кезінде сервистің ілініп қалуы және қол жеткізуді бақылаудың бұзылуы. Тестілеу күші осы аймақтарға шоғырландырылды.",
            "RTM автоматты түрде жасалады: documentation/build_excel.py әр тест-кейсті талапқа байланыстырып, тест нәтижесін JUnit XML файлдарынан оқиды. Осылайша талаптың күйі (Passed / Failed / Not Run) қолмен емес, нақты орындалудан алынады.",
        ],
        "code": [
            (
                "backend/app/services/pricing.py",
                r"^MIN_NIGHTS",
                12,
                "Бизнес-ережелердің тұрақтылары (FR-07, FR-08)",
                [
                    "MIN_NIGHTS және MAX_NIGHTS — брондау ұзақтығы талабының (1–30 түн) кодтағы көрінісі; барлық тексерулер осы тұрақтыларға сүйенеді.",
                    "LONG_STAY_* және MAX_TOTAL_DISCOUNT — жеңілдік ережелері; талап өзгерсе, бір жерде ғана өзгертіледі (сүйемелдеу ыңғайлылығы).",
                ],
            ),
            (
                "backend/app/models.py",
                r"class Booking\(",
                40,
                "Booking моделі: деректер тұтастығы шектеулері",
                [
                    "CheckConstraint ережелері (nights 1–30, guests 1–8, check_in < check_out, статустар тізімі) дерекқор деңгейінде қате деректердің сақталуына жол бермейді.",
                    "Индекстер мен сыртқы кілттер (ForeignKey) сілтемелік тұтастықты қамтамасыз етеді.",
                ],
            ),
        ],
        "commands": ["python documentation/build_excel.py"],
        "charts": ["diagrams/architecture.png", "diagrams/er_diagram.png"],
        "shots": ["ui/WEB-01*chromium*.png"],
    },
    2: {
        "process": [
            "Test Strategy құжатында тестілеу деңгейлері (unit, integration, system, acceptance), түрлері (функционалдық, API, UI, өнімділік, қауіпсіздік, регрессия) және құралдар анықталды.",
            "Test Plan құжатында ауқым (in scope / out of scope), орта, кесте, рөлдер, тәуекелдер, Entry/Exit критерийлері мен тоқтату шарттары жазылды (documentation/Test_Plan.docx).",
            "Тест ортасы оқшауланды: демо дерекқор (qonaqhub) тестілермен бұзылмайды, ал әр pytest сессиясы qonaqhub_test дерекқорын нөлден құрады (DROP SCHEMA → alembic upgrade head → seed).",
            "Execution кезеңі RUN_ALL_TESTS.py арқылы автоматтандырылды: ол әр жиынды бөлек іске қосып, JUnit XML, HTML есеп, coverage және іске қосу тарихын (reports/history.jsonl) сақтайды.",
            "Closure кезеңінде Test Summary Report нақты сандармен дайындалды; табылған нақты ақаулар (BUG-001…BUG-003) және олардың түзетілуі тіркелді.",
        ],
        "code": [
            (
                "RUN_ALL_TESTS.py",
                r"^SUITES|^def run_suite|^def main",
                60,
                "Тест жиындарын іске қосушы",
                [
                    "Әр жиын жеке pytest процесінде орындалады, сондықтан бір жиынның құлауы басқасына әсер етпейді.",
                    "Нәтижелер JUnit XML-дан оқылады (сандар қолмен жазылмайды) және reports/test_results.json файлына жазылады.",
                ],
            ),
            (
                "tests/conftest.py",
                r"^@pytest.fixture\(scope=\"session\"",
                20,
                "Тест ортасын дайындау (Environment Setup)",
                [
                    "session деңгейіндегі fixture бүкіл сессияға бір рет: схеманы жою, миграция, демо деректерді жүктеу.",
                    "Осы тәсіл тесттердің қайталанатын болуын (Repeatable) қамтамасыз етеді.",
                ],
            ),
        ],
        "commands": ["python RUN_ALL_TESTS.py", "python RUN_ALL_TESTS.py unit api"],
        "charts": ["diagrams/stlc.png", "charts/tests_by_suite.png", "charts/test_history.png"],
        "shots": ["qa_center/dashboard*.png"],
    },
    3: {
        "process": [
            "Unit деңгейі: pricing.py, booking_state.py, validation.py модульдері дерекқорсыз тексерілді — функцияға кіріс беріліп, қайтарылған мән немесе ерекше жағдай (exception) тексеріледі.",
            "Integration деңгейі: FastAPI TestClient арқылы API шақырылып, нәтиже PostgreSQL-да тікелей SQL сұрауымен тексерілді (мысалы, құпиясөз хэш түрінде сақталғаны, брондау жазбасы, аудит журналы).",
            "Қос брондауды тексеру үшін threading.Barrier көмегімен 10 ағын бір сәтте бір нөмірге POST /api/bookings жібереді. Күтілетін нәтиже — тек бір 201 және тоғыз 409. Сонымен қатар сервис деңгейінде 5 ағын және тікелей SQL INSERT арқылы EXCLUDE шектеуі тексерілді.",
            "System деңгейі: бір тест бүкіл пайдаланушы жолын өтеді — тіркелу → email растау → кіру → іздеу → баға есептеу → брондау → төлем → PDF → өзгерту → бас тарту.",
            "Acceptance деңгейі: AC-01…AC-10 бизнес-критерийлері (8 қала және 30+ қонақүй, қонақ брондай алмайды, 30 түн шегі, қос брондау жоқ, әкімші статистикасы, үш тіл т.б.).",
        ],
        "code": [
            (
                "tests/integration/test_booking_integration.py",
                r"^def test_concurrent_requests_only_one_wins",
                30,
                "10 параллель сұрау тесті",
                [
                    "Barrier(10) барлық ағындарды бір мезетте жібереді — нақты race condition жағдайы модельденеді.",
                    "Нәтиже Counter арқылы саналады: {201: 1, 409: 9}. Бұл SELECT … FOR UPDATE және EXCLUDE шектеуінің бірге жұмыс істейтінін дәлелдейді.",
                ],
            ),
            (
                "tests/system/test_system_e2e.py",
                r"^def test_full_journey",
                45,
                "Жүйелік E2E сценарий",
                [
                    "Бір тестте 10-нан астам API шақыруы ретімен орындалады; әр қадамның нәтижесі келесі қадамның кірісі болады (токен, booking id)."
                ],
            ),
            (
                "backend/app/services/booking_service.py",
                r"^def create_booking",
                45,
                "Брондау сервисі: блоктау және тексеру",
                [
                    "with_for_update(of=Room) — нөмір жолы транзакция соңына дейін бұғатталады; екінші транзакция күтеді де, кейін қиылысуды көреді.",
                    "IntegrityError (EXCLUDE шектеуі) ConflictError-ға түрлендіріліп, API 409 қайтарады — екінші қорғаныс қабаты.",
                ],
            ),
        ],
        "commands": ["python RUN_ALL_TESTS.py unit integration system acceptance"],
        "charts": ["diagrams/test_pyramid.png", "charts/tests_by_suite.png"],
        "shots": [],
    },
    4: {
        "process": [
            "Black-box: validate_stay() функциясының ішкі құрылымына қарамай, тек спецификация бойынша (1–30 түн) эквиваленттік кластар мен шекаралық мәндер таңдалды: 0, 1, 2, 29, 30, 31.",
            "Шешімдер кестесі үш шарттан тұрады: ұзақ тұру (7+ / 14+ түн), промокод бар-жоғы, промокодтың минималды түн шарты. R1–R8 ережелерінің әрқайсысы бөлек параметр ретінде тексерілді.",
            "State Transition: 5 күй × 5 күй = 25 ауысу толық матрица ретінде тексерілді; рұқсат етілгендері (5) True, қалғандары (20) False және InvalidTransitionError.",
            "White-box: validate_stay() функциясында 5 тәуелсіз жол бар (P1 — дұрыс, P2 — өткен күн, P3 — 365 күннен әрі, P4 — check_out ≤ check_in, P5 — 30 түннен көп). Әр жолға жеке тест жазылды → path coverage 100 %.",
            "Branch және condition coverage pytest-cov --cov-branch арқылы өлшенді; нақты пайыздар coverage есебінде.",
            "Толық path coverage шектеуі: мысалы, calculate_price() функциясында 4 тәуелсіз шарт бар → 2⁴ = 16 жол, ал бүкіл жүйеде жолдар саны экспоненциалды өседі; циклдер болса шексіз. Сондықтан тәуекелге негізделген жолдар таңдалады.",
        ],
        "code": [
            (
                "backend/app/services/pricing.py",
                r"^def validate_stay",
                25,
                "validate_stay(): тексерілетін функция",
                [
                    "Әр if — жеке тармақ (branch); әр raise — жеке жол (path). Шарттардың реті маңызды: алдымен өткен күн, содан кейін ұзақтық."
                ],
            ),
            (
                "tests/unit/test_blackbox.py",
                r"^@pytest.mark.parametrize\(\"nights\"",
                30,
                "BVA және EP тесттері",
                [
                    "parametrize бір тест логикасын бірнеше шекаралық мәнмен орындайды; есепте әр мән бөлек тест ретінде көрінеді."
                ],
            ),
            (
                "tests/unit/test_whitebox.py",
                r"^def test_all_paths_of_validate_stay",
                30,
                "Path coverage тесті",
                ["P1–P5 жолдарының әрқайсысы үшін кіріс деректер мен күтілетін қате коды кестесі берілген."],
            ),
        ],
        "commands": [
            "python -m pytest tests/unit/test_blackbox.py tests/unit/test_whitebox.py -v --cov=backend/app --cov-branch"
        ],
        "charts": ["diagrams/booking_states.png", "charts/coverage_by_file.png"],
        "shots": [],
    },
    5: {
        "process": [
            "Тест-кейстер модульдер бойынша жобаланды: Auth, Security, Search, Booking, Pricing, Database, Payment, Account, Reviews, Admin, API, UI, Performance, Reliability.",
            "Әр кейс үшін талап бойынша бағандар толтырылды: Test Case ID, Requirement ID, Module, Test Scenario, Preconditions, Test Data, Test Steps, Expected Result, Actual Result, Priority, Severity, Status, Automation Status.",
            "Actual Result және Status бағандары автоматты түрде нақты JUnit XML (pytest, Playwright) және өнімділік есебінен толтырылады. Орындалмаған кейс «Not Run» болып қалады.",
            "Тест сценарийлері (TS-01…TS-14), чек-лист және Bug Report бөлек парақтарда берілген. Bug Report-та нақты ақаулар (BUG-, SEC-) мен оқу ақаулары (EDU-) бөлек белгіленген.",
        ],
        "code": [
            (
                "documentation/build_excel.py",
                r"^def status_of",
                22,
                "Тест-кейс мәртебесін нақты нәтижеден алу",
                [
                    "Тест бірнеше рет (мысалы, үш браузерде) орындалса, кемінде біреуі құласа, кейс Failed болады — нәтиже жасырылмайды."
                ],
            )
        ],
        "commands": ["python documentation/build_excel.py"],
        "charts": ["charts/testcases_status.png"],
        "shots": [],
    },
    6: {
        "process": [
            "Unit тесттер AAA үлгісімен жазылды. Мысалы, test_calculate_nights_aaa: Arrange — күндерді дайындау, Act — calculate_nights() шақыру, Assert — нәтиже 2.",
            "Позитивті, негативті, шекаралық және exception тесттері бөлек функциялар ретінде жазылды; exception тесттерде pytest.raises(BookingRuleError) және қате коды тексеріледі.",
            "Fixtures: promo fixture промокод ережесін береді; conftest-тегі user, admin, free_slot fixtures интеграциялық тесттерді тәуелсіз етеді (әр тест өз пайдаланушысын тіркейді).",
            "Mock: MagicMock сессиясы арқылы pay_booking() функциясы дерекқорсыз тексеріледі — db.add бір рет шақырылғаны assert_called_once() арқылы тексеріледі.",
            "Stub: patch.object(booking_service, 'find_promo') алдын ала дайын промокод қайтарады — quote() функциясы дерекқорсыз есептеледі.",
            "Coverage: pytest --cov=backend/app --cov-branch; HTML есебі reports/coverage/html/index.html, JUnit XML — reports/pytest/unit.xml.",
        ],
        "code": [
            (
                "tests/unit/test_pricing.py",
                r"^def test_calculate_nights_aaa",
                40,
                "AAA үлгісі мен шекаралық тесттер",
                [
                    "# Arrange / # Act / # Assert түсініктемелері тест құрылымын көрсетеді.",
                    "@pytest.mark.parametrize шекаралық мәндерді (6/7/13/14 түн) бір функциямен тексереді.",
                ],
            ),
            (
                "tests/unit/test_mock_stub.py",
                r"^def test_pay_booking_success_with_mock_session",
                30,
                "Mock және Stub",
                ["Mock мінез-құлықты (шақыру саны мен аргументтерін) тексереді; Stub тек дайын жауап береді."],
            ),
        ],
        "commands": ["python RUN_ALL_TESTS.py unit", "python -m pytest tests/unit --cov=backend/app --cov-report=html"],
        "charts": ["charts/coverage_by_file.png", "charts/tests_by_suite.png"],
        "shots": [],
    },
    7: {
        "process": [
            "Жұмыс жобасын бұзбау үшін бес оқу ақауы debugging/buggy/ қалтасындағы бөлек файлдарға орналастырылды: SyntaxError, ZeroDivisionError (Runtime), Logical error, TypeError, NameError.",
            "run_debugging_demo.py әр файлды бөлек Python процесінде іске қосып, exit code, stdout және stderr (stack trace) мәндерін reports/debugging/ ішіне жазады.",
            "pdb сессиясы автоматты түрде орындалды: b calculate_nights → c → n → p nights → bt → c. Жазбада nights = 3 екені көрінеді, ал (check_out − check_in).days = 2.",
            "breakpoint() функциясы PYTHONBREAKPOINT айнымалысы арқылы басқарылатыны көрсетілді (PYTHONBREAKPOINT=0 — өшіру).",
            "logging_demo.py ақауды журнал арқылы табуды көрсетеді: DEBUG деңгейінде аралық мәндер, ERROR деңгейінде күтілмеген нәтиже.",
            "Түзетілген нұсқалар debugging/fixed/ қалтасында; tests/unit/test_debugging_retest.py — қайта тестілеу (retest).",
        ],
        "code": [
            (
                "debugging/buggy/e3_logical_error.py",
                r"^def calculate_nights|^from",
                25,
                "Логикалық қатесі бар код",
                [
                    "(check_out - check_in).days + 1 — «қоршау бағаны» (off-by-one) қатесі: түн саны күндер айырмасына тең болуы керек."
                ],
            ),
            (
                "debugging/fixed/e3_logical_error.py",
                r"^def calculate_nights|^from",
                25,
                "Түзетілген код",
                ["+1 алынып тасталды; retest тесті 50 000 ₸ күтеді."],
            ),
            (
                "debugging/logging_demo.py",
                r"^import|^\"\"\"",
                40,
                "logging арқылы отладка",
                ["basicConfig формат жолы уақыт, деңгей, модуль және жол нөмірін қосады."],
            ),
        ],
        "commands": ["python debugging/run_debugging_demo.py", "python -m pdb debugging/buggy/e3_logical_error.py"],
        "charts": ["charts/debugging_before_after.png"],
        "shots": ["debugging/*.png"],
    },
    8: {
        "process": [
            "Бірінші өту (before) — код жазылғаннан кейін бірден, ешқандай түзетусіз орындалды: security/run_static_analysis.py --label before.",
            "Табылған мәселелер кодты өзгерту арқылы түзетілді. Ережелерді өшіру тек негізделген жағдайда рұқсат етілді (мысалы, FastAPI-дегі Depends() үшін B008 — бұл фреймворктің ресми үлгісі).",
            "Екінші өту (after) сол командамен орындалып, нәтижелер reports/static/summary.json ішінде салыстырылды.",
            "Code Review чек-листі және Pull Request үлгісі дайындалды (.github/pull_request_template.md).",
        ],
        "code": [
            (
                "security/run_static_analysis.py",
                r"^def ruff",
                40,
                "Статикалық талдау құралдарын іске қосу",
                ["Әр құралдың шығысы JSON түрінде сақталады және ережелер бойынша топтастырылады."],
            ),
            (
                "pyproject.toml",
                r"^\[tool.ruff",
                40,
                "Ruff, mypy, pylint конфигурациясы",
                [
                    "select тізімі: E, F, W (PEP 8), I (импорттар), B (bugbear), S (bandit ережелері), UP, SIM, PL, RUF, N.",
                    "mypy strict = true және pydantic.mypy плагині.",
                ],
            ),
        ],
        "commands": [
            "python security/run_static_analysis.py --label before",
            "python security/run_static_analysis.py --label after",
        ],
        "charts": ["charts/static_before_after.png"],
        "shots": [],
    },
    9: {
        "process": [
            "API-дің барлық негізгі ресурстары тексерілді: денсаулық, қалалар, қонақүйлер (сүзгілер, сұрыптау, беттеу), қолжетімділік, баға есебі, тіркелу/кіру, брондау CRUD, төлем, таңдаулылар, әкімші CRUD, есептер, OpenAPI келісімшарты, метрикалар.",
            "Әр сценарийде статус код, JSON Schema (jsonschema кітапханасы), Content-Type, қауіпсіздік тақырыптары және жауап уақыты тексеріледі.",
            "Postman коллекциясы build_collections.py скриптімен генерацияланады: 47 сұрау, әрқайсысында pm.test() тексерулері; Environment файлы baseUrl және демо аккаунттарды береді (құпиясөздер secret түрінде).",
            "Newman CLI арқылы коллекция автоматты түрде іске қосылып, JSON, JUnit және HTML есептер шығарылады.",
        ],
        "code": [
            (
                "tests/api/test_rest_api.py",
                r"^HOTEL_CARD_SCHEMA",
                30,
                "JSON Schema келісімшарттары",
                ["required өрістер мен типтер — API келісімшартының тексерілетін бөлігі."],
            ),
            (
                "tests/api/test_rest_api.py",
                r"^def test_api31_create_booking_schema_and_headers",
                20,
                "POST /api/bookings тесті",
                [
                    "Бір тест статус кодты, схеманы, Cache-Control: no-store және X-Content-Type-Options тақырыптарын тексереді."
                ],
            ),
            (
                "postman/build_collections.py",
                r"^def req\(",
                25,
                "Postman сұрауын генерациялау",
                ["Tests скрипттері pm.test() түрінде JavaScript массиві ретінде жазылады."],
            ),
        ],
        "commands": ["python RUN_ALL_TESTS.py api", "python postman/run_newman.py api"],
        "charts": ["charts/api_results.png"],
        "shots": ["swagger*.png", "postman/*.png"],
    },
    10: {
        "process": [
            "UI тесттері бөлек ортада орындалады: playwright.config.ts webServer арқылы backend-ті 8002 портта (qonaqhub_test дерекқоры) және frontend-ті 5175 портта іске қосады, сондықтан демо деректер өзгермейді.",
            "Элементтер data-testid атрибуттары арқылы табылады; Playwright автоматты күту механизмі қолданылады (expect(locator).toBeVisible()).",
            "Тексерілген функциялар: басты бет, іздеу, сүзгілер, сұрыптау, нәтиже жоқ хабарламасы, қонақүй беті, тіл ауыстыру, 404, желі қатесін өңдеу (page.route арқылы API сұрауын үзу), пернетақта навигациясы, кіру/шығу, валидация, толық брондау, бас тарту, әкімші панелі, RBAC, бейімделгіштік.",
            "Жобалар: chromium, firefox, webkit (desktop) және mobile-chrome (Pixel 7), tablet-safari (iPad) — тек @responsive тесттері.",
            "Артефактілер: әр тесттің скриншоты (screenshot: on), құлаған тесттер үшін видео мен trace; HTML есеп reports/playwright/html.",
        ],
        "code": [
            (
                "tests/ui/playwright.config.ts",
                r"projects",
                30,
                "Playwright жобалары мен артефактілер",
                ["testMatch/grep арқылы @responsive тесттері тек мобильді жобаларда орындалады."],
            ),
            (
                "tests/ui/specs/02_auth_booking.spec.ts",
                r"WEB-19",
                45,
                "Толық брондау сценарийі",
                ["Тест тіркелуден бас тартуға дейінгі жолды UI арқылы өтеді және әр кезеңде скриншот сақтайды."],
            ),
        ],
        "commands": [
            "cd tests/ui && npx playwright test",
            "npx playwright test --project=chromium --headed",
            "npx playwright show-trace <trace.zip>",
        ],
        "charts": ["charts/playwright_by_project.png"],
        "shots": ["ui/*.png"],
    },
    11: {
        "process": [
            "Барлық жүктеме тек локалды серверге (127.0.0.1:8000) жіберілді; run_performance.py басқа хостқа бағыттауға мүмкіндік бермейді, ал .run/perf.stop файлы немесе QA Center «Тоқтату» батырмасы тестті тоқтатады.",
            "Сценарий: қала бойынша іздеу → қонақүй беті → қалалар тізімі → 1 секунд think time. k6, JMeter және Locust-та бірдей жол қолданылды.",
            "Жүктеме деңгейлері: 10, 50, 100, 200 VU, әрқайсысы 60 секунд. Load A: 50 VU × 2 минут. Stress B: 50 → 100 → 200 → 400 VU (әр саты 30 с тұрақты). Spike: 5 → 200 → 5. Soak: 20 VU (уақыт шектеулі болғандықтан қысқартылған, есепте көрсетілген).",
            "Ресурстар: psutil арқылы backend процесінің CPU мен RSS жады, жүйенің CPU/RAM, loopback трафигі; PostgreSQL pg_stat_database (транзакциялар, оқылған жолдар, cache hit, қосылымдар); docker stats.",
            "Әр іске қосудан кейін recovery тексерісі: /api/health жауабы және «idle in transaction» күйіндегі ілінген сессиялар саны.",
            "Алғашқы іске қосуда нақты ақау анықталды (BUG-003): 100+ VU кезінде сервер жауап беруді тоқтатты. Ақау зерттеліп, түзетіліп, барлық эксперименттер қайта орындалды; «дейін» нәтижелері reports/performance/before_fix ішінде сақталған.",
        ],
        "code": [
            (
                "performance/k6/qonaqhub_load.js",
                r"^const PROFILES",
                40,
                "k6 профильдері мен thresholds",
                [
                    "thresholds: http_req_duration p(95)<800 және http_req_failed rate<0.01 — k6 нәтижесін автоматты pass/fail етеді.",
                    "stage тегі әр сұрауды Stress сатысымен белгілейді — сатылар бойынша p95 бөлек есептеледі.",
                ],
            ),
            (
                "performance/run_performance.py",
                r"^def measured",
                30,
                "Өлшеу және ресурстарды жинау",
                ["Әр эксперимент алдында және кейін pg_stat_database мәндері алынып, айырмасы есептеледі."],
            ),
            (
                "backend/app/main.py",
                r"^API_SLOTS",
                20,
                "BUG-003 түзетуі: admission control",
                ["Шектен тыс сұраулар event loop-та күтеді, ағын да, дерекқор қосылымы да ұсталмайды; 10 с кейін 503."],
            ),
        ],
        "commands": [
            "python performance/run_performance.py all",
            "python performance/analyze_performance.py",
            "k6 run -e VUS=50 -e DURATION=60s performance/k6/qonaqhub_load.js",
        ],
        "charts": [
            "charts/perf_p95_vs_vu.png",
            "charts/perf_rps_vs_vu.png",
            "charts/perf_k6_percentiles.png",
            "charts/perf_resources.png",
            "charts/perf_stress_stages.png",
            "charts/perf_spike.png",
            "charts/perf_bug003_before_after.png",
        ],
        "shots": ["grafana*.png"],
    },
    12: {
        "process": [
            "OWASP Top 10 категориялары бойынша автотесттер жазылды (tests/security): A01 (рұқсатсыз қол жеткізу, IDOR, mass assignment), A02 (құпиясөз ешқашан қайтарылмайды), A03 (SQL инъекция, XSS), A04 (бизнес-логика: екі рет төлеу, теріс баға), A05 (тақырыптар, CORS, stack trace жоқ), A07 (brute force, JWT шабуылдары, бұғатталған пайдаланушы), A09 (аудит журналы).",
            "SAST: Bandit кодтағы қауіпті үлгілерді іздеді; SCA: pip-audit Python тәуелділіктерін белгілі осалдықтар базасымен салыстырды.",
            "DAST: OWASP ZAP Docker образы локалды backend-ке қарсы Baseline (пассивті) және OpenAPI негізіндегі API scan жүргізді. API scan белсенді ережелерді қамтитындықтан, ол бөлек backend данасына (порт 8003, тест дерекқоры) жіберілді.",
            "Нәтижелер жіктелді (High / Medium / Low / Informational), әр ескертуге түсініктеме мен ұсыныс берілді.",
        ],
        "code": [
            (
                "tests/security/test_security.py",
                r"^def test_a07_jwt_alg_none_rejected",
                30,
                "JWT шабуылдарын тексеру",
                ["alg=none токені және басқа кілтпен қол қойылған токен 401 алуы тиіс."],
            ),
            (
                "backend/app/security.py",
                r"^def hash_password",
                30,
                "Құпиясөзді хэштеу",
                [
                    "PBKDF2-HMAC-SHA256, 16 байт кездейсоқ тұз, 600 000 итерация; салыстыру hmac.compare_digest арқылы (уақыт шабуылынан қорғау)."
                ],
            ),
        ],
        "commands": [
            "python RUN_ALL_TESTS.py security",
            "python security/run_static_analysis.py",
            "python security/run_zap.py baseline",
            "python security/run_zap.py api",
        ],
        "charts": ["diagrams/security_architecture.png", "charts/security_findings.png"],
        "shots": ["zap/*.png"],
    },
    13: {
        "process": [
            "Тесттерге маркерлер берілді: smoke (жүйе тірі ме), sanity (өзгерген аймақтың негізгі логикасы), regression, басымдықтар p1–p3.",
            "Baseline: негізгі ветка (main) бойынша smoke → sanity → regression (p1 → p2 → p3) ретімен орындалды.",
            "Flaky іздеу: кодты өзгертпей толық жиын 5 рет орындалып, әр тесттің нәтижелері салыстырылды.",
            "Бақыланатын регрессия: regression/max-nights-20 веткасында pricing.py ішінде MAX_NIGHTS = 20 коммит ретінде енгізілді.",
            "Test Impact Analysis: өзгерген модульді (pricing) импорттайтын немесе брондау API-ін шақыратын тест файлдары таңдалды.",
            "Түзету коммитінен кейін алдымен тек құлаған тесттер (Retesting), содан кейін бүкіл жиын (Retest-All) орындалды. Нәтижелер reports/regression/summary.json ішінде.",
        ],
        "code": [
            (
                "tests/regression/test_regression_suite.py",
                r"^@pytest.mark.sanity",
                30,
                "Маркерленген регрессиялық тесттер",
                ["reg004 29 және 30 түнді тексереді — MAX_NIGHTS 20 болса, бұл тест құлайды."],
            ),
            (
                "tests/regression/run_regression_experiment.py",
                r"^def main",
                45,
                "Экспериментті автоматтандыру",
                ["Git ветка жасау, ақау коммиті, тесттер, түзету коммиті және main-ге қайту — бәрі бір скриптте."],
            ),
        ],
        "commands": [
            "python tests/regression/run_regression_experiment.py 5",
            "python -m pytest -m smoke",
            'python -m pytest -m "regression and p1"',
        ],
        "charts": ["charts/regression_before_after.png", "charts/flaky_runs.png"],
        "shots": [],
    },
    14: {
        "process": [
            "Git репозиторийі құрылды (main ветка); оқу ақаулары бөлек веткаларда: regression/max-nights-20 және ci/failing-demo.",
            ".github/workflows/ci.yml сегіз job-тан тұрады: build → static-analysis, tests → ui-tests, security → quality-gate → docker → deploy-test. needs: тізбегі алдыңғы кезең сәтсіз болса келесісін тоқтатады.",
            "Quality Gate: барлық тест өтуі, coverage ≥ 80 % (--cov-fail-under=80), Bandit Medium/High жоқ, pip-audit осалдығы жоқ.",
            "GitHub Actions іске қосу үшін репозиторийді GitHub-қа жүктеу керек — бұл пайдаланушының GitHub авторизациясын қажет етеді (Requires Manual Action). Сондықтан pipeline кезеңдері ci_local.py арқылы локалды түрде нақты орындалды.",
            "Failed pipeline: ci/failing-demo веткасында 14+ түн жеңілдігі 10 %-дан 15 %-ға өзгертілді → Testing кезеңі құлады, қалған кезеңдер өткізілді (skipped). Түзету коммитінен кейін pipeline толық жасыл болды.",
        ],
        "code": [
            (
                ".github/workflows/ci.yml",
                r"^jobs:",
                60,
                "CI pipeline (GitHub Actions)",
                [
                    "services: postgres — тест дерекқоры CI ішінде контейнер ретінде көтеріледі.",
                    "upload-artifact — есептер artifact ретінде сақталады.",
                ],
            ),
            (
                "ci_local.py",
                r"^def run_pipeline",
                35,
                "Pipeline-ды локалды орындау",
                ["Кезеңдер ci.yml-дегідей ретпен; бір кезең құласа, келесілері skipped."],
            ),
            (
                "Dockerfile",
                r"^FROM",
                25,
                "Backend Docker образы",
                ["Multi-stage build және root емес пайдаланушы (qonaq)."],
            ),
        ],
        "commands": ["python ci_local.py --demo", "docker build -t qonaqhub-backend ."],
        "charts": ["diagrams/cicd.png", "charts/cicd_pipelines.png"],
        "shots": [],
    },
    15: {
        "process": [
            "9-дәрістің 1-тапсырмасы: GET, POST, PUT, PATCH, DELETE сұраулары Postman коллекциясында Tests скрипттерімен орындалды.",
            "2-тапсырма: 6 тест-кейс (TC-L9-01 оң; TC-L9-02…04 теріс: токенсіз, күндер кері, жоқ нөмір; TC-L9-05/06 шекаралық: 30 және 31 түн).",
            "3-тапсырма: pytest тесттері статус кодты, міндетті өрістерді және олардың типтерін тексереді (tests/api/test_lecture9_tasks.py).",
            "4-тапсырма: QonaqHub_L9_Failure_Analysis коллекциясы әдейі қате URL (404), қате күтілім (9 қала) және қате тип күтеді — құлау себептері талданды.",
            "5-тапсырма: екі интеграциялық сценарий (тіркелу→брондау→бас тарту; әкімші қонақүй жасайды → қонақ көреді → жойылады).",
            "Интеграциялық тізбек: Register → Verify → Login → Search → Availability → Create → Get → PUT → Cancel → History. Токен және ID-лер pm.collectionVariables арқылы автоматты беріледі.",
            "Тізбектен кейін verify_db_integrity.py PostgreSQL-ге тікелей сұрау жасап, деректер тұтастығын тексереді: пайдаланушы расталған, брондау осы пайдаланушыға тиесілі, күй cancelled, түн саны күндерге сай, сома дұрыс, аудит журналында create → modify → cancel.",
        ],
        "code": [
            (
                "postman/build_collections.py",
                r"Practice 15|def chain|CHAIN",
                40,
                "Интеграциялық тізбек",
                ["Әр сұраудың Tests скрипті келесі сұрауға қажет мәнді айнымалыға сақтайды."],
            ),
            (
                "postman/verify_db_integrity.py",
                r"^def main",
                45,
                "PostgreSQL тұтастық тексерісі",
                ["Тек оқу сұраулары; нәтиже reports/postman/db_integrity.json."],
            ),
            ("tests/api/test_lecture9_tasks.py", r"^def test_tc_l9_01", 40, "9-дәріс тапсырмалары pytest-те", []),
        ],
        "commands": ["python postman/run_newman.py", "python postman/verify_db_integrity.py"],
        "charts": ["charts/newman_results.png"],
        "shots": ["postman/*.png"],
    },
    16: {
        "process": [
            "1-кезең: сайттың негізгі функциялары анықталды — тіркелу, кіру, іздеу, қонақүйді қарау, брондау, жеке кабинет, әкімші панелі.",
            "2-кезең: WEB-01…WEB-24 тест-кейстері жазылды (позитивті, негативті, шекаралық).",
            "3-кезең: қолмен тестілеу — формалар, навигация, қате хабарламалары, DevTools Network қойындысында API сұраулары мен статус кодтары тексерілді; нәтижелер чек-листте.",
            "4-кезең: Playwright автотесттері — бетті ашу (WEB-01), элементтің көрінуі (WEB-15), функционалдық әрекет (WEB-05, WEB-19).",
            "5-кезең: табылған ақаулар Bug Report форматында тіркелді.",
        ],
        "code": [
            ("tests/ui/specs/01_public.spec.ts", r"WEB-01", 30, "Бетті ашу және элементтердің көрінуі", []),
            (
                "tests/ui/specs/01_public.spec.ts",
                r"WEB-10",
                25,
                "Желі қатесін өңдеу",
                ["page.route() API сұрауын үзеді — интерфейс құламай, түсінікті хабарлама көрсетуі тиіс."],
            ),
        ],
        "commands": ["cd tests/ui && npx playwright test --project=chromium"],
        "charts": ["charts/playwright_by_project.png"],
        "shots": ["ui/*.png", "manual/*.png"],
    },
    17: {
        "process": [
            "Әділ салыстыру үшін екі құралда бірдей жол (3 GET сұрау + 1 с think time), бірдей VU саны (10/50/100/200) және бірдей ұзақтық (60 с) қолданылды.",
            "JMeter CLI режимінде іске қосылды (jmeter -n -t qonaqhub_load.jmx -Jusers=N -Jduration=60), нәтиже .jtl файлынан және HTML дашбордтан алынды.",
            "k6 нәтижесі handleSummary() арқылы JSON-ға жазылды; thresholds тест нәтижесін автоматты бағалады.",
            "Кесте: Users | Average RT | p95 | RPS | Error % (11-дәріс үлгісі бойынша) және ресурстар.",
            "Load A (50 VU × 2 мин) және Stress B (50→100→200→400) эксперименттері k6-да орындалды; Stress B үшін әр сатының p95 мәні бөлек есептелді.",
        ],
        "code": [
            (
                "performance/jmeter/qonaqhub_load.jmx",
                r"ThreadGroup",
                30,
                "JMeter Thread Group",
                ["Пайдаланушылар саны мен ұзақтық -J параметрлерімен беріледі."],
            ),
            ("performance/k6/qonaqhub_load.js", r"^export default function", 20, "k6 сценарийі", []),
        ],
        "commands": [
            "jmeter -n -t performance/jmeter/qonaqhub_load.jmx -Jusers=50 -Jduration=60 -l out.jtl -e -o html",
            "k6 run -e VUS=50 performance/k6/qonaqhub_load.js",
        ],
        "charts": ["charts/perf_p95_vs_vu.png", "charts/perf_rps_vs_vu.png", "charts/perf_stress_stages.png"],
        "shots": [],
    },
    18: {
        "process": [
            "1-нұсқа (локалды ZAP + Chrome): ZAP Desktop 127.0.0.1:8080 портында тыңдайды. Chrome жүйе баптауларын өзгертпеу үшін бөлек профильмен және --proxy-server=127.0.0.1:8080 параметрімен ашылады. localhost трафигі проксиге баруы үшін --proxy-bypass-list=<-loopback> қолданылады.",
            "2-нұсқа (ZAP Docker + басқа браузер): docker compose --profile security up -d zap → контейнер 127.0.0.1:8090 портында. WebKit/Safari прокси ретінде 127.0.0.1:8090 қолданады; контейнерден хостқа host.docker.internal арқылы қосылады.",
            "Docker прокси жұмыс істейтіні нақты тексерілді: сұраулар прокси арқылы жіберіліп, ZAP API (History, Sites, Alerts) арқылы кері оқылды — reports/security/zap_proxy_check.json.",
            "Apple Silicon ерекшелігі: ghcr.io/zaproxy/zaproxy:stable образы arm64 архитектурасын қолдайды, эмуляция қажет емес.",
            "Қалпына келтіру: жүйелік прокси баптаулары өзгертілмеді (бөлек профиль/параметр қолданылды); контейнер docker compose stop zap арқылы тоқтатылады. Safari macOS-та жүйелік проксиді қолданады — оны өзгерту пайдаланушы рұқсатын қажет етеді (Requires Manual Action, нұсқаулық security/PROXY_SETUP_KK.md).",
        ],
        "code": [
            (
                "security/run_zap.py",
                r"^def proxy_check",
                30,
                "Docker прокси арқылы трафикті тексеру",
                ["urllib ProxyHandler сұрауды 127.0.0.1:8090 арқылы жібереді; кейін ZAP API History оқылады."],
            ),
            (
                "docker-compose.yml",
                r"^  zap:",
                15,
                "ZAP сервисі (profile security)",
                ["api.disablekey тек локалды 127.0.0.1 портқа байланған контейнер үшін."],
            ),
        ],
        "commands": [
            "python security/run_zap.py proxy-up",
            "python security/run_zap.py proxy-check",
            "python security/run_zap.py proxy-down",
        ],
        "charts": ["diagrams/proxy_scheme.png"],
        "shots": ["proxy/*.png"],
    },
    19: {
        "process": [
            "Security workflow (.github/workflows/security.yml) төрт job-тан тұрады: sast (Bandit + Ruff S ережелері), sca (pip-audit + npm audit), dast (ZAP Baseline + API scan), security-gate.",
            "Security Quality Gate: ZAP JSON есебінен riskcode = 3 (High) ескертулер саналады; 0-ден көп болса, job exit 1 қайтарады. Bandit -ll (Medium/High) және pip-audit те gate ретінде жұмыс істейді.",
            "Барлық есептер HTML және JSON форматында actions/upload-artifact арқылы сақталады.",
            "Локалды түрде дәл сол тексерулер нақты орындалды: python security/run_zap.py baseline, python security/run_static_analysis.py.",
        ],
        "code": [(".github/workflows/security.yml", r"^jobs:", 70, "Security workflow", [])],
        "commands": ["python security/run_zap.py baseline", "python security/run_static_analysis.py"],
        "charts": ["diagrams/security_architecture.png", "charts/security_findings.png"],
        "shots": ["zap/*.png"],
    },
}

TOOLS_DESC = {
    "pytest": "Python тест фреймворкі: тесттерді табу, fixtures, parametrize, маркерлер, есептер",
    "Playwright": "Браузерлерді (Chromium, Firefox, WebKit) басқаратын UI автоматтандыру құралы",
    "Postman": "API сұрауларын қолмен және скрипттермен тексеру, коллекциялар",
    "Newman": "Postman коллекцияларын командалық жолдан іске қосу (CI үшін)",
    "k6": "JavaScript сценарийлері бар жүктеме генераторы (Go), thresholds",
    "JMeter": "Java негізіндегі жүктеме тестілеу құралы, .jmx жоспарлары, HTML дашборд",
    "Locust": "Python-да пайдаланушы мінез-құлқын сипаттайтын жүктеме құралы",
    "OWASP ZAP": "Ашық DAST сканері және intercepting proxy",
    "Bandit": "Python кодының қауіпсіздігін статикалық талдау (SAST)",
    "pip-audit": "Python тәуелділіктеріндегі белгілі осалдықтарды тексеру (SCA)",
    "Ruff": "Жылдам linter: PEP 8, импорттар, bugbear, қауіпсіздік ережелері",
    "Pylint": "Код сапасын бағалау (0–10), стиль және дизайн ескертулері",
    "mypy": "Типтерді статикалық тексеру (strict режим)",
    "Docker": "Контейнерлер: PostgreSQL, ZAP, backend образы",
    "GitHub Actions": "CI/CD pipeline-дарын орындау платформасы",
    "PostgreSQL": "Реляциялық ДҚБЖ; шектеулер, транзакциялар, EXCLUDE",
}
