"""Render qomex2027_short_paper.md as a two-column draft PDF."""

import re
from pathlib import Path

from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib import colors
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    BaseDocTemplate,
    Frame,
    PageTemplate,
    NextPageTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    KeepTogether,
)

pdfmetrics.registerFont(TTFont("Times", r"C:\Windows\Fonts\times.ttf"))
pdfmetrics.registerFont(TTFont("Times-Bold", r"C:\Windows\Fonts\timesbd.ttf"))
pdfmetrics.registerFont(TTFont("Times-Italic", r"C:\Windows\Fonts\timesi.ttf"))
pdfmetrics.registerFont(TTFont("Times-BoldItalic", r"C:\Windows\Fonts\timesbi.ttf"))

SRC = Path(r"C:\Users\asus\Desktop\New folder\qomex2027_short_paper.md")
OUT = Path(r"C:\Users\asus\Desktop\New folder\qomex2027_short_paper.pdf")

LEFT = 0.7 * inch
RIGHT = 0.7 * inch
BOTTOM = 0.55 * inch
GAP = 0.22 * inch
TEXT_W = letter[0] - LEFT - RIGHT
COL_W = (TEXT_W - GAP) / 2


def styles():
    common = dict(fontName="Times", textColor=colors.black)
    return {
        "title": ParagraphStyle(
            "Title", fontName="Times-Bold", fontSize=14, leading=17,
            alignment=TA_CENTER, spaceAfter=4,
        ),
        "authors": ParagraphStyle(
            "Authors", fontName="Times", fontSize=10, leading=12,
            alignment=TA_CENTER, spaceBefore=2, spaceAfter=1,
        ),
        "venue": ParagraphStyle(
            "Venue", fontName="Times-Italic", fontSize=9, leading=11,
            alignment=TA_CENTER, spaceBefore=1, spaceAfter=8,
        ),
        "abs": ParagraphStyle(
            "Abs", fontName="Times", fontSize=9, leading=11,
            alignment=TA_JUSTIFY, spaceAfter=4,
        ),
        "index": ParagraphStyle(
            "Index", fontName="Times", fontSize=9, leading=11,
            alignment=TA_JUSTIFY, spaceAfter=2,
        ),
        "sec": ParagraphStyle(
            "Sec", fontName="Times-Bold", fontSize=10, leading=12,
            alignment=TA_CENTER, spaceBefore=8, spaceAfter=3,
        ),
        "sub": ParagraphStyle(
            "Sub", fontName="Times-Italic", fontSize=10, leading=12,
            alignment=TA_LEFT, spaceBefore=6, spaceAfter=2,
        ),
        "body": ParagraphStyle(
            "Body", **common, fontSize=9, leading=11, alignment=TA_JUSTIFY,
            firstLineIndent=9, spaceAfter=2,
        ),
        "first": ParagraphStyle(
            "First", **common, fontSize=9, leading=11, alignment=TA_JUSTIFY,
            firstLineIndent=0, spaceAfter=2,
        ),
        "bullet": ParagraphStyle(
            "Bullet", **common, fontSize=9, leading=11, alignment=TA_JUSTIFY,
            leftIndent=12, firstLineIndent=-10, spaceAfter=1,
        ),
        "hyp": ParagraphStyle(
            "Hyp", **common, fontSize=9, leading=11, alignment=TA_JUSTIFY,
            leftIndent=10, firstLineIndent=-10, spaceAfter=2,
        ),
        "cap": ParagraphStyle(
            "Cap", fontName="Times", fontSize=8, leading=10,
            alignment=TA_JUSTIFY, spaceBefore=3, spaceAfter=2,
        ),
        "note": ParagraphStyle(
            "Note", fontName="Times", fontSize=8, leading=10,
            alignment=TA_JUSTIFY, spaceBefore=1, spaceAfter=4,
        ),
        "th": ParagraphStyle(
            "TH", fontName="Times-Bold", fontSize=7, leading=8.5,
            alignment=TA_CENTER,
        ),
        "td": ParagraphStyle(
            "TD", fontName="Times", fontSize=7, leading=8.5,
            alignment=TA_CENTER,
        ),
        "ref": ParagraphStyle(
            "Ref", fontName="Times", fontSize=8, leading=10,
            alignment=TA_JUSTIFY, leftIndent=12, firstLineIndent=-12, spaceAfter=2,
        ),
    }


