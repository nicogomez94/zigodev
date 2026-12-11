#!/usr/bin/env python3
"""Export the app-trabajos catalog as a readable PDF list."""

import re
from datetime import datetime
from html import escape
from pathlib import Path
from zoneinfo import ZoneInfo

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import HRFlowable, KeepTogether, Paragraph, SimpleDocTemplate, Spacer

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "output/pdf/catalogo-trabajos-zigodev.pdf"
APP = ROOT / "app-trabajos/app.js"
PORTFOLIO = ROOT / "js/trabajos.js"
APP_RE = re.compile(r'\{ id: (\d+), name: "([^"]+)", detail: "([^"]+)", category: "([^"]+)", url: "([^"]+)"(?:, hosting: "([^"]+)")? \}')
PORT_RE = re.compile(r"\{\s*id:\s*(\d+),[\s\S]*?description:\s*'([^']*)',")


def projects():
    original = {int(i): description for i, description in PORT_RE.findall(PORTFOLIO.read_text(encoding="utf-8"))}
    rows = []
    for i, name, detail, category, url, hosting in APP_RE.findall(APP.read_text(encoding="utf-8")):
        description = original.get(int(i), "")
        if len(description) < len(detail):
            description = detail
        rows.append(dict(name=name, description=description, category=category, url=url, hosting=hosting))
    return rows


def build():
    rows = projects()
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    doc = SimpleDocTemplate(str(OUTPUT), pagesize=A4, rightMargin=19*mm, leftMargin=19*mm,
                            topMargin=19*mm, bottomMargin=18*mm, title="Catálogo de trabajos — ZigoDev")
    styles = getSampleStyleSheet()
    styles.add(ParagraphStyle(name="CatalogTitle", fontName="Helvetica-Bold", fontSize=22, leading=26,
                              textColor=colors.HexColor("#19221b"), spaceAfter=9))
    styles.add(ParagraphStyle(name="CatalogIntro", fontName="Helvetica", fontSize=9, leading=13,
                              textColor=colors.HexColor("#435047"), spaceAfter=15))
    styles.add(ParagraphStyle(name="GroupTitle", fontName="Helvetica-Bold", fontSize=13, leading=17,
                              textColor=colors.HexColor("#244e59"), spaceBefore=13, spaceAfter=8))
    styles.add(ParagraphStyle(name="ItemTitle", fontName="Helvetica-Bold", fontSize=10, leading=13,
                              textColor=colors.HexColor("#17211a"), spaceAfter=3))
    styles.add(ParagraphStyle(name="ItemBody", fontName="Helvetica", fontSize=9, leading=13,
                              textColor=colors.HexColor("#303b34"), spaceAfter=4))
    styles.add(ParagraphStyle(name="ItemLink", fontName="Helvetica", fontSize=8, leading=11,
                              textColor=colors.HexColor("#246d84"), spaceAfter=5, wordWrap="CJK"))
    story = [Paragraph("Catálogo de trabajos", styles["CatalogTitle"]),
             Paragraph(f"ZigoDev · {datetime.now(ZoneInfo('America/Argentina/Buenos_Aires')).strftime('%d/%m/%Y')} · {len(rows)} sitios y aplicaciones. "
                       "Incluye los enlaces de la app de trabajos; los proyectos alojados solo en Render están identificados por separado.",
                       styles["CatalogIntro"]), HRFlowable(width="100%", color=colors.HexColor("#d5ddd6"))]
    for heading, filtered in [("Con dominio propio o enlace existente", [r for r in rows if r["hosting"] != "render"]),
                              ("Render · sin dominio propio", [r for r in rows if r["hosting"] == "render"])]:
        story.append(Paragraph(f"{heading} ({len(filtered)})", styles["GroupTitle"]))
        for index, row in enumerate(filtered, 1):
            title = f"{index}. {escape(row['name'])} <font color='#738075'>· {escape(row['category'])}</font>"
            story.append(KeepTogether([
                Paragraph(title, styles["ItemTitle"]),
                Paragraph(escape(row["description"]), styles["ItemBody"]),
                Paragraph(f'<link href="{escape(row["url"], quote=True)}">{escape(row["url"])}</link>', styles["ItemLink"]),
                Spacer(1, 1*mm),
            ]))

    def footer(canvas, pdf):
        canvas.saveState()
        canvas.setFont("Helvetica", 8)
        canvas.setFillColor(colors.HexColor("#79847c"))
        canvas.drawString(19*mm, 11*mm, "ZigoDev · Catálogo de trabajos")
        canvas.drawRightString(A4[0]-19*mm, 11*mm, f"Página {pdf.page}")
        canvas.restoreState()

    doc.build(story, onFirstPage=footer, onLaterPages=footer)
    print(f"{len(rows)} proyectos exportados a {OUTPUT}")


if __name__ == "__main__":
    build()
