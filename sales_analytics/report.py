"""PDF report generation with ReportLab."""

from __future__ import annotations

from datetime import date
from pathlib import Path

import pandas as pd
from PIL import Image as PILImage
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.platypus import (
    Image,
    KeepTogether,
    ListFlowable,
    ListItem,
    PageBreak,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

from .analysis import KPIs, breakdown

INDIGO = colors.HexColor("#4F46E5")
LIGHT = colors.HexColor("#EEF2FF")


def _scaled_image(path: Path, max_width: float) -> Image:
    with PILImage.open(path) as im:
        w, h = im.size
    return Image(str(path), width=max_width, height=max_width * h / w)


def _table(rows: list[list[str]], col_widths: list[float]) -> Table:
    t = Table(rows, colWidths=col_widths, hAlign="LEFT")
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), INDIGO),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, LIGHT]),
        ("GRID", (0, 0), (-1, -1), 0.25, colors.HexColor("#CBD5E1")),
        ("ALIGN", (1, 0), (-1, -1), "RIGHT"),
        ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
    ]))  # fmt: skip
    return t


def generate_report(
    df: pd.DataFrame, kpis: KPIs, insights: list[str], charts: list[Path], output_file: str | Path
) -> Path:
    output_file = Path(output_file)
    output_file.parent.mkdir(parents=True, exist_ok=True)

    styles = getSampleStyleSheet()
    subtitle = ParagraphStyle("subtitle", parent=styles["Normal"], textColor=colors.HexColor("#64748B"))
    doc = SimpleDocTemplate(
        str(output_file),
        pagesize=A4,
        leftMargin=2 * cm,
        rightMargin=2 * cm,
        topMargin=1.8 * cm,
        bottomMargin=1.8 * cm,
        title="Sales Performance Report",
    )
    width = A4[0] - 4 * cm

    period = f"{df['Order Date'].min():%b %Y} – {df['Order Date'].max():%b %Y}"
    story = [
        Paragraph("Sales Performance Report", styles["Title"]),
        Paragraph(f"Period: {period} · {len(df):,} order lines · generated {date.today():%d %b %Y}", subtitle),
        Spacer(1, 16),
        Paragraph("Key Performance Indicators", styles["Heading2"]),
        _table([["Metric", "Value"], *[[k, v] for k, v in kpis.as_display().items()]], [width * 0.6, width * 0.4]),
        Spacer(1, 16),
        Paragraph("Key Insights", styles["Heading2"]),
        ListFlowable(
            [ListItem(Paragraph(text, styles["Normal"]), leftIndent=12) for text in insights],
            bulletType="bullet",
            start="•",
        ),
        Spacer(1, 16),
    ]

    cat = breakdown(df, "Category")
    rows = [["Category", "Sales", "Profit", "Margin", "Share"]] + [
        [name, f"${r.Sales:,.0f}", f"${r.Profit:,.0f}", f"{r.Margin:.1%}", f"{r.Share:.1%}"]
        for name, r in cat.iterrows()
    ]
    story += [Paragraph("Category Summary", styles["Heading2"]), _table(rows, [width * 0.3] + [width * 0.175] * 4)]

    story.append(PageBreak())
    story.append(Paragraph("Visual Analysis", styles["Heading2"]))
    for chart in charts:
        story.append(KeepTogether([_scaled_image(chart, width), Spacer(1, 14)]))

    doc.build(story)
    return output_file
