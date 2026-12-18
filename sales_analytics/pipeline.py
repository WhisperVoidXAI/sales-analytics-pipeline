"""End-to-end pipeline: load → clean → analyse → charts → PDF + CSV exports."""

from __future__ import annotations

import json
import logging
from dataclasses import dataclass
from pathlib import Path

from . import analysis, charts
from .data import clean_data, load_data
from .report import generate_report

logger = logging.getLogger(__name__)


@dataclass
class PipelineResult:
    kpis: analysis.KPIs
    insights: list[str]
    charts: list[Path]
    report: Path
    tables_dir: Path


def run_pipeline(data_path: str | Path, output_dir: str | Path) -> PipelineResult:
    output_dir = Path(output_dir)
    tables_dir = output_dir / "tables"
    tables_dir.mkdir(parents=True, exist_ok=True)

    df = clean_data(load_data(data_path))

    kpis = analysis.calculate_kpis(df)
    insights = analysis.generate_insights(df)
    logger.info("KPIs: %s", kpis.as_display())

    for name, by in [("by_category", "Category"), ("by_subcategory", "Sub-Category"),
                     ("by_region", "Region"), ("by_segment", "Segment")]:  # fmt: skip
        analysis.breakdown(df, by).round(4).to_csv(tables_dir / f"{name}.csv")
    analysis.top_products(df, 20).round(4).to_csv(tables_dir / "top_products.csv")
    analysis.monthly_trend(df).round(2).to_csv(tables_dir / "monthly_trend.csv")
    analysis.discount_impact(df).round(4).to_csv(tables_dir / "discount_impact.csv")
    (output_dir / "kpis.json").write_text(json.dumps(kpis.to_dict(), indent=2), encoding="utf-8")

    chart_paths = charts.save_all(df, output_dir / "charts")
    report = generate_report(df, kpis, insights, chart_paths, output_dir / "report" / "sales_report.pdf")
    logger.info("Report written to %s", report)

    return PipelineResult(kpis, insights, chart_paths, report, tables_dir)
