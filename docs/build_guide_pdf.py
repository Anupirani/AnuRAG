from pathlib import Path
import re

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import (
    HRFlowable,
    KeepTogether,
    Paragraph,
    Preformatted,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)


ROOT = Path(__file__).resolve().parent
SOURCE = ROOT / "AnuRAG_Python_Line_by_Line_Guide.md"
OUTPUT = ROOT / "AnuRAG_Python_Line_by_Line_Guide.pdf"


def inline_markup(text: str) -> str:
    text = text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    text = re.sub(r"`([^`]+)`", r"<font name='Courier'>\1</font>", text)
    text = re.sub(r"\*\*([^*]+)\*\*", r"<b>\1</b>", text)
    return text


def build_story(markdown: str, styles):
    story = []
    lines = markdown.splitlines()
    index = 0
    while index < len(lines):
        line = lines[index]
        if not line.strip():
            story.append(Spacer(1, 2 * mm))
            index += 1
            continue
        if line.startswith("# "):
            story.append(Paragraph(inline_markup(line[2:]), styles["GuideTitle"]))
        elif line.startswith("## "):
            story.append(Paragraph(inline_markup(line[3:]), styles["GuideHeading1"]))
        elif line.startswith("### "):
            story.append(Paragraph(inline_markup(line[4:]), styles["GuideHeading2"]))
        elif line.startswith("| ") and index + 1 < len(lines) and lines[index + 1].startswith("|---"):
            rows = []
            index += 2
            while index < len(lines) and lines[index].startswith("| "):
                cells = [Paragraph(inline_markup(cell.strip()), styles["TableCell"]) for cell in lines[index].strip("|").split("|")]
                rows.append(cells)
                index += 1
            header = [Paragraph(inline_markup(cell.strip()), styles["TableHeader"]) for cell in lines[index - len(rows) - 2].strip("|").split("|")]
            table = Table([header] + rows, colWidths=[48 * mm, 125 * mm], repeatRows=1)
            table.setStyle(TableStyle([
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#17324D")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("GRID", (0, 0), (-1, -1), 0.25, colors.HexColor("#AAB7C4")),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("BACKGROUND", (0, 1), (-1, -1), colors.HexColor("#F4F7FA")),
                ("LEFTPADDING", (0, 0), (-1, -1), 4),
                ("RIGHTPADDING", (0, 0), (-1, -1), 4),
                ("TOPPADDING", (0, 0), (-1, -1), 4),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
            ]))
            story.append(table)
            continue
        elif line.startswith("```"):
            code = []
            index += 1
            while index < len(lines) and not lines[index].startswith("```"):
                code.append(lines[index])
                index += 1
            story.append(Preformatted("\n".join(code), styles["GuideCode"]))
        elif line.startswith("- ") or re.match(r"\d+\. ", line):
            story.append(Paragraph("&#8226; " + inline_markup(re.sub(r"^(-|\d+\.) ", "", line)), styles["GuideBody"]))
        else:
            story.append(Paragraph(inline_markup(line), styles["GuideBody"]))
        index += 1
    return story


def main():
    styles = getSampleStyleSheet()
    styles.add(ParagraphStyle(name="GuideTitle", parent=styles["Title"], alignment=TA_CENTER, textColor=colors.HexColor("#17324D"), spaceAfter=10))
    styles.add(ParagraphStyle(name="GuideHeading1", parent=styles["Heading1"], textColor=colors.HexColor("#17324D"), spaceBefore=12, spaceAfter=6))
    styles.add(ParagraphStyle(name="GuideHeading2", parent=styles["Heading2"], textColor=colors.HexColor("#276678"), spaceBefore=8, spaceAfter=4))
    styles.add(ParagraphStyle(name="GuideBody", parent=styles["BodyText"], fontSize=9, leading=12, spaceAfter=4))
    styles.add(ParagraphStyle(name="TableCell", parent=styles["GuideBody"], fontSize=7.5, leading=9.5, spaceAfter=0))
    styles.add(ParagraphStyle(name="TableHeader", parent=styles["TableCell"], textColor=colors.white, fontName="Helvetica-Bold"))
    styles.add(ParagraphStyle(name="GuideCode", fontName="Courier", fontSize=7.5, leading=9, backColor=colors.HexColor("#F0F3F5"), borderPadding=5, leftIndent=5, rightIndent=5))
    document = SimpleDocTemplate(str(OUTPUT), pagesize=A4, rightMargin=16 * mm, leftMargin=16 * mm, topMargin=15 * mm, bottomMargin=15 * mm)
    document.build(build_story(SOURCE.read_text(encoding="utf-8"), styles))
    print(f"Created {OUTPUT} ({OUTPUT.stat().st_size} bytes)")


if __name__ == "__main__":
    main()