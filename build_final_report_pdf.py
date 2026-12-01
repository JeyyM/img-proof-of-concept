"""Render Final Report.md as a single-column submission PDF."""

import re
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import inch
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    ListFlowable,
    ListItem,
    KeepTogether,
)

pdfmetrics.registerFont(TTFont("Times", r"C:\Windows\Fonts\times.ttf"))
pdfmetrics.registerFont(TTFont("Times-Bold", r"C:\Windows\Fonts\timesbd.ttf"))
pdfmetrics.registerFont(TTFont("Times-Italic", r"C:\Windows\Fonts\timesi.ttf"))

SRC = Path(r"C:\Users\asus\Desktop\New folder\Final Report.md")
OUT = Path(r"C:\Users\asus\Desktop\New folder\Final Report.pdf")


def styles():
    return {
        "title": ParagraphStyle(
            "Title", fontName="Times-Bold", fontSize=16, leading=19,
            alignment=TA_CENTER, spaceAfter=6,
        ),
        "sub": ParagraphStyle(
            "Subhead", fontName="Times", fontSize=11, leading=14,
            alignment=TA_CENTER, spaceAfter=2,
        ),
        "date": ParagraphStyle(
            "Date", fontName="Times-Italic", fontSize=11, leading=14,
            alignment=TA_CENTER, spaceAfter=12,
        ),
        "h1": ParagraphStyle(
            "H1", fontName="Times-Bold", fontSize=13, leading=16,
            spaceBefore=12, spaceAfter=6, textColor=colors.black,
        ),
        "h2": ParagraphStyle(
            "H2", fontName="Times-Bold", fontSize=11, leading=14,
            spaceBefore=8, spaceAfter=4,
        ),
        "body": ParagraphStyle(
            "Body", fontName="Times", fontSize=11, leading=15,
            alignment=TA_JUSTIFY, spaceAfter=8, firstLineIndent=0,
        ),
        "th": ParagraphStyle(
            "TH", fontName="Times-Bold", fontSize=8, leading=10,
            alignment=TA_LEFT,
        ),
        "td": ParagraphStyle(
            "TD", fontName="Times", fontSize=8, leading=10,
            alignment=TA_LEFT,
        ),
    }


def xml(text):
    text = text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    text = text.replace("`", "")
    text = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", text)
    return text


def parse(st):
    lines = SRC.read_text(encoding="utf-8").splitlines()
    story = []
    buf = []
    table = []
    title_done = False

    def flush_para():
        nonlocal buf
        if not buf:
            return
        story.append(Paragraph(xml(" ".join(buf)), st["body"]))
        buf = []

    def flush_table():
        nonlocal table
        if not table:
            return
        width = 7.1 * inch
        cols = len(table[0])
        long = any(len(cell) > 40 for row in table for cell in row)
        if long and cols == 4:
            widths = [1.15 * inch, 1.95 * inch, 2.0 * inch, 2.0 * inch]
        else:
            widths = [width / cols] * cols
        data = []
        for rindex, row in enumerate(table):
            style = st["th"] if rindex == 0 else st["td"]
            data.append([Paragraph(xml(cell) if cell else "", style) for cell in row])
        grid = Table(data, colWidths=widths, hAlign="CENTER")
        grid.setStyle(TableStyle([
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("BACKGROUND", (0, 0), (-1, 0), colors.Color(0.93, 0.93, 0.93)),
            ("GRID", (0, 0), (-1, -1), 0.3, colors.Color(0.6, 0.6, 0.6)),
            ("LEFTPADDING", (0, 0), (-1, -1), 3),
            ("RIGHTPADDING", (0, 0), (-1, -1), 3),
            ("TOPPADDING", (0, 0), (-1, -1), 3),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
        ]))
        story.append(Spacer(1, 4))
        story.append(grid)
        story.append(Spacer(1, 8))
        table = []

    for raw in lines:
        line = raw.strip()
        if line.startswith("|---") or re.match(r"^\|[:\-| ]+\|$", line):
            continue
        if line.startswith("|"):
            flush_para()
            table.append([cell.strip() for cell in line.strip("|").split("|")])
            continue
        flush_table()
        if not line:
            flush_para()
            continue
        if line.startswith("# "):
            flush_para()
            story.append(Paragraph(xml(line[2:]), st["title"]))
            title_done = True
            continue
        if line.startswith("## "):
            flush_para()
            story.append(Paragraph(xml(line[3:]), st["h1"]))
            continue
        if line.startswith("### "):
            flush_para()
            story.append(Paragraph(xml(line[4:]), st["h2"]))
            continue
        if not title_done:
            continue
        if len(story) <= 3 and not line.startswith("#"):
            # The first lines under the title are the byline and the date.
            if line.endswith(".") and line[:1].isdigit():
                story.append(Paragraph(xml(line), st["date"]))
                continue
            if "Integrating Project" in line or line.endswith("."):
                kind = st["date"] if line[:1].isdigit() else st["sub"]
                story.append(Paragraph(xml(line), kind))
                continue
        buf.append(line)
    flush_para()
    flush_table()
    return story


def main():
    st = styles()
    def paint(canvas, doc):
        canvas.saveState()
        canvas.setFont("Times", 9)
        canvas.drawString(0.75 * inch, letter[1] - 0.45 * inch, "CSC612M Integrating Project")
        canvas.drawRightString(letter[0] - 0.75 * inch, letter[1] - 0.45 * inch, str(doc.page))
        canvas.setStrokeColor(colors.Color(0.7, 0.7, 0.7))
        canvas.line(0.75 * inch, letter[1] - 0.55 * inch, letter[0] - 0.75 * inch, letter[1] - 0.55 * inch)
        canvas.restoreState()

    doc = SimpleDocTemplate(
        str(OUT),
        pagesize=letter,
        leftMargin=0.75 * inch,
        rightMargin=0.75 * inch,
        topMargin=0.8 * inch,
        bottomMargin=0.7 * inch,
        title="Final report",
        author="Juan Miguel Miranda, Jean Khladyn Stefanie Abarquez, and Kimberly Klaire Gamboa",
    )
    doc.build(parse(st), onFirstPage=paint, onLaterPages=paint)
    print(OUT)


if __name__ == "__main__":
    main()
