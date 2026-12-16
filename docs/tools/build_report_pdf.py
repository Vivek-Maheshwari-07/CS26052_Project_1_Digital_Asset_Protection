"""Render docs/report/FINAL_REPORT.md to docs/report/Digital_Asset_Provenance_Final_Report.pdf (fpdf2; no downloads, system Arial).

Markdown subset: #, ##, ### headings, paragraphs, **bold**, `code`, '- ' bullets, '> ' quotes, pipe tables, and one proof image
inserted after the paragraph that mentions 'blind_false_evidence_pairs.png'."""
import html
import os
import re

from fpdf import FPDF
from fpdf.fonts import FontFace

HERE = os.path.dirname(os.path.abspath(__file__))
DOCS = os.path.dirname(HERE)
SRC = os.path.join(DOCS, "report", "FINAL_REPORT.md")
OUT = os.path.join(DOCS, "report", "Digital_Asset_Provenance_Final_Report.pdf")
IMG = os.path.join(DOCS, "evidence", "20261028_day9", "blind_false_evidence_pairs.png")
FONTS = r"C:\Windows\Fonts"


def inline(t: str) -> str:
    t = html.escape(t, quote=False)
    t = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", t)
    t = re.sub(r"`(.+?)`", r"<i>\1</i>", t)
    return t


class Doc(FPDF):
    def footer(self):
        self.set_y(-12)
        self.set_font("Arial", "", 8)
        self.set_text_color(110, 110, 120)
        self.cell(0, 6, f"Digital Asset Provenance  |  final report  |  page {self.page_no()}", align="C")


pdf = Doc(format="A4")
pdf.set_margins(16, 14, 16)
pdf.set_auto_page_break(True, 16)
for name, f in (("", "arial.ttf"), ("B", "arialbd.ttf"), ("I", "ariali.ttf"), ("BI", "arialbi.ttf")):
    pdf.add_font("Arial", name, os.path.join(FONTS, f))
pdf.add_page()

lines = open(SRC, encoding="utf-8").read().split("\n")
i = 0
INK = (27, 36, 48)
while i < len(lines):
    ln = lines[i]
    if not ln.strip():
        i += 1
        continue
    pdf.set_text_color(*INK)
    if ln.startswith("# "):
        pdf.set_font("Arial", "B", 19)
        pdf.multi_cell(0, 8.5, ln[2:], new_x="LMARGIN", new_y="NEXT")
        pdf.ln(1)
    elif ln.startswith("## "):
        pdf.ln(2)
        pdf.set_font("Arial", "B", 13)
        pdf.set_text_color(37, 99, 235)
        pdf.multi_cell(0, 6.5, ln[3:], new_x="LMARGIN", new_y="NEXT")
        pdf.set_text_color(*INK)
        pdf.ln(0.5)
    elif ln.startswith("### "):
        pdf.ln(1)
        pdf.set_font("Arial", "B", 10.5)
        pdf.multi_cell(0, 5.5, ln[4:], new_x="LMARGIN", new_y="NEXT")
    elif ln.startswith("|"):
        rows = []
        while i < len(lines) and lines[i].startswith("|"):
            cells = [c.strip() for c in lines[i].strip().strip("|").split("|")]
            if not all(re.fullmatch(r":?-{3,}:?", c) for c in cells):
                rows.append(cells)
            i += 1
        i -= 1
        n = len(rows[0])
        wide = max(range(n), key=lambda c: sum(len(r[c]) for r in rows))
        weights = [3 if c == wide else 1 for c in range(n)]
        tot = sum(weights)
        pdf.set_font("Arial", "", 7.6)
        with pdf.table(col_widths=tuple(w / tot for w in weights), line_height=3.9, padding=1, text_align="LEFT",
                       first_row_as_headings=True,
                       headings_style=FontFace(emphasis="BOLD", color=(255, 255, 255), fill_color=(37, 99, 235))) as tbl:
            for ri, r in enumerate(rows):
                row = tbl.row()
                for c in r:
                    row.cell(re.sub(r"\*\*(.+?)\*\*", r"\1", c).replace("`", ""))
        pdf.ln(2)
    elif ln.startswith("- "):
        pdf.set_font("Arial", "", 9.2)
        while i < len(lines) and lines[i].startswith("- "):
            pdf.set_x(pdf.l_margin + 3)
            pdf.set_font("Arial", "", 9.2)
            pdf.multi_cell(0, 4.6, "\u2022 " + re.sub(r"\*\*(.+?)\*\*", r"\1", lines[i][2:]).replace("`", ""), markdown=False,
                           new_x="LMARGIN", new_y="NEXT")
            i += 1
        i -= 1
        pdf.ln(1)
    elif ln.startswith("> "):
        txt = []
        while i < len(lines) and lines[i].startswith("> "):
            txt.append(lines[i][2:])
            i += 1
        i -= 1
        pdf.set_fill_color(230, 239, 247)
        pdf.set_font("Arial", "I", 9.2)
        pdf.set_x(pdf.l_margin + 3)
        pdf.multi_cell(pdf.w - pdf.l_margin - pdf.r_margin - 6, 4.8, " ".join(txt), fill=True, new_x="LMARGIN", new_y="NEXT")
        pdf.ln(1.5)
    elif ln.startswith("!["):
        m = re.match(r"!\[(.*)\]\((.+)\)", ln)
        path = os.path.join(os.path.dirname(SRC), m.group(2)) if m else ""
        if m and os.path.isfile(path):
            from PIL import Image as _PIL
            iw, ih = _PIL.open(path).size
            maxw, maxh = pdf.w - pdf.l_margin - pdf.r_margin, 92
            w = min(maxw, maxh * iw / ih)
            h = w * ih / iw
            if pdf.get_y() + h + 12 > pdf.h - 18:
                pdf.add_page()
            pdf.image(path, x=(pdf.w - w) / 2, w=w, h=h)
            pdf.ln(1)
            pdf.set_font("Arial", "I", 8)
            pdf.multi_cell(0, 4, m.group(1), align="C", new_x="LMARGIN", new_y="NEXT")
            pdf.ln(2)
    else:
        para = [ln]
        while i + 1 < len(lines) and lines[i + 1].strip() and not re.match(r"^(#|\||- |> |!\[)", lines[i + 1]):
            i += 1
            para.append(lines[i])
        text = " ".join(para)
        pdf.set_font("Arial", "", 9.2)
        pdf.multi_cell(0, 4.7, text.replace("`", ""), markdown=True, new_x="LMARGIN", new_y="NEXT")
        pdf.ln(1.2)
    i += 1

pdf.output(OUT)
print("pages:", pdf.page_no(), "->", OUT)
