"""Tighten the pandoc DOCX and give its tables a readable shape.

Pandoc's defaults (11pt, 1.08 spacing, 1" margins, borderless tables, unadorned header row)
pushed a 2,547-word proposal to 7 pages and a 592-word budget to 3. This sets a compact but
professional style: 10.5pt body, single spacing, 0.85" margins, bold table headers, light
borders, and column widths that stop the justification column from wrapping into three lines.

    python3.14 tighten_docx.py proposal.docx budget.docx cover-letter.docx
"""
from __future__ import annotations

import sys

from docx import Document
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Pt, Inches
from docx.table import Table
from docx.text.paragraph import Paragraph

USABLE_IN = 7.0          # 8.5" page − 2 × 0.75" margins


def _borders(table) -> None:
    tblPr = table._tbl.tblPr
    for old in tblPr.findall(qn("w:tblBorders")):
        tblPr.remove(old)
    borders = OxmlElement("w:tblBorders")
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        el = OxmlElement(f"w:{edge}")
        el.set(qn("w:val"), "single")
        el.set(qn("w:sz"), "4")
        el.set(qn("w:space"), "0")
        el.set(qn("w:color"), "BFBFBF")
        borders.append(el)
    tblPr.append(borders)


def _widths(table, cols: int) -> tuple[float, ...]:
    if cols == 2:
        return (0.42, 0.58)
    if cols == 3:
        header = [c.text.strip().lower() for c in table.rows[0].cells]
        if len(header) > 1 and header[1] == "amount":
            return (0.32, 0.11, 0.57)      # budget: line item / amount / justification
        return (0.24, 0.33, 0.43)          # proposal: asset / measure / state
    return tuple(1 / cols for _ in range(cols))


def tighten(path: str, body_pt: float = 10.5, margin_in: float = 0.75,
            table_pt: float = 9.5) -> None:
    doc = Document(path)

    for section in doc.sections:
        section.top_margin = Inches(margin_in)
        section.bottom_margin = Inches(margin_in)
        section.left_margin = Inches(margin_in)
        section.right_margin = Inches(margin_in)

    normal = doc.styles["Normal"]
    normal.font.size = Pt(body_pt)
    normal.font.name = "Calibri"
    pf = normal.paragraph_format
    pf.space_before = Pt(0)
    pf.space_after = Pt(3.2)
    pf.line_spacing = 1.0

    for name, size in (("Heading 1", 14), ("Heading 2", 12), ("Heading 3", 11),
                       ("Title", 18), ("Subtitle", 12)):
        try:
            st = doc.styles[name]
            st.font.size = Pt(size)
            st.paragraph_format.space_before = Pt(8)
            st.paragraph_format.space_after = Pt(3)
            st.paragraph_format.keep_with_next = True
        except KeyError:
            pass

    for table in doc.tables:
        table.autofit = False
        _borders(table)
        for row in table.rows:
            trPr = row._tr.get_or_add_trPr()
            if not trPr.findall(qn("w:cantSplit")):
                trPr.append(OxmlElement("w:cantSplit"))   # a row may not break across pages
        cols = len(table.columns)
        fractions = _widths(table, cols)
        for row_idx, row in enumerate(table.rows):
            for col_idx, cell in enumerate(row.cells):
                if col_idx < len(fractions):
                    cell.width = Inches(USABLE_IN * fractions[col_idx])
                for para in cell.paragraphs:
                    para.paragraph_format.space_before = Pt(0)
                    para.paragraph_format.space_after = Pt(0)
                    para.paragraph_format.line_spacing = 1.0
                    for run in para.runs:
                        run.font.size = Pt(table_pt)
                        if row_idx == 0:
                            run.font.bold = True

    # Keep the paragraph that introduces a table on the same page as the table's first rows.
    prev = None
    for child in doc.element.body.iterchildren():
        if child.tag == qn("w:tbl") and prev is not None and prev.tag == qn("w:p"):
            Paragraph(prev, doc).paragraph_format.keep_with_next = True
        prev = child

    doc.save(path)
    print(f"tightened {path}")


if __name__ == "__main__":
    for p in sys.argv[1:]:
        tighten(p)
