#!/usr/bin/env python3
"""Builds documentation/Theory_Answers.docx — answers to the theoretical exam questions (15 lecture topics).

Content: theory_kk_1.py, theory_kk_2.py, theory_kk_3.py. QonaqHub examples cite only real, recorded results.
"""

from __future__ import annotations

import re
import sys
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from docx_kit import Report
from theory_kk_1 import TOPICS_1
from theory_kk_2 import TOPICS_2
from theory_kk_3 import TOPICS_3

DOC = Path(__file__).resolve().parent
TOPICS = TOPICS_1 + TOPICS_2 + TOPICS_3
NUMBERED = re.compile(r"^\d+\)\s*")
TOP = [
    "ҚАЗАҚСТАН РЕСПУБЛИКАСЫ ҒЫЛЫМ ЖӘНЕ ЖОҒАРЫ БІЛІМ МИНИСТРЛІГІ",
    "",
    "«Талдау, тестілеу және түзету қосымшалары» пәні",
]


def render(rep: Report, item) -> None:
    if isinstance(item, str):
        rep.p(item)
    elif item[0] == "b":
        items = item[1]
        if all(NUMBERED.match(i) for i in items):
            rep.bullets([NUMBERED.sub("", i) for i in items], numbered=True)
        else:
            rep.bullets(items)
    elif item[0] == "t":
        _, caption, cols, rows = item
        rep.table(caption, cols, rows, size=11)
    elif item[0] == "ex":
        rep.rich([("QonaqHub мысалы: ", True), (item[1], False)])
    else:
        raise ValueError(f"unknown item {item[0]!r}")


def strip_number(q: str) -> str:
    return re.sub(r"^\d+(\.\d+)?\.\s*", "", q).strip()


def main() -> Path:
    rep = Report()
    rep.title_page(
        TOP,
        "ТЕОРИЯЛЫҚ СҰРАҚТАРҒА ЖАУАПТАР",
        "Емтиханға дайындық: 15 дәріс тақырыбы бойынша",
        ["Дайындаған: Мелс Фариза, АЖ-43"],
        str(date.today().year),
    )
    rep.toc()
    rep.h1("Құжатты пайдалану")
    total = sum(len(t["q"]) for t in TOPICS)
    rep.p(
        "Емтихан билеті 2 теориялық сұрақтан және 1 зертханалық жұмыстан тұрады. Бұл құжатта «Емтихан сұрақтары» "
        f"құжатындағы 15 дәріс тақырыбының барлық сұрақтарына жауап берілген (барлығы {total} жауап). Әр жауаптың "
        "соңында, мүмкін болған жерде, «QonaqHub мысалы» берілген — бұл сандар жобада нақты орындалған тексерулердің "
        "есеп файлдарынан алынған (reports/ қалтасы), ойдан шығарылмаған."
    )
    rep.p(
        "Дереккөздер: дәріс материалдары (9, 12, 13, 14-дәрістердің толық мәтіні; қалған дәрістердің жоспарлары мен "
        "тақырыптары), ISTQB Foundation Level терминологиясы, ISO/IEC 25010 және 25040, OWASP Top 10. 15-тақырыптың "
        "дәрісі берілмеген, сондықтан оның жауабы осы стандарттар мен курстың алдыңғы тақырыптары негізінде құрылды."
    )
    rep.p(
        "Жауап беру ұсынысы: алдымен анықтаманы айтыңыз, содан кейін негізгі түрлерін/кезеңдерін атаңыз, соңында "
        "QonaqHub-тан бір нақты мысал келтіріңіз."
    )
    for t in TOPICS:
        rep.page_break()
        rep.h1(f"{t['n']}-тақырып. {t['title']}")
        for i, (question, answer) in enumerate(t["q"], 1):
            rep.h2(f"{t['n']}.{i}. {strip_number(question)}")
            for item in answer:
                render(rep, item)
    out = DOC / "Theory_Answers.docx"
    rep.save(out)
    print("built", out, "topics", len(TOPICS), "answers", total)
    return out


if __name__ == "__main__":
    main()
