#!/usr/bin/env python3
"""Build Ibex_HAS.docx and Ibex_MAS.docx from Markdown sources.

1. Expand {{PORTS:<file>:<module>}} placeholders with port tables extracted from rtl/.
2. Convert with Pandoc (table of contents, numbered images).
3. Post-process with python-docx: bordered tables, shaded header row, fonts, landscape-safe widths.
"""
import re
import subprocess
import sys
from pathlib import Path

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Pt, RGBColor

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
REPO = ROOT.parent
sys.path.insert(0, str(HERE))
from extract_ports import ports, table  # noqa: E402

FONT = "Arial"


def expand(md: str) -> str:
    def sub(m):
        f, mod = m.group(1), m.group(2)
        return f"**Bảng port của `{mod}`** (trích tự động từ `rtl/{f}`):\n\n" + \
            table(ports(REPO / "rtl" / f, mod))
    return re.sub(r"\{\{PORTS:([^:}]+):([^}]+)\}\}", sub, md)


def shade(cell, color):
    tcpr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), color)
    tcpr.append(shd)


def borders(tbl):
    tblpr = tbl._tbl.tblPr
    b = OxmlElement("w:tblBorders")
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        e = OxmlElement(f"w:{edge}")
        e.set(qn("w:val"), "single")
        e.set(qn("w:sz"), "4")
        e.set(qn("w:color"), "808080")
        b.append(e)
    tblpr.append(b)


def postprocess(path: Path):
    doc = Document(str(path))
    for st in doc.styles:
        try:
            if st.font is not None:
                st.font.name = FONT
                rpr = st.element.get_or_add_rPr()
                rf = rpr.find(qn("w:rFonts"))
                if rf is None:
                    rf = OxmlElement("w:rFonts")
                    rpr.append(rf)
                for a in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
                    rf.set(qn(a), FONT)
        except (AttributeError, ValueError):
            pass
    doc.styles["Normal"].font.size = Pt(10.5)
    for name, size in (("Heading 1", 16), ("Heading 2", 13), ("Heading 3", 11.5)):
        if name in doc.styles:
            doc.styles[name].font.size = Pt(size)
            doc.styles[name].font.color.rgb = RGBColor(0x1F, 0x3A, 0x68)
    for tbl in doc.tables:
        borders(tbl)
        tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
        for r, row in enumerate(tbl.rows):
            for cell in row.cells:
                if r == 0:
                    shade(cell, "DCE6F1")
                for p in cell.paragraphs:
                    p.paragraph_format.space_after = Pt(1)
                    p.paragraph_format.space_before = Pt(1)
                    for run in p.runs:
                        run.font.size = Pt(9)
                        if r == 0:
                            run.font.bold = True
    sec = doc.sections[0]
    for s in doc.sections:
        s.left_margin = s.right_margin = sec.left_margin
    doc.save(str(path))


def build(name: str):
    chapters = ROOT / "src" / name.split("_")[-1].lower()
    if chapters.is_dir():
        text = "\n\n".join(p.read_text(encoding="utf-8")
                             for p in sorted(chapters.glob("*.md")))
    else:
        text = (ROOT / "src" / f"{name}.md").read_text(encoding="utf-8")
    tmp = ROOT / "src" / f".{name}.expanded.md"
    tmp.write_text(expand(text), encoding="utf-8")
    out = ROOT / f"{name}.docx"
    subprocess.run(["pandoc", str(tmp), "-o", str(out), "--toc", "--toc-depth=2", "-M", "toc-title=Mục lục",
                    f"--resource-path={ROOT / 'src'}", "-f", "markdown"], check=True)
    tmp.unlink()
    postprocess(out)
    print("built", out)


if __name__ == "__main__":
    for n in ("Ibex_HAS", "Ibex_MAS"):
        build(n)
