import json

import pandas as pd
import pytest

from sales_analytics import analysis
from sales_analytics.__main__ import main
from sales_analytics.charts import _money
from sales_analytics.data import DataValidationError, clean_data, load_data
from sales_analytics.pipeline import run_pipeline


def test_load_rejects_missing_columns(raw_df, tmp_path):
    path = tmp_path / "bad.csv"
    raw_df.drop(columns=["Profit"]).to_csv(path, index=False)
    with pytest.raises(DataValidationError, match="Profit"):
        load_data(path)


def test_load_missing_file(tmp_path):
    with pytest.raises(FileNotFoundError):
        load_data(tmp_path / "nope.csv")


def test_clean_removes_duplicates_and_invalid_rows(raw_df):
    dirty = pd.concat([raw_df, raw_df.head(3)])
    dirty.loc[0, "Sales"] = -5
    dirty.loc[1, "Order Date"] = "not a date"
    clean = clean_data(dirty)
    assert len(clean) == len(raw_df) - 2
    assert {"Year", "Month", "Shipping Days", "Profit Margin"} <= set(clean.columns)
    assert (clean["Shipping Days"] == 4).all()
    assert clean["Postal Code"].iloc[0] == "12345"


def test_kpis(raw_df):
    df = clean_data(raw_df)
    k = analysis.calculate_kpis(df)
    assert k.total_sales == pytest.approx(raw_df["Sales"].sum(), rel=1e-6)
    assert k.total_orders == raw_df["Order ID"].nunique()
    assert k.avg_order_value == pytest.approx(k.total_sales / k.total_orders, rel=1e-3)
    assert k.yoy_sales_growth is not None
    assert set(k.as_display()) >= {"Total Sales", "Profit Margin", "YoY Sales Growth"}


def test_breakdown_shares_sum_to_one(raw_df):
    b = analysis.breakdown(clean_data(raw_df), "Region")
    assert b["Share"].sum() == pytest.approx(1.0)
    assert list(b["Sales"]) == sorted(b["Sales"], reverse=True)


def test_discount_impact_detects_losses(raw_df):
    d = analysis.discount_impact(clean_data(raw_df))
    assert d.loc["31–50%", "Margin"] < 0 < d.loc["0%", "Margin"]


def test_insights_mention_discounts(raw_df):
    text = " ".join(analysis.generate_insights(clean_data(raw_df)))
    assert "discount" in text.lower()


def test_money_formatter():
    assert _money(-20000) == "-$20K"
    assert _money(500) == "$500"


def test_pipeline_end_to_end(csv_path, tmp_path):
    out = tmp_path / "out"
    result = run_pipeline(csv_path, out)
    assert result.report.exists() and result.report.stat().st_size > 10_000
    assert len(result.charts) == 6 and all(p.exists() for p in result.charts)
    assert (out / "tables" / "by_category.csv").exists()
    assert json.loads((out / "kpis.json").read_text())["total_orders"] == 120


def test_cli(csv_path, tmp_path):
    assert main(["--data", str(csv_path), "--output", str(tmp_path / "o"), "-q"]) == 0
    assert main(["--data", str(tmp_path / "missing.csv"), "--output", str(tmp_path / "o"), "-q"]) == 1
