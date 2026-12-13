"""Small python-docx toolkit: academic formatting (Times New Roman 14, 1.5 spacing, justified, page numbers,
numbered figure/table captions, code listings)."""

from __future__ import annotations

from pathlib import Path

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

FONT = "Times New Roman"
MONO = "Courier New"


def _set_font(
    run,
    name: str = FONT,
    size: float | None = None,
    bold: bool | None = None,
    italic: bool | None = None,
    color: str | None = None,
):
    run.font.name = name
    rpr = run._element.get_or_add_rPr()
    rfonts = rpr.find(qn("w:rFonts"))
    if rfonts is None:
        rfonts = OxmlElement("w:rFonts")
        rpr.append(rfonts)
    for a in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
        rfonts.set(qn(a), name)
    if size:
        run.font.size = Pt(size)
    if bold is not None:
        run.bold = bold
    if italic is not None:
        run.italic = italic
    if color:
        run.font.color.rgb = RGBColor.from_string(color)


def _field(paragraph, instr: str) -> None:
    run = paragraph.add_run()
    for tag, text in (("begin", None), (None, instr), ("separate", None), (None, "1"), ("end", None)):
        if tag:
            el = OxmlElement("w:fldChar")
            el.set(qn("w:fldCharType"), tag)
            run._r.append(el)
        elif text == instr:
            el = OxmlElement("w:instrText")
            el.set(qn("xml:space"), "preserve")
            el.text = instr
            run._r.append(el)
        else:
            t = OxmlElement("w:t")
            t.text = text
            run._r.append(t)
    _set_font(run, size=12)


