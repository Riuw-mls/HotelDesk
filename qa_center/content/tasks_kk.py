"""19 практикалық тапсырманың қазақша мазмұны.

Бір дереккөз: QA Center беттері де, Word-есептер (documentation/build_docs.py) де осы файлды қолданады.
Сандық нәтижелер мұнда ЖАЗЫЛМАЙДЫ — олар reports/ ішіндегі нақты файлдардан алынады.
"""

from __future__ import annotations

STUDENT = "Мелс Фариза"
GROUP = "АЖ-43"
DISCIPLINE = "Талдау, тестілеу және түзету қосымшалары"
PROJECT = "QonaqHub — Қазақстан қонақүйлерін іздеу және брондау ақпараттық жүйесі"

TASKS: list[dict] = [
    {
        "n": 1,
        "lecture": 1,
        "title": "Бағдарламалық қосымшаның сапасын талдау және тестілеу талаптарын анықтау",
        "short": "Сапа талдауы, ISO/IEC 25010, талаптар, тәуекелдер, RTM",
        "goal": "QonaqHub жүйесінің функционалдық және функционалдық емес талаптарын анықтау, ISO/IEC 25010 моделі бойынша сапа сипаттамаларын өлшенетін критерийлерге айналдыру, тәуекелдер матрицасын және талаптардың ізденімділік матрицасын (RTM) құру.",
        "theory": [
            "Бағдарламалық қамтамасыз ету сапасы — өнімнің белгіленген және болжанған қажеттіліктерді қанағаттандыру дәрежесі. ISO/IEC 25010 стандарты өнім сапасын 8 сипаттамаға бөледі: функционалдық сәйкестік, өнімділік тиімділігі, үйлесімділік, қолданылу ыңғайлылығы, сенімділік, қауіпсіздік, сүйемелдеу ыңғайлылығы және тасымалдануы.",
            "Қате (error) — адамның әрекеті, ақау (defect/bug) — кодтағы немесе құжаттағы кемшілік, ал істен шығу (failure) — ақаудың орындалу кезінде байқалуы. Мысалы, түн санын есептеуде «+1» қосып қою — қате, кодтағы жол — ақау, клиентке артық түн үшін шот шығуы — failure.",
            "Тестілеу талаптары өлшенетін болуы тиіс: «жүйе жылдам болуы керек» емес, «50 қатар пайдаланушы кезінде іздеу API-нің p95 жауап уақыты 800 мс-тан аспауы керек».",
        ],
        "tools": [
            "Word/Excel (талаптар, RTM)",
            "ISO/IEC 25010 моделі",
            "pytest (талаптарды тексеру)",
            "QA Center (RTM беті)",
        ],
        "steps": [
            "QonaqHub жобасының сипаттамасы мен рөлдерін (Guest, User, Admin) анықтау.",
            "Функционалдық талаптарды FR-01…FR-20 түрінде жазу (іздеу, сүзгі, брондау, төлем имитациясы, бас тарту, әкімші панелі т.б.).",
            "Функционалдық емес талаптарды NFR-01…NFR-10 түрінде жазу (өнімділік, қауіпсіздік, қолжетімділік, тілдер, бейімделгіштік).",
            "Әр талапты ISO/IEC 25010 сипаттамасына байланыстырып, өлшенетін критерий беру.",
            "Тәуекелдер матрицасын (ықтималдық × әсер) құру.",
            "RTM: әр талапқа тест-кейстер мен автотесттерді байланыстыру (reports/rtm.json, Test_Cases.xlsx).",
        ],
        "code": [
            {
                "path": "backend/app/services/pricing.py",
                "explain": "Бизнес-ережелер (1–30 түн, жеңілдіктер) — FR-07, FR-08 талаптарының іске асырылуы.",
            },
            {
                "path": "backend/app/models.py",
                "explain": "14 кестелік деректер моделі — деректер тұтастығы талаптары (CHECK, UNIQUE, FK).",
            },
        ],
        "run": ["acceptance"],
        "screenshots": ["ui/home_chromium.png", "qa_center/rtm*.png"],
        "reports": [
            {"label": "RTM (JSON)", "path": "reports/rtm.json"},
            {"label": "Test cases Excel", "path": "documentation/Test_Cases.xlsx"},
        ],
        "conclusion": "Талаптар өлшенетін түрде тұжырымдалды, әр талап кемінде бір тестпен жабылды; ең жоғары тәуекелдер — қос брондау, қол жеткізуді бақылаудың бұзылуы және төлем логикасы, сондықтан оларға тесттердің ең көп үлесі бөлінді.",
        "defense": "Бұл тапсырмада мен QonaqHub жүйесінің сапасын ISO/IEC 25010 бойынша талдадым. Әр сапа сипаттамасына өлшенетін метрика бердім: мысалы, өнімділік үшін p95 < 800 мс, қауіпсіздік үшін әкімші API-іне қарапайым пайдаланушы 403 алуы тиіс. Тәуекелдер матрицасында ең маңыздысы — қос брондау, сондықтан оны интерфейсте ғана емес, сервер мен PostgreSQL деңгейінде де тексердім. RTM кестесі әр талаптың қай тестпен тексерілгенін көрсетеді — бұл талаптардың тестілеумен толық жабылғанын дәлелдейді.",
        "questions": [
            {
                "q": "ISO/IEC 25010 қанша сипаттамадан тұрады?",
                "a": "Өнім сапасы моделінде 8 сипаттама: Functional suitability, Performance efficiency, Compatibility, Usability, Reliability, Security, Maintainability, Portability.",
            },
            {
                "q": "Error, defect және failure айырмашылығы?",
                "a": "Error — адам қатесі, defect — кодтағы кемшілік, failure — орындау кезінде байқалған дұрыс емес нәтиже.",
            },
            {
                "q": "RTM не үшін керек?",
                "a": "Әр талаптың тестпен жабылғанын және әр тесттің қай талапты тексеретінін көрсетеді; талап өзгерсе, қай тесттерді қайта орындау керегін анықтайды.",
            },
        ],
    },
    {
        "n": 2,
        "lecture": 2,
        "title": "Тестілеу стратегиясы және Software Testing Life Cycle (STLC)",
        "short": "Test Plan, Test Strategy, STLC, Entry/Exit criteria",
        "goal": "QonaqHub үшін тестілеу жоспары мен стратегиясын әзірлеу, STLC-тің барлық кезеңдерін нақты жобада көрсету және Test Summary Report дайындау.",
        "theory": [
            "Тестілеудің 7 принципі: тестілеу ақаулардың бар екенін көрсетеді; толық тестілеу мүмкін емес; ерте тестілеу; ақаулардың шоғырлануы; пестицид парадоксы; тестілеу контекстке тәуелді; қатенің жоқтығы туралы адасу.",
            "STLC кезеңдері: Requirement Analysis → Test Planning → Test Case Development → Test Environment Setup → Test Execution → Test Cycle Closure. Әр кезеңнің кіру (Entry) және шығу (Exit) критерийлері бар.",
            "Тестілеу метрикалары: Pass Rate, Defect Density, Test Coverage, Defect Removal Efficiency, орындалу уақыты.",
        ],
        "tools": [
            "Test Plan (Word)",
            "pytest, Playwright, Postman, k6/JMeter",
            "Docker (тест ортасы)",
            "QA Center (Test Management)",
        ],
        "steps": [
            "Requirement Analysis: талаптарды талдау (1-тапсырма нәтижесі).",
            "Test Planning: ауқым, тәсілдер, ресурстар, тәуекелдер, кесте, Entry/Exit критерийлері.",
            "Test Case Development: 60+ тест-кейс (Excel) және автотесттер.",
            "Environment Setup: PostgreSQL 16 (Docker), бөлек qonaqhub_test дерекқоры, :8002/:5175 оқшауланған UI ортасы.",
            "Execution: RUN_ALL_TESTS.py, Playwright, Newman, k6/JMeter.",
            "Closure: Test Summary Report — нақты нәтижелер reports/ ішінде.",
        ],
        "code": [
            {
                "path": "RUN_ALL_TESTS.py",
                "explain": "Execution кезеңін автоматтандырады: әр тест жиынын іске қосып, JUnit XML, HTML және coverage есептерін сақтайды.",
            },
            {
                "path": "tests/conftest.py",
                "explain": "Тест ортасы: оқшауланған дерекқор, Alembic миграциясы, демо деректер, ортақ fixtures.",
            },
        ],
        "run": ["all"],
        "screenshots": ["qa_center/dashboard*.png"],
        "reports": [
            {"label": "pytest қорытындысы", "path": "reports/test_results.json"},
            {"label": "Coverage HTML", "path": "reports/coverage/html/index.html"},
        ],
        "conclusion": "STLC барлық кезеңдері орындалды; Exit критерийлері (0 failed, coverage ≥ 80 %, Critical ақау жоқ) нақты есептермен тексерілді.",
        "defense": "Мен STLC-ті QonaqHub мысалында көрсеттім. Алдымен талаптарды талдадым, содан кейін Test Plan жаздым: не тестіленеді, қандай құралдармен, қандай ортада, қашан тоқтаймыз. Entry критерийі — сервер мен дерекқор іске қосылған, миграциялар өткен. Exit критерийі — барлық Critical тесттер өтті, coverage кемінде 80 %. Нәтижелерді RUN_ALL_TESTS.py жинайды, ал Test Summary Report соларға сүйенеді.",
        "questions": [
            {
                "q": "Entry және Exit criteria дегеніміз не?",
                "a": "Entry — кезеңді бастау шарттары (орта дайын, билд бар), Exit — аяқтау шарттары (барлық жоспарланған тест орындалды, Critical ақау жоқ, coverage межесі орындалды).",
            },
            {
                "q": "Пестицид парадоксы?",
                "a": "Бір тесттерді қайталай берсек, олар жаңа ақауларды таппай қалады; тесттерді жаңартып, жаңа техникалар қосу керек.",
            },
            {
                "q": "Test Plan мен Test Strategy айырмашылығы?",
                "a": "Strategy — жалпы тәсіл (деңгейлер, түрлер, құралдар), Plan — нақты жобаға арналған жоспар (ауқым, кесте, ресурстар, тәуекелдер).",
            },
        ],
    },
    {
        "n": 3,
        "lecture": 3,
        "title": "Тестілеу деңгейлері: Unit, Integration, System және Acceptance Testing",
        "short": "4 деңгейдегі тесттер және есептер",
        "goal": "QonaqHub жүйесін төрт деңгейде тестілеу: бизнес-логиканың модульдік тесттері, API мен PostgreSQL интеграциясы, тіркелуден брондауға дейінгі жүйелік сценарий және қабылдау критерийлері.",
        "theory": [
            "Unit Testing — жеке функцияны оқшау тексеру (мысалы, calculate_price). Integration Testing — модульдердің өзара әрекеттесуі (API ↔ сервис ↔ PostgreSQL). System Testing — жүйені тұтас, пайдаланушы сценарийі бойынша тексеру. Acceptance Testing — бизнес талаптарға сәйкестікті тапсырыс беруші тұрғысынан тексеру.",
            "Тест пирамидасы: көп unit, азырақ integration, одан да аз system/UI тесттер — жылдамдық пен сенімділік балансы.",
            "AAA үлгісі: Arrange — дайындау, Act — орындау, Assert — тексеру.",
        ],
        "tools": ["pytest", "FastAPI TestClient (HTTPX)", "PostgreSQL 16", "ThreadPoolExecutor (конкуренттік тест)"],
        "steps": [
            "tests/unit — бағаны, түн санын, жеңілдікті, күндерді, валидацияны, күй ауысуларын тексеру.",
            "tests/integration — тіркелу→дерекқор, брондау→дерекқор, қол жетімділік, өзгерту/бас тарту, 10 параллель сұраныс.",
            "tests/system — тіркелу → растау → кіру → іздеу → баға → брондау → төлем → PDF → пікір → бас тарту.",
            "tests/acceptance — AC-01…AC-10 бизнес критерийлері.",
        ],
        "code": [
            {
                "path": "tests/unit/test_pricing.py",
                "explain": "AAA үлгісі, оң/теріс/шекаралық тесттер, параметрлеу, fixture.",
            },
            {
                "path": "tests/integration/test_booking_integration.py",
                "explain": "API + PostgreSQL; EXCLUDE шектеуі; 10 ағынмен қос брондау: тек біреуі 201, қалған 9-ы 409.",
            },
            {"path": "tests/system/test_system_e2e.py", "explain": "Толық пайдаланушы жолы бір тестте."},
            {"path": "tests/acceptance/test_acceptance.py", "explain": "Әр тест — бір қабылдау критерийі (AC)."},
        ],
        "run": ["unit", "integration", "system"],
        "screenshots": ["reports/pytest_*.png"],
        "reports": [
            {"label": "Unit HTML", "path": "reports/pytest/unit.html"},
            {"label": "Integration HTML", "path": "reports/pytest/integration.html"},
            {"label": "System HTML", "path": "reports/pytest/system.html"},
            {"label": "Acceptance HTML", "path": "reports/pytest/acceptance.html"},
        ],
        "conclusion": "Төрт деңгейдің әрқайсысы бөлек тест файлдарымен және есептермен расталды; қос брондау қорғанысы параллель сұраныстармен нақты дәлелденді.",
        "defense": "Төрт деңгейді бөлек папкаларға бөлдім. Unit тесттер дерекқорсыз, миллисекундта орындалады. Integration тесттер нақты PostgreSQL-пен жұмыс істейді — мысалы, 10 ағын бір нөмірді бір уақытта брондауға тырысады, тек біреуі сәтті болады. System тест толық сценарийді, Acceptance тесттер бизнес талаптарды тексереді.",
        "questions": [
            {
                "q": "Unit мен Integration айырмашылығы?",
                "a": "Unit — бір функция оқшау, тәуелділіктер mock/stub; Integration — нақты компоненттер бірге (API + DB).",
            },
            {
                "q": "Қос брондау қалай тексерілді?",
                "a": "Barrier арқылы 10 ағын бір сәтте POST жібереді; күтілетін нәтиже: бір 201, тоғыз 409. Сонымен қатар SQL арқылы тікелей INSERT те EXCLUDE шектеуімен тоқтатылады.",
            },
            {
                "q": "Acceptance тестті кім қабылдайды?",
                "a": "Тапсырыс беруші/пайдаланушы; біз оларды бизнес критерийлер (AC) түрінде автоматтандырдық.",
            },
        ],
    },
    {
        "n": 4,
        "lecture": 4,
        "title": "Black-box және White-box тестілеу әдістері",
        "short": "EP, BVA, Decision Table, State Transition, coverage",
        "goal": "Нақты QonaqHub функцияларына black-box (EP, BVA, шешімдер кестесі, күй ауысулары) және white-box (statement, branch, condition, path coverage) әдістерін қолдану.",
        "theory": [
            "Equivalence Partitioning — кіріс мәндерін бірдей өңделетін кластарға бөлу: түн саны ≤0 (жарамсыз), 1–30 (жарамды), >30 (жарамсыз).",
            "Boundary Value Analysis — шекарада және оның екі жағында тексеру: 0, 1, 2, 29, 30, 31 түн.",
            "Decision Table — шарттар комбинациясы (ұзақ тұру, промокод, мин. түн) және әрекеттер (жеңілдік %, қате).",
            "State Transition — брондау күйлері: Pending→Confirmed→Checked-in→Completed, Pending/Confirmed→Cancelled; қалған 20 ауысу тыйым салынған.",
            "White-box: Statement coverage = орындалған операторлар/барлық операторлар×100 %; Branch coverage — әр шешімнің true/false тармақтары; Condition — күрделі шарттың әр бөлігі; Path — барлық жолдар.",
            "Толық path coverage шектеуі: циклдер мен тармақтар саны өскенде жолдар саны экспоненциалды өседі (n тәуелсіз if → 2^n жол), сондықтан нақты жобада тәуекелге негізделген жолдар таңдалады.",
        ],
        "tools": ["pytest.mark.parametrize", "pytest-cov (branch coverage)", "coverage HTML"],
        "steps": [
            "validate_stay() үшін BVA: 0, 1, 2, 29, 30, 31 түн.",
            "EP: үш класс.",
            "Шешімдер кестесі: R1–R8 ережелері.",
            "Күйлер матрицасы: 5×5 = 25 ауысу (5 рұқсат, 20 тыйым).",
            "validate_stay() барлық 5 жолы (P1–P5), long_stay_discount() барлық тармақтары, промокод күндерінің шарттары.",
            "Coverage есебін --cov-branch арқылы алу.",
        ],
        "code": [
            {
                "path": "tests/unit/test_blackbox.py",
                "explain": "EP, BVA (0/1/2/29/30/31), шешімдер кестесі, 25 ауысулық күйлер матрицасы.",
            },
            {"path": "tests/unit/test_whitebox.py", "explain": "Path coverage P1–P5, branch және condition coverage."},
            {
                "path": "backend/app/services/booking_state.py",
                "explain": "Күйлер машинасы — ALLOWED_TRANSITIONS сөздігі.",
            },
        ],
        "run": ["blackbox"],
        "screenshots": ["reports/coverage_html.png"],
        "reports": [{"label": "Coverage HTML", "path": "reports/coverage/html/index.html"}],
        "conclusion": "Шекаралық мәндер 0 және 31 дұрыс қабылданбайды, 1–30 қабылданады; күйлер машинасының 25 ауысуы толық тексерілді; pricing.py модулінің branch coverage көрсеткіші есепте көрсетілген.",
        "defense": "Black-box тәсілінде мен кодқа қарамай, ережелер бойынша тест жобаладым: 30 түн шегінің екі жағын тексердім — 29 және 30 өтеді, 31 қабылданбайды; 0 түн де қате. White-box тәсілінде validate_stay функциясының бес жолының әрқайсысына жеке тест жаздым, сондықтан ол 100 % path coverage алды. Бірақ бүкіл жүйе үшін барлық жолдарды тексеру мүмкін емес — жолдар саны экспоненциалды өседі.",
        "questions": [
            {
                "q": "Неге 29 және 31 тексеріледі?",
                "a": "BVA бойынша қателер көбіне шекарада болады: шекараның ішіндегі (29,30) және сыртындағы (31) мәндер тексеріледі.",
            },
            {
                "q": "Branch пен path coverage айырмашылығы?",
                "a": "Branch — әр шешімнің екі тармағы кем дегенде бір рет; path — басынан аяғына дейінгі тармақтардың барлық комбинациялары.",
            },
            {
                "q": "100 % coverage қатесіз дегенді білдіре ме?",
                "a": "Жоқ: ол кодтың орындалғанын көрсетеді, бірақ дұрыс күтілімді, жетіспейтін талаптарды кепілдемейді.",
            },
        ],
    },
    {
        "n": 5,
        "lecture": 5,
        "title": "Test Case және Test Scenario жобалау",
        "short": "60+ тест-кейс, сценарийлер, checklist, bug report",
        "goal": "QonaqHub үшін 60-тан кем емес мазмұнды тест-кейс, тест сценарийлері, чек-лист және bug report дайындау; нақты және оқу ақауларын ажырату.",
        "theory": [
            "Test Scenario — «не тексеріледі» (мысалы, «пайдаланушы нөмірді брондайды»); Test Case — «қалай тексеріледі»: алғышарттар, деректер, қадамдар, күтілетін нәтиже.",
            "Priority — түзету кезектілігі (бизнес үшін), Severity — ақаудың жүйеге әсер ету ауырлығы (техникалық).",
            "Тест-кейстердегі жиі қателер: бірнеше тексеру бір кейсте, бұлыңғыр күтілетін нәтиже, алғышарттың жоқтығы, деректердің көрсетілмеуі.",
        ],
        "tools": ["Excel (openpyxl)", "QA Center — Test Case Repository, Bug Tracker"],
        "steps": [
            "Модульдер бойынша сценарийлер: Auth, Search, Hotel, Booking, Payment, Account, Admin, Security, API, UI.",
            "Әр кейске: ID, Requirement ID, Module, Scenario, Preconditions, Test Data, Steps, Expected, Actual, Priority, Severity, Status, Automation Status.",
            "Actual/Status бағандары автотесттердің нақты JUnit нәтижесінен толтырылады.",
            "Checklist және Bug Report (BUG-001, BUG-002 — нақты; EDU-* — оқу мысалдары).",
        ],
        "code": [
            {
                "path": "documentation/build_excel.py",
                "explain": "Test_Cases.xlsx генераторы: тест-кейстердің мәртебесін JUnit XML-дан оқиды.",
            }
        ],
        "run": [],
        "screenshots": ["qa_center/testcases*.png"],
        "reports": [
            {"label": "Test_Cases.xlsx", "path": "documentation/Test_Cases.xlsx"},
            {"label": "Нақты ақаулар журналы", "path": "reports/real_defects_log.md"},
        ],
        "conclusion": "Тест-кейстер талаптармен байланыстырылды; әр автоматтандырылған кейстің Actual Result бағаны нақты орындалу нәтижесінен алынды.",
        "defense": "Excel файлында 60-тан астам тест-кейс бар, әрқайсысы талапқа байланған. Automation Status бағаны тест автоматтандырылған ба, жоқ па екенін, ал Status нақты орындалу нәтижесін көрсетеді. Bug Report-та екі түрлі ақау бар: BUG-001 және BUG-002 — әзірлеу кезінде шынымен табылған ақаулар, ал EDU- деп белгіленгендер — оқу мақсатында әдейі енгізілген ақаулар.",
        "questions": [
            {
                "q": "Priority мен Severity мысалы?",
                "a": "Логотиптегі қате: Severity төмен, Priority жоғары (бренд). Сирек есептегі crash: Severity жоғары, Priority орташа болуы мүмкін.",
            },
            {
                "q": "Жақсы тест-кейстің белгілері?",
                "a": "Бір мақсат, нақты деректер, қайталанатын қадамдар, тексерілетін күтілетін нәтиже, талапқа сілтеме.",
            },
            {
                "q": "E2E сценарий дегеніміз?",
                "a": "Пайдаланушының басынан аяғына дейінгі толық жолы: тіркелу → іздеу → брондау → төлем → растау.",
            },
        ],
    },
    {
        "n": 6,
        "lecture": 6,
        "title": "Unit Testing және автоматтандырылған тестілеу",
        "short": "pytest: AAA, fixtures, parametrize, mock, stub, coverage",
        "goal": "pytest көмегімен тәуелсіз және қайталанатын unit тесттер жазу: AAA, позитивті/негативті/шекаралық/exception тесттер, fixtures, параметрлеу, mock және stub; HTML coverage және JUnit XML есептерін сақтау.",
        "theory": [
            "FIRST принципі: Fast, Independent, Repeatable, Self-validating, Timely.",
            "Mock — тәуелділікті алмастырып, онымен қалай әрекеттескенін тексереді (мысалы, db.add бір рет шақырылды). Stub — алдын ала дайын жауап қайтарады (мысалы, find_promo → None).",
            "Fixture — тестке қажетті ортаны дайындау және тазалау; parametrize — бір тест логикасын көп деректермен орындау.",
        ],
        "tools": ["pytest", "unittest.mock (MagicMock, patch)", "pytest-cov", "pytest-html", "JUnit XML"],
        "steps": [
            "test_pricing.py — AAA, positive/negative/boundary/exception, @pytest.fixture promo.",
            "test_mock_stub.py — MagicMock сессиясы (Mock), patch.object(find_promo) (Stub).",
            "Тесттер бір-біріне тәуелсіз: әр тест өз пайдаланушысын тіркейді, бос нөмір мен күнді fixture береді.",
            "python RUN_ALL_TESTS.py unit → reports/pytest/unit.xml, unit.html; толық іске қосу coverage береді.",
        ],
        "code": [
            {"path": "tests/unit/test_pricing.py", "explain": "Негізгі unit тесттер (AAA көрсетілген)."},
            {"path": "tests/unit/test_mock_stub.py", "explain": "Mock және Stub мысалдары нақты сервистерде."},
        ],
        "run": ["unit"],
        "screenshots": ["reports/pytest_all.png", "reports/coverage_html.png"],
        "reports": [
            {"label": "Unit JUnit XML", "path": "reports/pytest/unit.xml"},
            {"label": "Unit HTML", "path": "reports/pytest/unit.html"},
            {"label": "Coverage HTML", "path": "reports/coverage/html/index.html"},
        ],
        "conclusion": "Unit тесттер жылдам (секундтан аз), тәуелсіз және қайталанатын; coverage HTML мен JUnit XML сақталды.",
        "defense": "Unit тесттерді AAA үлгісімен жаздым: алдымен деректерді дайындаймын, содан кейін функцияны шақырамын, соңында нәтижені тексеремін. Parametrize арқылы бір тестпен 6 шекаралық мәнді тексердім. Mock мысалында дерекқор сессиясын MagicMock-пен алмастырдым — төлем функциясы db.add-ты бір рет шақырғанын тексердім. Stub мысалында промокод іздеуді дайын жауаппен алмастырдым.",
        "questions": [
            {
                "q": "Mock пен Stub айырмашылығы?",
                "a": "Stub тек жауап береді (күй тексеріледі), Mock шақырулардың өзін тексереді (мінез-құлық тексеріледі).",
            },
            {
                "q": "Fixture scope дегеніміз?",
                "a": "function, module, session — fixture қаншалықты жиі жасалатынын анықтайды; дерекқор session деңгейінде бір рет дайындалады.",
            },
            {
                "q": "Coverage қалай есептелді?",
                "a": "pytest --cov=backend/app --cov-branch; нәтиже reports/coverage/coverage.json ішінде.",
            },
        ],
    },
    {
        "n": 7,
        "lecture": 7,
        "title": "Debugging – бағдарламалық қателерді анықтау және түзету",
        "short": "SyntaxError, Runtime, Logical, TypeError, NameError, pdb, logging",
        "goal": "Python ортасындағы қателердің түрлерін көрсету, оларды stack trace, breakpoint, pdb және logging арқылы табу, түзету және қайта тестілеу.",
        "theory": [
            "Debugging — ақаудың себебін тауып, оны жою процесі; Testing ақаудың бар екенін көрсетеді, Debugging оның себебін табады.",
            "Қате түрлері: SyntaxError (код іске қосылмайды), Runtime Error (орындау кезінде, мысалы ZeroDivisionError), Logical Error (бағдарлама жұмыс істейді, бірақ нәтиже қате), TypeError, NameError.",
            "pdb командалары: b (breakpoint), c (continue), n (next), s (step), p (print), bt (call stack), q (quit). Python 3.7+ breakpoint() функциясы PYTHONBREAKPOINT айнымалысы арқылы басқарылады.",
            "logging print-тен артық: деңгейлер (DEBUG…ERROR), уақыт, модуль, жол нөмірі, файлға жазу.",
        ],
        "tools": ["Python pdb", "breakpoint()", "logging", "pytest (retest)", "VS Code Debugger (қосымша)"],
        "steps": [
            "debugging/buggy/ — 5 оқу ақауы бөлек файлдарда (жұмыс жобасы бұзылмайды).",
            "run_debugging_demo.py әр файлды іске қосып, нақты stack trace-ті reports/debugging/ ішіне жазады.",
            "pdb сессиясы: calculate_nights-қа breakpoint, nights айнымалысын тексеру → 3 (күтілген 2).",
            "logging_demo.py ақауды журнал арқылы көрсетеді.",
            "debugging/fixed/ — түзетілген нұсқалар; tests/unit/test_debugging_retest.py — қайта тестілеу.",
        ],
        "code": [
            {
                "path": "debugging/buggy/e3_logical_error.py",
                "explain": "Logical error: түн санына +1 қосылған, бағдарлама құламайды, бірақ сома 75000 (күтілген 50000).",
            },
            {"path": "debugging/fixed/e3_logical_error.py", "explain": "Түзетілген нұсқа."},
            {
                "path": "debugging/run_debugging_demo.py",
                "explain": "Барлық мысалдарды, pdb және breakpoint сессияларын автоматты іске қосады.",
            },
            {"path": "debugging/logging_demo.py", "explain": "logging арқылы ақауды табу."},
        ],
        "run": ["debugging"],
        "screenshots": ["debugging/*.png"],
        "reports": [
            {"label": "Debugging нәтижелері (txt)", "path": "reports/debugging/debugging_results.txt"},
            {"label": "Logging файлы", "path": "reports/debugging/logging_demo.log"},
        ],
        "conclusion": "Бес қате түрі нақты іске қосылып, себептері stack trace және pdb арқылы анықталды; түзетілген нұсқалар retest тесттерімен расталды.",
        "defense": "Оқу ақауларын бөлек debugging/buggy папкасына қойдым, сондықтан жұмыс жобасы бұзылмайды. Мысалы, логикалық қатеде бағдарлама құламайды, тек 75000 шығарады. pdb-де calculate_nights функциясына breakpoint қойып, p nights командасымен 3 екенін көрдім, ал (check_out - check_in).days — 2. Сондықтан +1 артық екенін түсіндім, оны алып тастадым да, retest тестін іске қостым.",
        "questions": [
            {
                "q": "Logical error неге қауіпті?",
                "a": "Бағдарлама құламайды, қате нәтиже байқалмай қалуы мүмкін; оны тек тест немесе күтілген мәнмен салыстыру табады.",
            },
            {
                "q": "bt командасы не көрсетеді?",
                "a": "Call stack — функция қай жерден, қандай шақырулар тізбегі арқылы шақырылғанын.",
            },
            {
                "q": "try/except пен logging айырмашылығы?",
                "a": "try/except қатені өңдейді (бағдарламаны жалғастырады), logging болған оқиғаны тіркейді; оларды бірге қолданады.",
            },
        ],
    },
    {
        "n": 8,
        "lecture": 8,
        "title": "Static Code Analysis және Code Review",
        "short": "Ruff, Pylint, mypy, Bandit — дейін/кейін",
        "goal": "QonaqHub кодын статикалық талдаудан өткізу (Ruff, Pylint, mypy, Bandit), түзетуге дейінгі және кейінгі нәтижелерді салыстыру, Code Review чек-листі мен Pull Request үлгісін дайындау.",
        "theory": [
            "Статикалық талдау кодты іске қоспай тексереді; динамикалық тестілеу кодты орындайды.",
            "Ruff — PEP 8 стилі, импорттар, bugbear, flake8-bandit ережелері; Pylint — код сапасы бағасы (0–10); mypy — типтерді статикалық тексеру (type hints); Bandit — қауіпсіздікке бағытталған SAST.",
            "Code Review кезеңдері: дайындық, автоматты тексерулер, логиканы қарау, қауіпсіздік, тесттер, ескертулерді талқылау, қабылдау.",
        ],
        "tools": ["Ruff", "Pylint", "mypy --strict", "Bandit", "Git (ветка, PR үлгісі)"],
        "steps": [
            "Бірінші өту (BEFORE): security/run_static_analysis.py --label before.",
            "Табылған мәселелерді түзету (ережелерді өшірмей, себепсіз ignore қоспай).",
            "Екінші өту (AFTER): --label after.",
            "Салыстыру кестесі және графигі reports/static/summary.json.",
            "Code Review Checklist және PR үлгісі: .github/pull_request_template.md, documentation/Code_Review.md.",
        ],
        "code": [
            {
                "path": "security/run_static_analysis.py",
                "explain": "Төрт құралды іске қосып, нәтижелерді JSON-ға жинайды.",
            },
            {"path": "pyproject.toml", "explain": "Ruff/Pylint/mypy/Bandit конфигурациясы; әр ignore себебімен."},
        ],
        "run": ["static"],
        "screenshots": ["static/*.png", "charts/static_before_after.png"],
        "reports": [{"label": "Static summary", "path": "reports/static/summary.json"}],
        "conclusion": "Статикалық талдау нақты мәселелерді тапты, олар кодты өзгерту арқылы түзетілді; дейін/кейін көрсеткіштері есепте.",
        "defense": "Төрт құралды бірінші рет іске қосқанда нақты ескертулер шықты. Оларды ережелерді өшіріп емес, кодты түзету арқылы жойдым. Тек негізделген жағдайда ғана ignore қалдырдым, мысалы FastAPI-дегі Depends үлгісі үшін B008. Нәтижесінде Ruff, mypy, Bandit бойынша дейін/кейін сандары кестеде көрсетілген.",
        "questions": [
            {
                "q": "Статикалық және динамикалық талдау айырмашылығы?",
                "a": "Статикалық — кодты орындамай, динамикалық — орындау кезінде (тесттер).",
            },
            {
                "q": "mypy не үшін?",
                "a": "Type hints бойынша типтердің сәйкессіздігін іске қоспай табады (мысалы, None болуы мүмкін мәнді тексерусіз қолдану).",
            },
            {
                "q": "Bandit қандай қатерлерді табады?",
                "a": "Қатаң жазылған құпиялар, shell=True, қауіпті десериализация, SQL конкатенация, әлсіз криптография т.б.",
            },
        ],
    },
    {
        "n": 9,
        "lecture": 9,
        "title": "REST API тестілеу",
        "short": "GET/POST/PUT/PATCH/DELETE, Postman + pytest, 40+ сценарий",
        "goal": "QonaqHub REST API-ін 40-тан астам сценариймен тестілеу: статус кодтар, сұрау/жауап денесі, тақырыптар, JSON Schema, жауап уақыты, аутентификация, авторизация, CRUD, валидация.",
        "theory": [
            "REST әдістері: GET — оқу, POST — жасау, PUT — толық жаңарту, PATCH — ішінара жаңарту, DELETE — жою.",
            "Статус кодтар: 200 OK, 201 Created, 204 No Content, 400/422 валидация, 401 аутентификация жоқ, 403 рұқсат жоқ, 404 табылмады, 409 қақтығыс, 429 тым көп сұрау, 500 сервер қатесі.",
            "JSON Schema — жауап құрылымының келісімшарты (contract).",
        ],
        "tools": ["Postman, Newman", "pytest + HTTPX TestClient", "jsonschema", "Swagger / OpenAPI"],
        "steps": [
            "postman/QonaqHub_API.postman_collection.json — 47 сұрау, әрқайсысында Tests скрипттері.",
            "Postman Environment: baseUrl, демо пайдаланушы.",
            "tests/api/test_rest_api.py — 44 сценарий (параметрленген жағдайлармен көбірек).",
            "Newman арқылы автоматты іске қосу: python postman/run_newman.py.",
        ],
        "code": [
            {
                "path": "tests/api/test_rest_api.py",
                "explain": "API сценарийлері: схема, уақыт, тақырыптар, CRUD, рөлдер.",
            },
            {"path": "postman/build_collections.py", "explain": "Postman коллекцияларының генераторы."},
        ],
        "run": ["api", "newman"],
        "screenshots": ["swagger*.png", "postman/newman_api.png"],
        "reports": [
            {"label": "API pytest HTML", "path": "reports/pytest/api.html"},
            {"label": "Newman JSON", "path": "reports/postman/api.json"},
            {"label": "Postman collection", "path": "postman/QonaqHub_API.postman_collection.json"},
        ],
        "conclusion": "API барлық CRUD әдістерімен тексерілді; статус кодтар, схемалар, тақырыптар және рөлдік шектеулер дұрыс.",
        "defense": "API тестілеуді екі құралмен жасадым: Postman — қолмен және Newman арқылы автоматты, pytest — CI-да. Әр сұрауда статус кодты, JSON Schema-ны, жауап уақытын және қауіпсіздік тақырыптарын тексеремін. Мысалы, бір нөмірді екінші рет брондау 409 Conflict береді, токенсіз сұрау — 401, қарапайым пайдаланушының әкімші API-іне сұрауы — 403.",
        "questions": [
            {
                "q": "PUT пен PATCH айырмашылығы?",
                "a": "PUT — ресурсты толық ауыстыру (барлық өрістер), PATCH — тек берілген өрістерді өзгерту.",
            },
            {
                "q": "401 мен 403 айырмашылығы?",
                "a": "401 — кім екеніңіз белгісіз (токен жоқ/жарамсыз), 403 — белгілі, бірақ рұқсат жоқ.",
            },
            {
                "q": "Неге басқаның брондауына 404 қайтарамыз?",
                "a": "IDOR-дан қорғау: 403 ресурстың бар екенін ашып қояды, 404 ID-лерді санауға мүмкіндік бермейді.",
            },
        ],
    },
    {
        "n": 10,
        "lecture": 10,
        "title": "Web-қосымшаларды тестілеу",
        "short": "Playwright: Chromium, Firefox, WebKit, mobile, trace",
        "goal": "QonaqHub веб-интерфейсін Playwright арқылы тестілеу: тіркелу, кіру, іздеу, сүзгі, сұрыптау, брондау, жеке кабинет, бас тарту, әкімші панелі, валидация, қателерді өңдеу, бейімделгіштік, кросс-браузерлік.",
        "theory": [
            "Web Testing — браузердегі әрекеттер, серверлік логика, API, деректер тұтастығы, қауіпсіздік, өнімділік және қолжетімділікті бірге қарастырады.",
            "Playwright бір API арқылы Chromium, Firefox және WebKit қозғалтқыштарын басқарады; автоматты күту (auto-waiting) тұрақсыз тесттерді азайтады.",
            "Trace Viewer — әр қадамның DOM снапшоты, желі сұраулары және консоль журналы.",
        ],
        "tools": [
            "Playwright Test",
            "Chromium, Firefox, WebKit",
            "Pixel 7, iPad эмуляциясы",
            "Trace Viewer, видео, скриншоттар",
        ],
        "steps": [
            "Оқшауланған орта: backend :8002 (тест БД), frontend :5175.",
            "specs/01_public.spec.ts — басты бет, іздеу, сүзгі, сұрыптау, тіл, 404, желі қатесі, пернетақта.",
            "specs/02_auth_booking.spec.ts — кіру, валидация, толық брондау, бас тарту, әкімші, RBAC.",
            "specs/03_responsive.spec.ts — мобильді/планшет.",
            "Headless: npx playwright test; Headed: npm run test:headed; Trace: npx playwright show-trace.",
        ],
        "code": [
            {
                "path": "tests/ui/playwright.config.ts",
                "explain": "5 жоба (3 браузер + 2 құрылғы), скриншот/видео/trace, webServer.",
            },
            {"path": "tests/ui/specs/02_auth_booking.spec.ts", "explain": "Толық брондау сценарийі UI арқылы."},
        ],
        "run": ["ui_chromium"],
        "screenshots": ["ui/*.png"],
        "reports": [
            {"label": "Playwright HTML", "path": "reports/playwright/html/index.html"},
            {"label": "Playwright JSON", "path": "reports/playwright/results.json"},
        ],
        "conclusion": "UI тесттер үш браузерде және мобильді құрылғыларда орындалды; нақты нәтижелер Playwright есебінде.",
        "defense": "Playwright тесттері бөлек ортада іске қосылады, сондықтан демо деректер бұзылмайды. Әр элементті data-testid арқылы табамын — бұл тесттерді дизайн өзгерістеріне төзімді етеді. Тесттер Chromium, Firefox, WebKit-те, ал бейімделгіштік Pixel 7 және iPad эмуляциясында тексеріледі.",
        "questions": [
            {
                "q": "Playwright пен Selenium айырмашылығы?",
                "a": "Playwright — автоматты күту, бір API үш қозғалтқышқа, trace/video кірістірілген; Selenium — WebDriver протоколы, драйверлер бөлек.",
            },
            {
                "q": "Неге data-testid?",
                "a": "CSS класы немесе мәтін өзгергенде тест бұзылмайды; тіл ауысса да локатор тұрақты.",
            },
            {
                "q": "Headed және headless?",
                "a": "Headed — браузер терезесі көрінеді (демонстрация, отладка), headless — терезесіз, жылдам (CI).",
            },
        ],
    },
    {
        "n": 11,
        "lecture": 11,
        "title": "Performance және Load Testing",
        "short": "JMeter, k6, Locust: Load, Stress, Spike, Soak",
        "goal": "Локалды QonaqHub серверінде Load, Stress, Spike және Soak тесттерін JMeter, k6 және Locust арқылы жүргізу; Average, Median, p90, p95, p99, Throughput, Error Rate, RPS, CPU, RAM, Network және дерекқор көрсеткіштерін өлшеу; bottleneck талдауы.",
        "theory": [
            "Load — күтілетін жүктеме; Stress — шекті табу үшін жүктемені арттыру; Spike — кенет секіріс; Soak — ұзақ уақыт тұрақтылық (жад ағуы).",
            "Throughput = сұраулар саны / уақыт; Error Rate = қате сұраулар / барлық сұраулар × 100 %; p95 — сұраулардың 95 %-ы осы уақыттан жылдам.",
            "Little заңы: Concurrent Users ≈ Throughput × (Response Time + Think Time).",
        ],
        "tools": [
            "Apache JMeter",
            "Grafana k6",
            "Locust",
            "psutil (CPU/RAM/Network)",
            "pg_stat_database",
            "Prometheus/Grafana",
        ],
        "steps": [
            "Сценарий: іздеу → қонақүй беті → қалалар, think time 1 с.",
            "10, 50, 100, 200 VU; әрқайсысы 60 с (k6 және JMeter).",
            "Locust: Guest + RegisteredUser (кіру, менің брондауларым).",
            "Load A: 50 VU × 2 мин; Stress B: 50→100→200→400; Spike: 5→200→5; Soak: 20 VU × 5 мин.",
            "python performance/run_performance.py all → reports/performance/summary.json.",
        ],
        "code": [
            {"path": "performance/k6/qonaqhub_load.js", "explain": "k6 сценарийі, thresholds p95<800 мс, қате <1 %."},
            {"path": "performance/jmeter/qonaqhub_load.jmx", "explain": "JMeter жоспары — k6-мен бірдей жол."},
            {"path": "performance/locust/locustfile.py", "explain": "Locust пайдаланушы модельдері."},
            {
                "path": "performance/run_performance.py",
                "explain": "Барлық эксперименттерді іске қосып, ресурстарды өлшейді.",
            },
        ],
        "run": ["perf_quick"],
        "screenshots": ["grafana*.png", "charts/perf_*.png"],
        "reports": [
            {"label": "Performance summary", "path": "reports/performance/summary.json"},
            {"label": "JMeter HTML (50)", "path": "reports/performance/jmeter_html_50/index.html"},
        ],
        "conclusion": "Нақты өлшемдер есептер мен графиктерде; bottleneck — бір uvicorn worker және CPU-ға ауыр PBKDF2 хэштеу (кіру), ұсыныстар Word-есепте.",
        "defense": "Барлық жүктеме тек менің локалды серверімде жүргізілді. 10, 50, 100, 200 виртуалды пайдаланушы кезінде p95 және RPS қалай өзгергенін графиктен көрсетемін. Stress тестінде 400 пайдаланушыға дейін көтеріп, өнімділік төмендейтін шекті таптым. Bottleneck — бір процесті сервер: CPU 100 %-ға жеткенде кезек өседі.",
        "questions": [
            {
                "q": "Latency мен Response Time?",
                "a": "Latency — алғашқы байтқа дейінгі кідіріс, Response Time — толық жауапты алғанға дейінгі уақыт.",
            },
            {
                "q": "Неге орташа емес, p95?",
                "a": "Орташа мән ұзақ сұрауларды жасырады; p95 пайдаланушылардың 95 %-ының тәжірибесін көрсетеді.",
            },
            {"q": "Soak тест не табады?", "a": "Жад ағуы, қосылымдар пулының таусылуы, уақыт өте баяулау."},
        ],
    },
    {
        "n": 12,
        "lecture": 12,
        "title": "Security Testing және OWASP Top 10",
        "short": "SQLi, XSS, BAC, JWT, Bandit, pip-audit, ZAP",
        "goal": "QonaqHub қауіпсіздігін OWASP Top 10 бойынша тексеру: SQL Injection, XSS, Broken Access Control, аутентификация, JWT, құпиясөздер, конфигурация, тәуелділіктер, енгізуді валидациялау, қауіпсіздік журналы.",
        "theory": [
            "CIA Triad: Confidentiality, Integrity, Availability.",
            "OWASP Top 10 (2021): A01 Broken Access Control, A02 Cryptographic Failures, A03 Injection, A04 Insecure Design, A05 Security Misconfiguration, A06 Vulnerable Components, A07 Identification & Authentication Failures, A08 Software & Data Integrity, A09 Logging & Monitoring Failures, A10 SSRF.",
            "SAST (Bandit) — бастапқы код, DAST (ZAP) — жұмыс істеп тұрған қосымша, SCA (pip-audit, npm audit) — тәуелділіктер.",
        ],
        "tools": ["pytest security tests", "OWASP ZAP (Docker)", "Bandit", "pip-audit", "npm audit"],
        "steps": [
            "tests/security/test_security.py — OWASP категориялары бойынша автотесттер (A01, A02, A03, A04, A05, A07, A09).",
            "Bandit, pip-audit, npm audit іске қосу.",
            "ZAP Baseline және API scan — тек локалды QonaqHub-қа.",
            "Табылғандарды жіктеу, тәуекел бағасы, ұсыныстар: reports/security/summary.json.",
        ],
        "code": [
            {
                "path": "tests/security/test_security.py",
                "explain": "SQLi, XSS, IDOR, JWT alg=none, қолтаңба жалғандығы, brute force т.б.",
            },
            {
                "path": "backend/app/security.py",
                "explain": "PBKDF2 (600 000 итерация), JWT HS256, токенді кері қайтарып алу, brute-force блогы.",
            },
        ],
        "run": ["security_tests", "zap_baseline"],
        "screenshots": ["zap/*.png", "static/bandit_report.png"],
        "reports": [
            {"label": "Security summary", "path": "reports/security/summary.json"},
            {"label": "ZAP baseline HTML", "path": "reports/security/zap_baseline.html"},
            {"label": "Bandit JSON", "path": "reports/security/bandit.json"},
        ],
        "conclusion": "Қарапайым пайдаланушы әкімші функцияларына және басқалардың брондауларына қол жеткізе алмайды; табылған нақты ескертулер жіктеліп, ұсыныстар берілді.",
        "defense": "Қауіпсіздікті үш деңгейде тексердім: SAST — Bandit кодты талдады, SCA — pip-audit тәуелділіктерді тексерді, DAST — OWASP ZAP жұмыс істеп тұрған қосымшаны сканерледі. Сонымен қатар OWASP Top 10 бойынша автотесттер жаздым: мысалы, alg=none JWT токені немесе рөлі admin-ге өзгертілген токен 401 алады, ал басқа пайдаланушының брондауы 404 береді.",
        "questions": [
            {
                "q": "SQL Injection-нан қалай қорғандыңыз?",
                "a": "SQLAlchemy параметрленген сұраулары; пайдаланушы мәні SQL мәтініне ешқашан жалғанбайды.",
            },
            {
                "q": "Құпиясөз қалай сақталады?",
                "a": "PBKDF2-HMAC-SHA256, кездейсоқ 16 байт тұз, 600 000 итерация; салыстыру — hmac.compare_digest.",
            },
            {
                "q": "JWT-ге қандай шабуылдар тексерілді?",
                "a": "alg=none, басқа кілтпен қол қою, мерзімі өткен токен, payload-ты өзгерту, logout-тан кейінгі токен.",
            },
        ],
    },
    {
        "n": 13,
        "lecture": 13,
        "title": "Regression Testing және Test Automation",
        "short": "Smoke, Sanity, Regression, Retest, flaky, бақыланатын ақау",
        "goal": "Smoke, Sanity, Regression, Retesting, Retest-All, тест таңдау және басымдық беру, flaky тесттерді анықтау; бөлек веткада бақыланатын регрессиялық ақау (MAX_NIGHTS 30→20) енгізіп, нәтижені салыстыру.",
        "theory": [
            "Regression Testing — өзгерістен кейін бұрын жұмыс істеген функциялардың бұзылмағанын тексеру; Retesting — нақты түзетілген ақауды қайта тексеру.",
            "Түрлері: Corrective, Progressive, Selective, Complete (Retest-All), Partial.",
            "Test Prioritization: бизнес маңызы, өзгеріс әсері, ақау тарихы, орындалу уақыты.",
            "Flaky test — кодты өзгертпей қайта іске қосқанда нәтижесі өзгеретін тест.",
        ],
        "tools": [
            "pytest markers (smoke, sanity, regression, p1–p3)",
            "Git ветка regression/max-nights-20",
            "matplotlib графиктер",
        ],
        "steps": [
            "Бастапқы жиынды іске қосу (baseline).",
            "Толық жиынды 5 рет қайталау → flaky анықтау.",
            "Ветка regression/max-nights-20: MAX_NIGHTS = 20 (бақыланатын ақау).",
            "Smoke → Sanity → Regression: failed тесттерді көрсету.",
            "Түзету (MAX_NIGHTS = 30), Retesting және Retest-All.",
            "Дейін/кейін графиктері.",
        ],
        "code": [
            {
                "path": "tests/regression/test_regression_suite.py",
                "explain": "REG-001…REG-012, маркерлер және басымдықтар.",
            },
            {
                "path": "tests/regression/run_regression_experiment.py",
                "explain": "Барлық экспериментті автоматты жүргізеді.",
            },
        ],
        "run": ["smoke", "regression"],
        "screenshots": ["charts/regression_*.png"],
        "reports": [
            {"label": "Regression summary", "path": "reports/regression/summary.json"},
            {"label": "Flaky detection", "path": "reports/regression/flaky_detection.json"},
        ],
        "conclusion": "Бақыланатын ақау регрессиялық тесттермен анықталды, түзетілгеннен кейін барлық тесттер қайта өтті; 5 қайталауда flaky тест бар-жоғы есепте көрсетілген.",
        "defense": "Бөлек Git веткасында ең көп түнді 30-дан 20-ға өзгерттім — бұл бақыланатын регрессия. Smoke тесттер өтіп кетті, өйткені олар тек жүйе жұмыс істей ме, соны тексереді. Ал Sanity және Regression тесттері 29 және 30 түнді брондау енді қабылданбайтынын бірден тапты. Түзеткеннен кейін Retesting және толық Retest-All жүргіздім.",
        "questions": [
            {
                "q": "Retesting пен Regression айырмашылығы?",
                "a": "Retesting — нақты түзетілген ақауды тексеру, Regression — өзгеріс басқа функцияларды бұзбағанын тексеру.",
            },
            {
                "q": "Flaky тестті қалай анықтадыңыз?",
                "a": "Бір кодпен 5 рет іске қостым; кейде өтіп, кейде құлаған тест flaky деп белгіленеді.",
            },
            {
                "q": "Smoke неге ақауды таппады?",
                "a": "Smoke тек негізгі функциялардың тірі екенін тексереді, бизнес-ереже шекараларын тексермейді.",
            },
        ],
    },
    {
        "n": 14,
        "lecture": 14,
        "title": "CI/CD және Continuous Testing",
        "short": "GitHub Actions: build, test, analysis, security, quality gate",
        "goal": "Git репозиторийі, веткалар, Pull Request, GitHub Actions pipeline (build, unit, integration, API, UI, static analysis, security, coverage, quality gate, artifacts, Docker build) құру; failed және сәтті pipeline көрсету.",
        "theory": [
            "CI — әр өзгерісті жиі біріктіріп, автоматты тексеру; Continuous Delivery — шығаруға әрқашан дайын; Continuous Deployment — автоматты түрде шығару.",
            "Git үш аймағы: Working Directory → Staging Area → Repository.",
            "Quality Gate — келесі кезеңге өту шарттары (тест 100 % өтуі, coverage ≥ 80 %, High қауіпсіздік ақауы жоқ).",
        ],
        "tools": ["Git", "GitHub Actions", "Docker, Docker Compose", "ci_local.py (pipeline-ды локалды орындау)"],
        "steps": [
            ".github/workflows/ci.yml — 8 кезең.",
            "Локалды pipeline: python ci_local.py — дәл сол кезеңдерді орындайды.",
            "Failed pipeline: ci/failing-demo веткасында әдейі қате → Quality Gate тоқтатады.",
            "Түзету → сәтті pipeline.",
            "GitHub-қа жүктеу үшін нұсқаулық (авторизация қажет).",
        ],
        "code": [
            {"path": ".github/workflows/ci.yml", "explain": "CI/CD pipeline."},
            {"path": "ci_local.py", "explain": "Pipeline кезеңдерін локалды орындаушы."},
        ],
        "run": ["ci_local"],
        "screenshots": ["charts/cicd_*.png"],
        "reports": [{"label": "CI summary", "path": "reports/ci/summary.json"}],
        "conclusion": "Pipeline кезеңдері локалды түрде нақты орындалды (failed → fixed); GitHub Actions-та іске қосу пайдаланушының GitHub авторизациясын қажет етеді.",
        "defense": "CI pipeline сегіз кезеңнен тұрады: build, статикалық талдау, тесттер, UI тесттер, қауіпсіздік, quality gate, Docker және deploy. Әр кезең алдыңғысы сәтті болса ғана басталады. Failed pipeline көрсету үшін бөлек веткада қате енгіздім — тест кезеңі құлады, quality gate тоқтатты. Түзеткеннен кейін барлық кезеңдер жасыл болды.",
        "questions": [
            {
                "q": "Continuous Delivery мен Deployment айырмашылығы?",
                "a": "Delivery — шығаруға дайын, бірақ шешімді адам қабылдайды; Deployment — автоматты түрде өндіріске шығады.",
            },
            {
                "q": "Artifact дегеніміз?",
                "a": "Pipeline нәтижесінде сақталатын файлдар: тест есептері, coverage, Docker образы.",
            },
            {
                "q": "Docker CI-да не үшін?",
                "a": "Барлық жерде бірдей орта; дерекқорды service ретінде көтеру; образды бір рет құрып, тестілеп, жеткізу.",
            },
        ],
    },
    {
        "n": 15,
        "lecture": 9,
        "title": "Интеграциялық және API тестілеу (9-дәрісте берілген тапсырма)",
        "short": "Postman тізбегі: тіркелу → … → бас тарту, PostgreSQL тұтастығы",
        "goal": "9-дәрістің практикалық тапсырмалары: HTTP әдістерін қолдану, кемінде 6 тест-кейс (1 дұрыс, 3 қате, 2 шекаралық), pytest автоматтандыру, қатені талдау (қате URL/күтілім), 2 интеграциялық сценарий; токендер мен ID-лерді сұраулар арасында автоматты беру және PostgreSQL-дегі деректер тұтастығын тексеру.",
        "theory": [
            "Integration стратегиялары: Big Bang, Top-Down, Bottom-Up, Sandwich.",
            "Postman-да айнымалылар: pm.collectionVariables.set() арқылы токен мен ID келесі сұрауға беріледі.",
            "Collection Runner / Newman — коллекцияны ретімен автоматты орындау және есеп шығару.",
        ],
        "tools": ["Postman, Newman", "pytest", "psql / SQLAlchemy (тұтастық тексеру)"],
        "steps": [
            "Тізбек: Register → Verify → Login (token) → Search (hotelId) → Availability (roomId) → Create (bookingId) → Get → PUT → Cancel → History.",
            "Newman Collection Runner: python postman/run_newman.py.",
            "PostgreSQL тұтастығы: postman/verify_db_integrity.py — bookingId бойынша bookings, users, audit_logs кестелерін тексереді.",
            "6 тест-кейс (1 дұрыс, 3 қате, 2 шекаралық) және 2 интеграциялық сценарий — tests/api/test_lecture9_tasks.py.",
            "Қате талдау: QonaqHub_L9_Failure_Analysis коллекциясы әдейі құлайды.",
        ],
        "code": [
            {
                "path": "postman/QonaqHub_Integration_Chain.postman_collection.json",
                "explain": "10 қадамдық тізбек, айнымалыларды автоматты беру.",
            },
            {"path": "postman/verify_db_integrity.py", "explain": "Postman нәтижесін дерекқормен салыстыру."},
            {"path": "tests/api/test_lecture9_tasks.py", "explain": "9-дәріс тапсырмалары pytest-те."},
        ],
        "run": ["newman"],
        "screenshots": ["postman/*.png"],
        "reports": [
            {"label": "Newman chain JSON", "path": "reports/postman/chain.json"},
            {"label": "DB integrity", "path": "reports/postman/db_integrity.json"},
            {"label": "Failure analysis", "path": "reports/postman/failure.json"},
        ],
        "conclusion": "Тізбек токендер мен ID-лерді автоматты беріп, толық орындалды; PostgreSQL-дегі жазбалар API жауаптарымен сәйкес келеді.",
        "defense": "Postman коллекциясында он сұрау бір-бірімен байланысқан: тіркелу жауабынан растау токенін, кіру жауабынан JWT-ні, іздеуден hotelId-ді, қолжетімділіктен roomId-ді алып, келесі сұрауларға автоматты қоямын. Соңында Python скрипті дерекқорға қосылып, бұл брондаудың шынымен cancelled екенін және аудит журналында create/modify/cancel оқиғалары бар екенін тексереді.",
        "questions": [
            {
                "q": "Токен сұраулар арасында қалай беріледі?",
                "a": "Tests скриптінде pm.collectionVariables.set('token', ...) және келесі сұрауда Authorization: Bearer {{token}}.",
            },
            {
                "q": "Неге тесттер әдейі құлатылды?",
                "a": "9-дәрістің 4-тапсырмасы: қате URL (404) және қате күтілім (9 қала) себебін талдау.",
            },
            {
                "q": "Bottom-Up интеграция?",
                "a": "Алдымен төменгі модульдер (pricing, DB), содан кейін олардың үстіндегі сервистер мен API біріктіріледі.",
            },
        ],
    },
    {
        "n": 16,
        "lecture": 10,
        "title": "«Веб-қосымшаны функционалдық, интерфейстік және автоматтандырылған тестілеу» (10-дәріс)",
        "short": "Қолмен функционалдық, UI/UX, Playwright",
        "goal": "10-дәріс тапсырмасы: сайттың негізгі функцияларын анықтау, кемінде 10 тест-кейс (дұрыс, қате, шекаралық), қолмен тестілеу (формалар, навигация, хабарламалар, DevTools), Playwright+pytest/TS арқылы кемінде 3 автотест (бетті ашу, элемент көрінуі, функционалдық әрекет), Bug Report.",
        "theory": [
            "Функционалдық тестілеу — «жүйе не істейді», UI/UX — «қалай көрінеді және қаншалықты ыңғайлы».",
            "UI тексерулері: орналасу, түстер, шрифттер, контраст, фокус, қате хабарламалары; UX: қадамдар саны, түсініктілік, кері байланыс.",
            "Ақауды талдау алгоритмі: қайталау → дәлел жинау → себеп → түзету → регрессия.",
        ],
        "tools": ["Chrome DevTools (Elements, Network, Console)", "Playwright", "Чек-листтер"],
        "steps": [
            "1-кезең: функциялар — тіркелу, кіру, іздеу, қарау, брондау.",
            "2-кезең: WEB-01…WEB-24 тест-кейстер.",
            "3-кезең: қолмен тестілеу чек-листі + DevTools Network скриншоттары.",
            "4-кезең: Playwright тесттері.",
            "5-кезең: Bug Report.",
        ],
        "code": [
            {
                "path": "tests/ui/specs/01_public.spec.ts",
                "explain": "Бетті ашу, элемент көрінуі, іздеу/сүзгі әрекеттері.",
            }
        ],
        "run": ["ui_chromium"],
        "screenshots": ["ui/*.png", "manual/*"],
        "reports": [
            {"label": "Manual checklist", "path": "reports/manual/manual_checklist.json"},
            {"label": "Playwright HTML", "path": "reports/playwright/html/index.html"},
        ],
        "conclusion": "Үш бөлім (қолмен, UI/UX, автоматтандырылған) орындалды; нәтижелер чек-листте, скриншоттарда және Playwright есебінде.",
        "defense": "Жұмысты үш бөлікке бөлдім. Қолмен тестілеуде формаларды, навигацияны, қате хабарламаларын тексердім және DevTools Network қойындысында API сұрауларын қарадым. UI/UX бөлімінде бейімделгіштік, контраст және пернетақтамен навигацияны тексердім. Автоматтандырылған бөлімде Playwright тесттері бетті ашады, негізгі элементтің көрінуін тексереді және брондау сияқты функционалдық әрекетті орындайды.",
        "questions": [
            {
                "q": "UI мен UX айырмашылығы?",
                "a": "UI — интерфейс элементтерінің көрінісі, UX — пайдаланушының мақсатқа жету тәжірибесі.",
            },
            {"q": "DevTools Network не көрсетеді?", "a": "Әр HTTP сұрау: әдіс, URL, статус, тақырыптар, дене, уақыт."},
            {
                "q": "Автоматты күту неге маңызды?",
                "a": "Элемент пайда болғанша күтеді, sleep-ті азайтып, flaky тесттерді болдырмайды.",
            },
        ],
    },
    {
        "n": 17,
        "lecture": 11,
        "title": "«Веб-қосымшаның өнімділігін JMeter және k6 көмегімен тестілеу» (11-дәріс)",
        "short": "JMeter vs k6: 10/50/100/200 VU, Load A, Stress B",
        "goal": "11-дәріс тапсырмасы: бірдей жүктемемен JMeter және k6 нәтижелерін салыстыру (Average RT, p95, Throughput, Error Rate, сұраулар саны, ресурстар), Load (50 VU, 2 мин) және Stress (50→100→200→400) эксперименттері, оңтайландыру ұсыныстары.",
        "theory": [
            "JMeter — Java, GUI + CLI, XML (.jmx) жоспары, ағын (thread) моделі; k6 — Go, JavaScript сценарийлері, thresholds, CI-ға ыңғайлы, аз ресурс.",
            "Салыстыру әділ болуы үшін бірдей жол, бірдей think time, бірдей ұзақтық пен VU саны қолданылады.",
        ],
        "tools": ["Apache JMeter", "Grafana k6", "Python (талдау, графиктер)", "Excel"],
        "steps": [
            "Сценарийлер: 10/50/100/200 VU.",
            "JMeter CLI: jmeter -n -t qonaqhub_load.jmx -Jusers=N.",
            "k6: k6 run -e VUS=N qonaqhub_load.js.",
            "Кесте: Users, Average RT, p95, RPS, Error %.",
            "Load A мен Stress B салыстыру, қорытынды.",
        ],
        "code": [
            {"path": "performance/jmeter/qonaqhub_load.jmx", "explain": "JMeter жоспары."},
            {"path": "performance/k6/qonaqhub_load.js", "explain": "k6 сценарийі."},
        ],
        "run": ["perf_quick"],
        "screenshots": ["charts/perf_p95_vs_vu.png", "charts/perf_rps_vs_vu.png"],
        "reports": [{"label": "Performance summary", "path": "reports/performance/summary.json"}],
        "conclusion": "Екі құрал бірдей жүктемеде салыстырмалы нәтижелер берді; айырмашылықтар құралдардың архитектурасымен түсіндіріледі (есепте нақты сандар).",
        "defense": "JMeter мен k6-ға бірдей сценарий бердім: үш сұрау, содан кейін бір секунд think time. Кестеде әр жүктеме деңгейінде орташа уақыт, p95, RPS және қателер көрсетілген. Айырмашылықтардың себебі — JMeter Java ағындарын, k6 Go goroutine-дерін қолданады, сондықтан генератордың өз ресурс шығыны әртүрлі.",
        "questions": [
            {
                "q": "k6 thresholds не береді?",
                "a": "Тест нәтижесін автоматты pass/fail етеді (мысалы p95<800 мс), CI-ға ыңғайлы.",
            },
            {
                "q": "Неге нәтижелер сәл өзгеше?",
                "a": "Генераторлардың HTTP клиенттері, keep-alive, уақытты өлшеу тәсілі және ресурс шығыны әртүрлі.",
            },
            {
                "q": "Stress тестте шекті қалай анықтадыңыз?",
                "a": "p95 күрт өскен немесе қателер пайда болған VU деңгейі.",
            },
        ],
    },
    {
        "n": 18,
        "lecture": 12,
        "title": "Прокси-серверді браузерге баптау және Docker арқылы қосу (12-дәріс)",
        "short": "ZAP 8080 (локалды) + ZAP Docker 8090",
        "goal": "12-дәріс тапсырмасы: (1) OWASP ZAP прокси-серверін бір браузерге баптау (локалды ZAP, 8080 порт), (2) ZAP-ты Docker арқылы басқа браузерге қосу (8090 порт); HTTP Request/Response, History, Sites, Alerts көрсету, Browser → Proxy → Backend схемасы, баптауларды қалпына келтіру нұсқаулығы.",
        "theory": [
            "Прокси (intercepting proxy) браузер мен сервер арасында тұрып, барлық HTTP трафикті көреді, жазады және өзгерте алады.",
            "Apple Silicon: ZAP Docker образы (ghcr.io/zaproxy/zaproxy:stable) arm64-ті қолдайды; Docker Desktop контейнерінен хостқа host.docker.internal арқылы қосылады; браузер localhost трафигін проксиге жібермеуі мүмкін, сондықтан 127.0.0.1 орнына хост IP немесе <-loopback> ережесі қолданылады.",
        ],
        "tools": [
            "OWASP ZAP (Desktop, 8080)",
            "OWASP ZAP Docker (8090)",
            "Chrome / Safari / Firefox",
            "ZAP API (curl)",
        ],
        "steps": [
            "1-нұсқа: ZAP.app → Options → Network → Local Servers/Proxies: 127.0.0.1:8080; Chrome-ды --proxy-server=127.0.0.1:8080 параметрімен бөлек профильде ашу.",
            "2-нұсқа: docker compose --profile security up -d zap → 127.0.0.1:8090; Firefox/Safari проксиі 127.0.0.1:8090.",
            "QonaqHub беттерін ашу → History, Sites, Alerts.",
            "Docker прокси арқылы трафикті тексеру: security/run_zap.py proxy-check (curl --proxy → ZAP API History).",
            "Қалпына келтіру: проксиді өшіру нұсқаулығы.",
        ],
        "code": [
            {"path": "docker-compose.yml", "explain": "zap сервисі (profile security), 8090 порт."},
            {"path": "security/run_zap.py", "explain": "ZAP Docker-ді іске қосу, прокси арқылы трафик, есептер."},
            {"path": "security/PROXY_SETUP_KK.md", "explain": "Браузерді баптау және қалпына келтіру нұсқаулығы."},
        ],
        "run": ["zap_baseline"],
        "screenshots": ["proxy/*.png"],
        "reports": [{"label": "Proxy check", "path": "reports/security/zap_proxy_check.json"}],
        "conclusion": "Docker-дегі ZAP прокси арқылы өткен нақты HTTP сұраулар ZAP History-де тіркелді; локалды ZAP + Chrome баптауы нұсқаулықпен және скриншоттармен құжатталды.",
        "defense": "Бірінші нұсқада компьютерге орнатылған ZAP 8080 портта жұмыс істейді, Chrome соған бағытталады. Екінші нұсқада ZAP Docker контейнерінде 8090 портта, оған басқа браузер қосылады. Docker прокси жұмыс істейтінін нақты тексердім: сұрауды прокси арқылы жібердім, ZAP API History-де сол сұрау пайда болды. Apple Silicon-да образ arm64 нұсқасымен жұмыс істейді.",
        "questions": [
            {
                "q": "Прокси қалай жұмыс істейді?",
                "a": "Браузер сұрауды серверге емес, проксиге жібереді; прокси оны жазып, серверге жеткізеді және жауапты қайтарады.",
            },
            {
                "q": "HTTPS трафикті көру үшін не керек?",
                "a": "ZAP Root CA сертификатын браузерге орнату (тек тест профилінде).",
            },
            {
                "q": "Баптауды қалай қайтарасыз?",
                "a": "Браузер/жүйе прокси параметрлерін өшіру, бөлек профильді жою, контейнерді docker compose stop zap арқылы тоқтату.",
            },
        ],
    },
    {
        "n": 19,
        "lecture": 12,
        "title": "OWASP ZAP арқылы web-сайтты қауіпсіздікке тексеру және GitHub Actions арқылы автоматты қауіпсіздік тексеру",
        "short": "ZAP Baseline, SAST, DAST, SCA, Security Gate",
        "goal": "OWASP ZAP Baseline Scan, Bandit, pip-audit (SAST, DAST, SCA) қауіпсіздік тексерулерін CI/CD-ге біріктіру; бөлек Security Workflow, Security Quality Gate, HTML және JSON есептерін artifacts ретінде сақтау.",
        "theory": [
            "DevSecOps: Plan (қауіп модельдеу) → Code (SAST) → Build (SCA) → Test (DAST) → Release → Deploy → Monitor.",
            "ZAP Baseline — пассивті сканерлеу (қауіпсіз), API scan — OpenAPI бойынша.",
            "Security Gate — High тәуекелді ескерту немесе белгілі осал тәуелділік болса, pipeline тоқтайды.",
        ],
        "tools": ["OWASP ZAP (Docker)", "Bandit", "pip-audit", "npm audit", "GitHub Actions security.yml"],
        "steps": [
            "security.yml: sast, sca, dast, security-gate жобалары.",
            "Локалды нақты іске қосу: python security/run_zap.py baseline, security/run_static_analysis.py.",
            "HTML/JSON есептер reports/security/.",
            "Gate логикасы — High (riskcode=3) ескертулер саны.",
        ],
        "code": [
            {"path": ".github/workflows/security.yml", "explain": "Бөлек қауіпсіздік workflow."},
            {"path": "security/run_zap.py", "explain": "ZAP baseline/API scan локалды."},
        ],
        "run": ["zap_baseline", "static"],
        "screenshots": ["zap/*.png"],
        "reports": [
            {"label": "ZAP baseline HTML", "path": "reports/security/zap_baseline.html"},
            {"label": "ZAP baseline JSON", "path": "reports/security/zap_baseline.json"},
            {"label": "Security summary", "path": "reports/security/summary.json"},
        ],
        "conclusion": "SAST, SCA және DAST тексерулері нақты орындалды; Security Gate нәтижесі есепте; GitHub-та іске қосу пайдаланушы авторизациясын қажет етеді.",
        "defense": "Security workflow үш тексеруден тұрады: Bandit кодты, pip-audit тәуелділіктерді, ZAP жұмыс істеп тұрған API-ді тексереді. Соңғы кезең — Security Gate: High деңгейлі ескерту болса, pipeline тоқтайды. Барлық есептер HTML және JSON түрінде artifact ретінде сақталады. Локалды нақты сканерлеу нәтижесін QA Center-дің Security бетінде көрсетемін.",
        "questions": [
            {
                "q": "Baseline scan неге қауіпсіз?",
                "a": "Ол тек пассивті тексереді (тақырыптар, cookie, ақпарат ашылуы), шабуыл сұрауларын жібермейді.",
            },
            {
                "q": "SAST, DAST, SCA айырмашылығы?",
                "a": "SAST — бастапқы код, DAST — жұмыс істеп тұрған қосымша, SCA — сыртқы кітапханалардағы белгілі осалдықтар.",
            },
            {
                "q": "Security Gate қалай шешім қабылдайды?",
                "a": "JSON есептен riskcode=3 (High) ескертулерді санайды; 0-ден көп болса, exit 1.",
            },
        ],
    },
]
