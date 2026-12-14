"""Builds Задания/NN — <name>/ : one self-contained folder per exam task.

Each folder: the Word report (copy of Practice_NN.docx), a simple Russian explanation (.docx),
picture copies, and ЗАПУСК.command — a menu that runs ONLY the predefined test commands of that task.
Re-run after rebuilding the reports:  .venv/bin/python documentation/build_task_folders.py
"""

from __future__ import annotations

import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "documentation"))

from docx_kit import Report
from qa_center.content.tasks_kk import GROUP, STUDENT, TASKS
from task_details_kk import D
from task_ru import RU

OUT = ROOT / "Задания"
SHOTS = ROOT / "screenshots"

# id -> (label RU, shell command run from project root, needs confirmation)
CMDS: dict[str, tuple[str, str, bool]] = {
    "acceptance": ("Приёмочные тесты (acceptance)", "$PY RUN_ALL_TESTS.py acceptance", False),
    "all": ("Все pytest-тесты + покрытие кода", "$PY RUN_ALL_TESTS.py", False),
    "unit": ("Unit-тесты", "$PY RUN_ALL_TESTS.py unit", False),
    "integration": ("Integration-тесты", "$PY RUN_ALL_TESTS.py integration", False),
    "system": ("System + Acceptance тесты", "$PY RUN_ALL_TESTS.py system acceptance", False),
    "api": ("API-тесты (pytest)", "$PY RUN_ALL_TESTS.py api", False),
    "security_tests": ("Тесты безопасности OWASP (pytest)", "$PY RUN_ALL_TESTS.py security", False),
    "regression": ("Регрессионный набор", "$PY RUN_ALL_TESTS.py regression", False),
    "smoke": ("Smoke-тесты", "$PY RUN_ALL_TESTS.py --marker smoke", False),
    "blackbox": (
        "Black-box и White-box тесты",
        "$PY -m pytest tests/unit/test_blackbox.py tests/unit/test_whitebox.py -v",
        False,
    ),
    "debugging": ("Демо отладки (ошибки, pdb, logging)", "$PY debugging/run_debugging_demo.py", False),
    "static": ("Статический анализ (Ruff, Pylint, mypy, Bandit)", "$PY security/run_static_analysis.py", False),
    "newman": ("Postman / Newman", "$PY postman/run_newman.py", False),
    "ui_chromium": ("Playwright UI-тесты (Chromium)", "(cd tests/ui && npx playwright test --project=chromium)", False),
    "ci_local": ("Локальный CI-конвейер (8 этапов)", "$PY ci_local.py", False),
    "perf_quick": (
        "Нагрузка k6 10/50 пользователей (коротко)",
        "PERF_DURATION=20 $PY performance/run_performance.py k6",
        True,
    ),
    "zap_baseline": ("OWASP ZAP Baseline (Docker, только локальный сайт)", "$PY security/run_zap.py baseline", True),
}

MENU = r"""#!/bin/bash
# Задание __N__ — меню. Запускает только заранее определённые команды этого задания.
cd "$(dirname "$0")/../.." || exit 1
PY=.venv/bin/python
HERE="Задания/__DIR__"
c() { printf "\033[1;36m%s\033[0m\n" "$*"; }

ensure_site() {
  if ! curl -fs http://127.0.0.1:8000/api/health >/dev/null 2>&1; then
    c "Сайт QonaqHub не запущен — запускаю START_MAC.command (база данных + сервер)…"
    bash START_MAC.command
  fi
}
run() { # label, command, heavy
  if [ "$3" = "1" ]; then
    printf "\033[1;33mЭто нагрузка/сканирование локального сайта. Остановить можно Ctrl+C. Запустить? (y/n): \033[0m"
    read -r a; [ "$a" = "y" ] || { echo "Отменено."; return; }
  fi
  ensure_site
  c "▶ $1"; echo "   $2"; echo
  bash -c "PY=$PY; $2"; rc=$?
  echo; c "Готово (код выхода $rc; 0 = всё прошло). Результаты: пункт R."
}

while true; do
  echo
  c "=============================================================="
  c " Задание __N__: __TITLE__"
  c "=============================================================="
__ITEMS__
  echo "  W) Открыть отчёт Word (Practice___NN__.docx)"
  echo "  E) Открыть объяснение на русском"
  echo "  R) Открыть результаты (отчёты)"
  echo "  S) Открыть картинки и скриншоты"
  echo "  K) Открыть код"
  echo "  Q) Выход"
  printf "Выберите: "; read -r ch
  case "$ch" in
__CASES__
    w|W) open "$HERE/Отчёт___NN__.docx" ;;
    e|E) open "$HERE/Объяснение___NN__.docx" ;;
    r|R) __REPORTS__ ;;
    s|S) open "$HERE/Картинки" ;;
    k|K) __CODE__ ;;
    q|Q) exit 0 ;;
    *) echo "Нет такого пункта." ;;
  esac
done
"""


def q(s: str) -> str:
    return "'" + s.replace("'", "'\\''") + "'"


