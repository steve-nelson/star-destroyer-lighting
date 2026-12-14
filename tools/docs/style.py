"""ReportLab styles matching the original build pack (measured from the PDFs),
for the pages that are regenerated rather than edited in place."""
import io
from reportlab import rl_config
from reportlab.lib.pagesizes import A4

rl_config.invariant = 1       # no timestamps or random IDs, so a rebuild with no changes gives identical files
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import (BaseDocTemplate, PageTemplate, Frame, Paragraph, Table, TableStyle,
                                Spacer, Preformatted, KeepTogether)

M = 42.52                     # 15 mm margins all round
NAVY = colors.Color(0x1a / 255, 0x1a / 255, 0x4d / 255)
GREY_TXT = colors.Color(0x59 / 255, 0x59 / 255, 0x59 / 255)
HEAD_BG = colors.Color(0.88, 0.88, 0.93)
GRID = colors.Color(0.502, 0.502, 0.502)

TITLE = ParagraphStyle("title", fontName="Helvetica-Bold", fontSize=26, leading=31, alignment=1, spaceAfter=4)
SUB = ParagraphStyle("sub", fontName="Helvetica-Bold", fontSize=19, leading=23, textColor=NAVY, spaceAfter=10)
H1 = ParagraphStyle("h1", fontName="Helvetica-Bold", fontSize=19, leading=23, textColor=NAVY, spaceAfter=4)
H2 = ParagraphStyle("h2", fontName="Helvetica-Bold", fontSize=13, leading=16, spaceBefore=8, spaceAfter=5)
BODY = ParagraphStyle("body", fontName="Helvetica", fontSize=10.5, leading=14.5, spaceAfter=4)
SMALL = ParagraphStyle("small", fontName="Helvetica", fontSize=9, leading=12, spaceBefore=3, spaceAfter=3)
CELL = ParagraphStyle("cell", fontName="Helvetica", fontSize=9, leading=12)
CODE = ParagraphStyle("code", fontName="Courier", fontSize=7.4, leading=9)
CODE9 = ParagraphStyle("code9", fontName="Courier", fontSize=9, leading=11.5, leftIndent=6, spaceBefore=2, spaceAfter=6)


def P(text, style=BODY):
    return Paragraph(text, style)


def table(rows, widths):
    """Header row + body rows, styled like the originals (9 pt, lavender header, grey grid)."""
    data = [[Paragraph(str(c), CELL) for c in r] for r in rows]
    t = Table(data, colWidths=widths, repeatRows=1)
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), HEAD_BG),
        ("GRID", (0, 0), (-1, -1), 0.5, GRID),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 6), ("RIGHTPADDING", (0, 0), (-1, -1), 6),
        ("TOPPADDING", (0, 0), (-1, -1), 3), ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
    ]))
    return t


def checks(items):
    """'[   ]' tick-box steps, as in the build guide."""
    rows = [[Paragraph("<b>[&nbsp;&nbsp;&nbsp;]</b>", ParagraphStyle("cb", fontName="Helvetica-Bold", fontSize=10, leading=14.5)),
             Paragraph(i, BODY)] for i in items]
    t = Table(rows, colWidths=[40, A4[0] - 2 * M - 40])
    t.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"), ("LEFTPADDING", (0, 0), (-1, -1), 0),
                           ("RIGHTPADDING", (0, 0), (-1, -1), 0), ("TOPPADDING", (0, 0), (-1, -1), 0),
                           ("BOTTOMPADDING", (0, 0), (-1, -1), 3), ("LEFTPADDING", (0, 0), (0, -1), 6)]))
    return t


def code(text):
    """Sketch listing: Courier 7.4 pt, blank lines dropped, long lines wrapped (as the original appendix)."""
    width = int((A4[0] - 2 * M) / (7.4 * 0.6))
    out = []
    for line in text.splitlines():
        if not line.strip():
            continue
        indent = len(line) - len(line.lstrip())
        while len(line) > width:
            cut = line.rfind(" ", indent + 10, width)
            cut = cut if cut > 0 else width
            out.append(line[:cut])
            line = " " * (indent + 4) + line[cut:].lstrip()
        out.append(line)
    return Preformatted("\n".join(out), CODE)


def render(story, footer, first_page=1):
    """Build the story into PDF bytes with the originals' footer: title left, 'Page N' right."""
    buf = io.BytesIO()

    def foot(c, d):
        c.saveState()
        c.setFont("Helvetica", 8)
        c.setFillColor(GREY_TXT)
        y = A4[1] - 819.2
        c.drawString(M, y, footer)
        c.drawRightString(A4[0] - M, y, f"Page {first_page + d.page - 1}")
        c.restoreState()

    doc = BaseDocTemplate(buf, pagesize=A4, leftMargin=M, rightMargin=M, topMargin=M - 4, bottomMargin=M + 10)
    doc.addPageTemplates([PageTemplate(frames=[Frame(M, M + 10, A4[0] - 2 * M, A4[1] - 2 * M - 6, id="f",
                                                     leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)],
                                       onPage=foot)])
    doc.build(story)
    return buf.getvalue()


__all__ = ["P", "table", "checks", "code", "render", "H1", "H2", "SUB", "TITLE", "BODY", "SMALL", "CODE9",
           "Spacer", "KeepTogether", "Preformatted", "M", "A4"]