def xml(text):
    text = text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    text = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", text)
    return text


def parse(st):
    lines = SRC.read_text(encoding="utf-8").splitlines()
    title = ""
    abstract = []
    mode = "body"
    blocks = []
    buf = []
    table = []

    def flush_para():
        nonlocal buf
        if not buf:
            return
        text = " ".join(buf).strip()
        buf = []
        if not text:
            return
        if mode == "abstract":
            abstract.append(text)
            return
        if mode == "refs":
            blocks.append(Paragraph(xml(text), st["ref"]))
            return
        if text.startswith("H1.") or text.startswith("H2.") or text.startswith("H3."):
            blocks.append(Paragraph(xml(text), st["hyp"]))
            return
        if text.startswith("Table ") or text.startswith("<b>Table"):
            blocks.append(Paragraph(xml(text), st["cap"]))
            return
        style = st["first"] if not blocks or getattr(blocks[-1], "style", None) in (st["sec"], st["sub"], st["cap"]) else st["body"]
        # The note under the table is short and follows a table.
        if text.startswith("Sizes are means"):
            blocks.append(Paragraph(xml(text), st["note"]))
            return
        blocks.append(Paragraph(xml(text), style))

    def flush_table():
        nonlocal table
        if not table:
            return
        headers = table[0]
        rows = table[1:]
        table = []
        weights = [1.15, 0.45, 0.85, 1.15, 0.95, 0.9]
        scale = COL_W / sum(weights)
        widths = [w * scale for w in weights]
        data = [[Paragraph(xml(h), st["th"]) for h in headers]]
        for row in rows:
            data.append([Paragraph(xml(c), st["td"]) for c in row])
        grid = Table(data, colWidths=widths, hAlign="CENTER")
        grid.setStyle(TableStyle([
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ("LEFTPADDING", (0, 0), (-1, -1), 1),
            ("RIGHTPADDING", (0, 0), (-1, -1), 1),
            ("TOPPADDING", (0, 0), (-1, -1), 2),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 2),
            ("LINEABOVE", (0, 0), (-1, 0), 0.6, colors.black),
            ("LINEBELOW", (0, 0), (-1, 0), 0.3, colors.black),
            ("LINEBELOW", (0, -1), (-1, -1), 0.6, colors.black),
            ("ALIGN", (0, 0), (-1, -1), "CENTER"),
        ]))
        blocks.append(Spacer(1, 3))
        blocks.append(grid)
        blocks.append(Spacer(1, 2))

    for raw in lines:
        line = raw.strip()
        if line.startswith("|---") or re.match(r"^\|[:\-| ]+\|$", line):
            continue
        if line.startswith("|"):
            flush_para()
            cells = [c.strip() for c in line.strip("|").split("|")]
            table.append(cells)
            continue
        flush_table()
        if not line:
            flush_para()
            continue
        if line.startswith("# "):
            flush_para()
            title = line[2:].strip()
            continue
        if line.startswith("## "):
            flush_para()
            name = line[3:].strip()
            if name == "Abstract":
                mode = "abstract"
                continue
            if name == "References":
                mode = "refs"
                blocks.append(Paragraph("REFERENCES", st["sec"]))
                continue
            mode = "body"
            blocks.append(Paragraph(name.upper(), st["sec"]))
            continue
        if line.startswith("### "):
            flush_para()
            mode = "body"
            blocks.append(Paragraph(line[4:].strip(), st["sub"]))
            continue
        if line.startswith("- "):
            flush_para()
            blocks.append(Paragraph("- " + xml(line[2:].strip()), st["bullet"]))
            continue
        buf.append(line)
    flush_para()
    flush_table()
    joined = []
    index = 0
    while index < len(blocks):
        item = blocks[index]
        if isinstance(item, Table):
            group = []
            if joined and isinstance(joined[-1], Spacer):
                group.insert(0, joined.pop())
            if joined and isinstance(joined[-1], Paragraph) and joined[-1].style == st["cap"]:
                group.insert(0, joined.pop())
            group.append(item)
            index += 1
            while index < len(blocks) and isinstance(blocks[index], Spacer):
                group.append(blocks[index])
                index += 1
            if index < len(blocks) and isinstance(blocks[index], Paragraph):
                if blocks[index].getPlainText().startswith("Sizes are means"):
                    group.append(blocks[index])
                    index += 1
            joined.append(KeepTogether(group))
            continue
        joined.append(item)
        index += 1
    return title, " ".join(abstract), joined


