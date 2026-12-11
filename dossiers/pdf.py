"""Checklist PDF. build_pdf() takes plain data so it can be tested without Django."""
import io
import textwrap
from pathlib import Path
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import Image, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

try:  # optional at import time; needed for correct Arabic shaping
    import arabic_reshaper
except ImportError:  # pragma: no cover
    arabic_reshaper = None
try:
    from bidi.algorithm import get_display
except ImportError:  # pragma: no cover
    try:
        from bidi import get_display
    except ImportError:
        get_display = None

FONT_DIR = Path(__file__).resolve().parent.parent / "fonts"
_fonts_ready = False


def _register_fonts():
    global _fonts_ready
    if _fonts_ready:
        return
    pdfmetrics.registerFont(TTFont("DZ", str(FONT_DIR / "DejaVuSans.ttf")))
    pdfmetrics.registerFont(TTFont("DZ-Bold", str(FONT_DIR / "DejaVuSans-Bold.ttf")))
    pdfmetrics.registerFontFamily("DZ", normal="DZ", bold="DZ-Bold", italic="DZ", boldItalic="DZ-Bold")
    _fonts_ready = True


def shape(text, rtl):
    text = str(text or "")
    if rtl and arabic_reshaper and get_display:
        return get_display(arabic_reshaper.reshape(text))
    return text


def rich(text, rtl, chars):
    """Wrap first, then shape each line, so right-to-left wrapping stays correct."""
    lines = []
    for raw in str(text or "").splitlines() or [""]:
        lines.extend(textwrap.wrap(raw, width=max(chars, 8)) or [""])
    return "<br/>".join(escape(shape(line, rtl)) for line in lines)


def build_pdf(data, lang="ar", qr_url=None):
    """data keys: heading, title, subtitle, progress_text, headers, items, offices,
    sources, disclaimer, labels. Returns PDF bytes."""
    _register_fonts()
    rtl = lang == "ar"
    align = TA_RIGHT if rtl else TA_LEFT
    base = ParagraphStyle("base", fontName="DZ", fontSize=10, leading=15, alignment=align)
    small = ParagraphStyle("small", parent=base, fontSize=8.5, leading=12, textColor=colors.HexColor("#555555"))
    h1 = ParagraphStyle("h1", parent=base, fontName="DZ-Bold", fontSize=18, leading=24)
    h2 = ParagraphStyle("h2", parent=base, fontName="DZ-Bold", fontSize=12, leading=18, spaceBefore=10, spaceAfter=4)
    cell = ParagraphStyle("cell", parent=base, fontSize=9.5, leading=13)
    head = ParagraphStyle("head", parent=cell, fontName="DZ-Bold", textColor=colors.white)
    center = ParagraphStyle("center", parent=cell, alignment=TA_CENTER)

    buf = io.BytesIO()
    doc = SimpleDocTemplate(buf, pagesize=A4, leftMargin=16 * mm, rightMargin=16 * mm,
                            topMargin=14 * mm, bottomMargin=14 * mm, title=data.get("title", "DossierDZ"))
    width = A4[0] - 32 * mm
    story = [
        Paragraph(escape(shape("DossierDZ", False)) + " - " + rich(data["heading"], rtl, 60), h1),
        Paragraph(rich(data["title"], rtl, 70), h2),
        Paragraph(rich(data["subtitle"], rtl, 90), small),
        Spacer(1, 3 * mm),
        Paragraph(rich(data["progress_text"], rtl, 80), base),
        Spacer(1, 3 * mm),
    ]

    # checklist table: logical order is [box, document, priority, qty, note]
    col_w = [17 * mm, 56 * mm, 24 * mm, 16 * mm, width - 113 * mm]
    headers = data["headers"]
    rows = [[Paragraph(rich(h, rtl, 12), head) for h in headers]]
    for it in data["items"]:
        rows.append(
            [
                Paragraph("[x]" if it["ready"] else "[ ]", center),
                Paragraph(rich(it["name"], rtl, 30), cell),
                Paragraph(rich(it["priority"], rtl, 11), cell),
                Paragraph(str(it["quantity"]), center),
                Paragraph(rich(it["note"], rtl, 28), cell),
            ]
        )
    if rtl:
        rows = [r[::-1] for r in rows]
        col_w = col_w[::-1]
    table = Table(rows, colWidths=col_w, repeatRows=1)
    table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#0b6e4f")),
                ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#bbbbbb")),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#f4f8f6")]),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("TOPPADDING", (0, 0), (-1, -1), 4),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
            ]
        )
    )
    story.append(table)

    labels = data["labels"]
    if data.get("offices"):
        story.append(Paragraph(rich(labels["offices"], rtl, 60), h2))
        for line in data["offices"]:
            story.append(Paragraph(rich(line, rtl, 90), base))
    if data.get("sources"):
        story.append(Paragraph(rich(labels["sources"], rtl, 60), h2))
        for s in data["sources"]:
            story.append(Paragraph(rich(s["title"], rtl, 90), small))
            story.append(Paragraph(escape(s["url"]), ParagraphStyle("url", parent=small, alignment=TA_LEFT)))
    story.append(Spacer(1, 6 * mm))
    story.append(Paragraph(rich(data["disclaimer"], rtl, 100), small))

    if qr_url:
        try:
            import qrcode

            img = qrcode.make(qr_url)
            qbuf = io.BytesIO()
            img.save(qbuf, format="PNG")
            qbuf.seek(0)
            story.append(Spacer(1, 4 * mm))
            story.append(Image(qbuf, width=26 * mm, height=26 * mm, hAlign="RIGHT" if rtl else "LEFT"))
            story.append(Paragraph(rich(labels["qr"], rtl, 60), small))
            story.append(Paragraph(escape(qr_url), ParagraphStyle("qrurl", parent=small, alignment=TA_LEFT)))
        except ImportError:  # pragma: no cover
            pass

    doc.build(story)
    return buf.getvalue()
