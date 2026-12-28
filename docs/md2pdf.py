"""Tiny Markdown -> PDF converter (headings, paragraphs, bullets, tables, code) using reportlab."""
import re, sys
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Preformatted

ss = getSampleStyleSheet()
S = {
    "h1": ParagraphStyle("h1", parent=ss["Heading1"], fontSize=16, textColor=colors.HexColor("#0B1F3A"), spaceAfter=6),
    "h2": ParagraphStyle("h2", parent=ss["Heading2"], fontSize=12.5, textColor=colors.HexColor("#2160FF"), spaceBefore=8, spaceAfter=4),
    "h3": ParagraphStyle("h3", parent=ss["Heading3"], fontSize=11, spaceBefore=6, spaceAfter=2),
    "p": ParagraphStyle("p", parent=ss["BodyText"], fontSize=9.6, leading=12.6),
    "li": ParagraphStyle("li", parent=ss["BodyText"], fontSize=9.6, leading=12.6, leftIndent=12, bulletIndent=3),
    "td": ParagraphStyle("td", parent=ss["BodyText"], fontSize=8.3, leading=10.2),
    "code": ParagraphStyle("code", parent=ss["Code"], fontSize=8, leading=10, backColor=colors.HexColor("#F3F5FA")),
}


def inline(t):
    t = t.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    t = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", t)
    t = re.sub(r"(?<!\*)\*(?!\s)(.+?)(?<!\s)\*(?!\*)", r"<i>\1</i>", t)
    t = re.sub(r"`(.+?)`", r"<font face='Courier'>\1</font>", t)
    return t


def convert(src, dst):
    lines = open(src, encoding="utf-8").read().splitlines()
    out, i = [], 0
    while i < len(lines):
        l = lines[i]
        if l.startswith("```"):
            j = i + 1
            while j < len(lines) and not lines[j].startswith("```"):
                j += 1
            out.append(Preformatted("\n".join(lines[i + 1:j]), S["code"])); i = j + 1; continue
        if l.startswith("|"):
            rows = []
            while i < len(lines) and lines[i].startswith("|"):
                cells = [c.strip() for c in lines[i].strip().strip("|").split("|")]
                if not all(re.fullmatch(r":?-{2,}:?", c) for c in cells):
                    rows.append([Paragraph(inline(c), S["td"]) for c in cells])
                i += 1
            n = len(rows[0]); w = (A4[0] - 30 * mm) / n
            t = Table(rows, colWidths=[w] * n, repeatRows=1)
            t.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#E8EEFF")),
                                   ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#C5CEE0")), ("VALIGN", (0, 0), (-1, -1), "TOP")]))
            out += [t, Spacer(1, 4)]; continue
        if l.startswith("# "): out.append(Paragraph(inline(l[2:]), S["h1"]))
        elif l.startswith("## "): out.append(Paragraph(inline(l[3:]), S["h2"]))
        elif l.startswith("### "): out.append(Paragraph(inline(l[4:]), S["h3"]))
        elif re.match(r"^\s*[-*] ", l): out.append(Paragraph(inline(re.sub(r"^\s*[-*] ", "", l)), S["li"], bulletText="•"))
        elif re.match(r"^\s*\d+\. ", l):
            m = re.match(r"^\s*(\d+)\. (.*)", l); out.append(Paragraph(inline(m.group(2)), S["li"], bulletText=m.group(1) + "."))
        elif l.startswith(">"): out.append(Paragraph("<i>" + inline(l.lstrip("> ")) + "</i>", S["p"]))
        elif l.strip() in ("---", ""): out.append(Spacer(1, 4))
        else: out.append(Paragraph(inline(l), S["p"]))
        i += 1
    SimpleDocTemplate(dst, pagesize=A4, leftMargin=15 * mm, rightMargin=15 * mm, topMargin=13 * mm, bottomMargin=13 * mm,
                      title="Sulipsa Das - Reducate.ai AI & Data Science assignment").build(out)


if __name__ == "__main__":
    convert(sys.argv[1], sys.argv[2])