def draw_flowables(canvas, flowables, x, y_top, width):
    y = y_top
    for flowable in flowables:
        _, height = flowable.wrap(width, 4000)
        y -= height
        flowable.drawOn(canvas, x, y)
    return y


def main():
    st = styles()
    title, abstract, body = parse(st)
    header = [
        Paragraph(title, st["title"]),
        Paragraph(
            "Juan Miguel Miranda, Jean Khladyn Stefanie Abarquez, and Kimberly Klaire Gamboa",
            st["authors"],
        ),
        Paragraph("Draft for QoMEX 2027, Shanghai, 6-9 July 2027", st["venue"]),
        Paragraph("<b>Abstract.</b> " + xml(abstract), st["abs"]),
        Paragraph(
            "<b>Index terms.</b> screen content, constant rate factor, VMAF, sampling, zoned compression.",
            st["index"],
        ),
    ]
    title_h = 0
    for flowable in header:
        _, height = flowable.wrap(TEXT_W, 4000)
        title_h += height

    top_gap = 0.48 * inch
    first_h = letter[1] - top_gap - title_h - 0.06 * inch - BOTTOM
    later_top = 0.5 * inch
    later_h = letter[1] - later_top - BOTTOM

    def frames(height):
        return [
            Frame(LEFT, BOTTOM, COL_W, height, id="l", showBoundary=0),
            Frame(LEFT + COL_W + GAP, BOTTOM, COL_W, height, id="r", showBoundary=0),
        ]

    pages = []

    def on_first(canvas, doc):
        canvas.saveState()
        draw_flowables(canvas, header, LEFT, letter[1] - top_gap, TEXT_W)
        canvas.setFont("Times", 8)
        canvas.drawCentredString(letter[0] / 2, 0.32 * inch, str(doc.page))
        pages.append(doc.page)
        canvas.restoreState()

    def on_later(canvas, doc):
        canvas.saveState()
        canvas.setFont("Times-Italic", 8)
        canvas.drawString(LEFT, letter[1] - 0.34 * inch, "A Twenty-Frame Screen Page Between Eight Samples")
        canvas.setFont("Times", 8)
        canvas.drawRightString(letter[0] - RIGHT, letter[1] - 0.34 * inch, str(doc.page))
        pages.append(doc.page)
        canvas.restoreState()

    doc = BaseDocTemplate(
        str(OUT),
        pagesize=letter,
        title=title,
        author="Juan Miguel Miranda, Jean Khladyn Stefanie Abarquez, and Kimberly Klaire Gamboa",
    )
    doc.addPageTemplates([
        PageTemplate(id="First", frames=frames(first_h), onPage=on_first),
        PageTemplate(id="Later", frames=frames(later_h), onPage=on_later),
    ])
    story = [NextPageTemplate("Later"), *body]
    doc.build(story)
    print(OUT)
    print("pages", max(pages) if pages else 0)


if __name__ == "__main__":
    main()