def pictures(t: dict) -> list[Path]:
    pats = (
        list(D.get(t["n"], {}).get("charts", [])) + list(D.get(t["n"], {}).get("shots", [])) + t.get("screenshots", [])
    )
    seen: list[Path] = []
    for pat in pats:
        for f in sorted(SHOTS.glob(pat)):
            if f.is_file() and f.suffix.lower() in (".png", ".jpg", ".jpeg") and f not in seen:
                seen.append(f)
    return seen


def explanation(t: dict, ru: dict, run_ids: list[str], out: Path) -> None:
    r = Report()
    r.p(f"Задание {t['n']}. {ru['folder']}", align="center", bold=True, size=16, indent=False)
    r.p(t["title"], align="center", indent=False)
    r.p(f"{STUDENT}, {GROUP}", align="center", indent=False)
    r.h2("1. Суть простыми словами")
    r.p(ru["idea"])
    r.h2("2. Что я сделала")
    r.bullets(ru["done"], numbered=True)
    r.h2("3. Как показать преподавателю")
    steps = ["Двойной клик по файлу «ЗАПУСК.command» в этой папке — откроется меню в Терминале."]
    for i, rid in enumerate(run_ids, 1):
        steps.append(
            f"Пункт {i} — {CMDS[rid][0]}{' (спросит подтверждение, остановка Ctrl+C)' if CMDS[rid][2] else ''}."
        )
    steps += [
        "Пункт R — открыть настоящие результаты, S — картинки, K — код, W — отчёт Word.",
        ru["show"],
    ]
    r.bullets(steps, numbered=True)
    r.h2("4. Что сказать (на казахском — из отчёта)")
    r.p(t["defense"])
    r.h2("5. Вопросы преподавателя и ответы (на казахском)")
    for qa in t.get("questions", []):
        r.p(qa["q"], bold=True, indent=False)
        r.p(qa["a"])
    r.h2("6. Где что лежит")
    r.bullets(
        [f"Отчёт: Отчёт_{t['n']:02d}.docx (13 разделов, на казахском)."]
        + [f"Результат: {x['label']} — {x['path']}" for x in t.get("reports", [])]
        + [f"Код: {c['path']}" for c in t.get("code", [])]
    )
    r.save(out)


def main() -> None:
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir()
    for t in TASKS:
        n, ru = t["n"], RU[t["n"]]
        name = f"{n:02d} — {ru['folder']}"
        d = OUT / name
        (d / "Картинки").mkdir(parents=True)
        shutil.copy2(ROOT / "documentation" / "practices" / f"Practice_{n:02d}.docx", d / f"Отчёт_{n:02d}.docx")
        for i, f in enumerate(pictures(t), 1):
            shutil.copy2(f, d / "Картинки" / f"{i:02d}_{f.name}")
        run_ids = [x for x in t.get("run", []) if x in CMDS]
        explanation(t, ru, run_ids, d / f"Объяснение_{n:02d}.docx")

        items = (
            "\n".join(f'  echo "  {i}) {CMDS[rid][0]}"' for i, rid in enumerate(run_ids, 1))
            or '  echo "  (в этом задании нечего запускать — смотрите отчёт и результаты)"'
        )
        cases = "\n".join(
            f"    {i}) run {q(CMDS[rid][0])} {q(CMDS[rid][1])} {1 if CMDS[rid][2] else 0} ;;"
            for i, rid in enumerate(run_ids, 1)
        )
        reps = [x["path"] for x in t.get("reports", []) if (ROOT / x["path"]).exists()]
        codes = [c["path"] for c in t.get("code", []) if (ROOT / c["path"]).exists()]
        rep_cmd = "; ".join(f"open {q(p)}" for p in reps) or "echo 'Результатов пока нет'"
        code_cmd = "; ".join(f"open -e {q(p)}" for p in codes) or "echo 'Нет файлов кода'"
        script = (
            MENU.replace("__N__", str(n))
            .replace("__NN__", f"{n:02d}")
            .replace("__DIR__", name)
            .replace("__TITLE__", ru["folder"])
            .replace("__ITEMS__", items)
            .replace("__CASES__", cases)
            .replace("__REPORTS__", rep_cmd)
            .replace("__CODE__", code_cmd)
        )
        cmd = d / "ЗАПУСК.command"
        cmd.write_text(script, encoding="utf-8")
        cmd.chmod(0o755)
        print(f"{name}: {len(run_ids)} команд, {len(list((d / 'Картинки').iterdir()))} картинок, отчётов {len(reps)}")

    (OUT / "КАК ПОЛЬЗОВАТЬСЯ.txt").write_text(
        "Каждое задание — отдельная папка (01…19).\n\n"
        "В папке:\n"
        "  Отчёт_NN.docx        — отчёт для сдачи (на казахском, 13 разделов)\n"
        "  Объяснение_NN.docx   — простое объяснение на русском + что сказать и ответы на вопросы\n"
        "  ЗАПУСК.command       — двойной клик: меню, чтобы запустить тесты этого задания и открыть результаты\n"
        "  Картинки/            — графики и скриншоты этого задания\n\n"
        "Если macOS не даёт открыть ЗАПУСК.command: правый клик → Открыть → Открыть.\n"
        "Сайт QA Center для этого не нужен. Если сайт QonaqHub не запущен, меню запустит его само.\n",
        encoding="utf-8",
    )


if __name__ == "__main__":
    main()