class Report:
    def __init__(self) -> None:
        self.doc = Document()
        self.fig = 0
        self.tab = 0
        self.listing = 0
        sec = self.doc.sections[0]
        sec.page_height, sec.page_width = Cm(29.7), Cm(21.0)
        sec.left_margin, sec.right_margin, sec.top_margin, sec.bottom_margin = Cm(3), Cm(1.5), Cm(2), Cm(2)
        st = self.doc.styles["Normal"]
        st.font.name = FONT
        st.font.size = Pt(14)
        st.element.rPr.rFonts.set(qn("w:eastAsia"), FONT)
        pf = st.paragraph_format
        pf.line_spacing = 1.5
        pf.space_after = Pt(0)
        pf.space_before = Pt(0)
        for lvl, size in ((1, 16), (2, 14), (3, 14)):
            hs = self.doc.styles[f"Heading {lvl}"]
            hs.font.name = FONT
            hs.font.size = Pt(size)
            hs.font.bold = True
            hs.font.color.rgb = RGBColor(0, 0, 0)
            hs.element.rPr.rFonts.set(qn("w:eastAsia"), FONT)
            for a in ("w:ascii", "w:hAnsi", "w:cs"):
                hs.element.rPr.rFonts.set(qn(a), FONT)
            for a in ("w:asciiTheme", "w:hAnsiTheme", "w:eastAsiaTheme", "w:cstheme"):  # theme fonts override w:ascii
                hs.element.rPr.rFonts.attrib.pop(qn(a), None)
            hs.paragraph_format.space_before = Pt(12)
            hs.paragraph_format.space_after = Pt(6)
            hs.paragraph_format.line_spacing = 1.5
            hs.paragraph_format.keep_with_next = True
        footer = sec.footer.paragraphs[0]
        footer.alignment = WD_ALIGN_PARAGRAPH.CENTER
        _field(footer, "PAGE")

    # ---------------------------------------------------------------- text -----
    def title_page(self, lines_top: list[str], title: str, subtitle: str, author: list[str], city_year: str) -> None:
        for t in lines_top:
            self.p(t, align="center", bold=True, indent=False)
        for _ in range(6):
            self.p("", indent=False)
        self.p(title, align="center", bold=True, size=18, indent=False)
        self.p(subtitle, align="center", size=14, indent=False)
        for _ in range(5):
            self.p("", indent=False)
        for a in author:
            self.p(a, align="right", indent=False)
        for _ in range(4):
            self.p("", indent=False)
        self.p(city_year, align="center", indent=False)
        self.page_break()

    def toc(self) -> None:
        self.p("МАЗМҰНЫ", align="center", bold=True, indent=False)
        para = self.doc.add_paragraph()
        _field(para, 'TOC \\o "1-2" \\h \\z \\u')
        self.page_break()

    def h1(self, text: str) -> None:
        for r in self.doc.add_heading(text, level=1).runs:
            _set_font(r, FONT, bold=True, color="000000")

    def h2(self, text: str) -> None:
        for r in self.doc.add_heading(text, level=2).runs:
            _set_font(r, FONT, bold=True, color="000000")

    def h3(self, text: str) -> None:
        for r in self.doc.add_heading(text, level=3).runs:
            _set_font(r, FONT, bold=True, color="000000")

    def p(
        self,
        text: str,
        align: str = "justify",
        bold: bool = False,
        italic: bool = False,
        size: float = 14,
        indent: bool = True,
    ):
        para = self.doc.add_paragraph()
        para.alignment = {
            "justify": WD_ALIGN_PARAGRAPH.JUSTIFY,
            "center": WD_ALIGN_PARAGRAPH.CENTER,
            "right": WD_ALIGN_PARAGRAPH.RIGHT,
            "left": WD_ALIGN_PARAGRAPH.LEFT,
        }[align]
        if indent:
            para.paragraph_format.first_line_indent = Cm(1.25)
        _set_font(para.add_run(text), size=size, bold=bold, italic=italic)
        return para

    def rich(self, parts: list[tuple[str, bool]]) -> None:
        para = self.doc.add_paragraph()
        para.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        para.paragraph_format.first_line_indent = Cm(1.25)
        for text, bold in parts:
            _set_font(para.add_run(text), size=14, bold=bold)

    def bullets(self, items: list[str], numbered: bool = False) -> None:
        for i, it in enumerate(items, 1):
            para = self.doc.add_paragraph()
            para.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
            para.paragraph_format.left_indent = Cm(1.25)
            para.paragraph_format.first_line_indent = Cm(-0.6)
            _set_font(para.add_run(f"{i}) " if numbered else "– "), size=14)
            _set_font(para.add_run(it), size=14)

    def page_break(self) -> None:
        self.doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)

    # ------------------------------------------------------------- objects -----
    def table(
        self, caption: str, cols: list[str], rows: list[list], widths: list[float] | None = None, size: float = 11
    ) -> None:
        self.tab += 1
        cap = self.p(f"Кесте {self.tab} – {caption}", align="left", indent=False, size=14)
        cap.paragraph_format.keep_with_next = True
        t = self.doc.add_table(rows=1, cols=len(cols))
        t.style = "Table Grid"
        t.alignment = WD_TABLE_ALIGNMENT.CENTER
        for i, c in enumerate(cols):
            cell = t.rows[0].cells[i]
            cell.text = ""
            _set_font(cell.paragraphs[0].add_run(str(c)), size=size, bold=True)
            shd = OxmlElement("w:shd")
            shd.set(qn("w:val"), "clear")
            shd.set(qn("w:fill"), "E8E1D2")
            cell._tc.get_or_add_tcPr().append(shd)
        for r in rows:
            cells = t.add_row().cells
            for i, v in enumerate(r):
                cells[i].text = ""
                para = cells[i].paragraphs[0]
                para.paragraph_format.line_spacing = 1.0
                _set_font(para.add_run("" if v is None else str(v)), size=size)
        if not widths:  # proportional to content length, so long text columns get the room
            lens = [
                min(max([len(str(c))] + [len("" if r[i] is None else str(r[i])) for r in rows if i < len(r)]), 60)
                for i, c in enumerate(cols)
            ]
            lens = [max(n, 4) for n in lens]
            total = sum(lens)
            widths = [max(1.4, 16.5 * n / total) for n in lens]

            # never narrower than the longest single word of the column (avoids words split across lines)
            def word_cm(word: str) -> float:  # Times New Roman: capitals and "_" are wider than lowercase
                return (
                    sum(0.27 if (ch.isupper() or ch in "_%@") else 0.23 if ord(ch) > 127 else 0.2 for ch in word)
                    * size
                    / 11
                )

            floor = []
            for i, c in enumerate(cols):
                words = [w for x in [c, *[r[i] for r in rows if i < len(r)]] for w in str(x or "").split()]
                floor.append(min(6.0, 0.4 + max((word_cm(w) for w in words), default=0.0)))
            widths = [max(w, f) for w, f in zip(widths, floor, strict=True)]
            extra = sum(widths) - 16.5
            if extra > 0:  # take the overflow from columns that are wider than their floor
                slack = [w - f for w, f in zip(widths, floor, strict=True)]
                total_slack = sum(slack)
                if total_slack >= extra:
                    widths = [w - extra * sl / total_slack for w, sl in zip(widths, slack, strict=True)]
                else:  # words cannot all fit: scale every column down proportionally
                    widths = [w * 16.5 / sum(widths) for w in widths]
        t.autofit = False
        if widths:
            for i, w in enumerate(widths):  # tblGrid widths: LibreOffice/Word use these for layout
                t.columns[i].width = Cm(w)
            tblw = t._tbl.tblPr.find(qn("w:tblW"))
            if tblw is None:
                tblw = OxmlElement("w:tblW")
                t._tbl.tblPr.append(tblw)
            tblw.set(qn("w:type"), "dxa")
            tblw.set(qn("w:w"), str(int(sum(widths) * 567)))
            for row in t.rows:
                for i, w in enumerate(widths):
                    row.cells[i].width = Cm(w)
        self.doc.add_paragraph()

    def image(self, path: Path, caption: str, width_cm: float = 16) -> bool:
        if not path.exists():
            self.p(f"[Not Run] Сурет файлы жоқ: {path.name}", italic=True, indent=False, size=12)
            return False
        self.fig += 1
        para = self.doc.add_paragraph()
        para.alignment = WD_ALIGN_PARAGRAPH.CENTER
        para.paragraph_format.keep_with_next = True
        from PIL import Image  # local import: only needed for picture sizing

        with Image.open(path) as im:
            ratio = im.height / im.width
        max_h = 18.0  # cm: keeps the picture and its caption on one A4 page
        if width_cm * ratio > max_h:
            para.add_run().add_picture(str(path), height=Cm(max_h))
        else:
            para.add_run().add_picture(str(path), width=Cm(width_cm))
        self.p(f"Сурет {self.fig} – {caption}", align="center", indent=False, size=14)
        return True

    def code(self, text: str, caption: str, max_lines: int = 80) -> None:
        self.listing += 1
        lines = text.rstrip("\n").split("\n")
        if len(lines) > max_lines:
            lines = [*lines[:max_lines], f"... (тағы {len(lines) - max_lines} жол — толық нұсқасы жоба файлында)"]
        cap = self.p(f"Листинг {self.listing} – {caption}", align="left", indent=False)
        cap.paragraph_format.keep_with_next = True
        t = self.doc.add_table(rows=1, cols=1)
        t.style = "Table Grid"
        cell = t.rows[0].cells[0]
        shd = OxmlElement("w:shd")
        shd.set(qn("w:val"), "clear")
        shd.set(qn("w:fill"), "F6F3EC")
        cell._tc.get_or_add_tcPr().append(shd)
        cell.text = ""
        para = cell.paragraphs[0]
        para.paragraph_format.line_spacing = 1.0
        for i, ln in enumerate(lines):
            run = para.add_run(ln)
            _set_font(run, name=MONO, size=9)
            if i < len(lines) - 1:
                run.add_break()
        self.doc.add_paragraph()

    def save(self, path: Path) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        self.doc.save(path)
