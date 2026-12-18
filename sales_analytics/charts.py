"""Static charts (Matplotlib) used by the PDF report."""

from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # headless: works on servers and CI

import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402
from matplotlib.ticker import FuncFormatter, PercentFormatter  # noqa: E402

from . import analysis  # noqa: E402

PRIMARY, POSITIVE, NEGATIVE, MUTED = "#4F46E5", "#16A34A", "#DC2626", "#94A3B8"


def _money(x: float, _pos=None) -> str:
    sign = "-" if x < 0 else ""
    x = abs(x)
    return f"{sign}${x / 1000:,.0f}K" if x >= 1000 else f"{sign}${x:,.0f}"


money = FuncFormatter(_money)

plt.rcParams.update({
    "figure.dpi": 110, "savefig.dpi": 150, "axes.spines.top": False, "axes.spines.right": False,
    "axes.grid": True, "grid.alpha": 0.25, "axes.titleweight": "bold", "axes.titlesize": 13,
    "font.size": 10,
})  # fmt: skip


def _save(fig, out_dir: Path, name: str) -> Path:
    path = out_dir / f"{name}.png"
    fig.tight_layout()
    fig.savefig(path, bbox_inches="tight")
    plt.close(fig)
    return path


def category_performance(df: pd.DataFrame, out_dir: Path) -> Path:
    b = analysis.breakdown(df, "Category")
    fig, ax = plt.subplots(figsize=(9, 4.8))
    x = range(len(b))
    ax.bar([i - 0.2 for i in x], b["Sales"], width=0.4, label="Sales", color=PRIMARY)
    ax.bar([i + 0.2 for i in x], b["Profit"], width=0.4, label="Profit", color=POSITIVE)
    ax.set_xticks(list(x), b.index)
    ax.yaxis.set_major_formatter(money)
    for i, m in enumerate(b["Margin"]):
        ax.annotate(f"margin {m:.1%}", (i, b["Sales"].iloc[i]), ha="center", va="bottom", fontsize=9)
    ax.set_title("Sales and Profit by Category")
    ax.legend(frameon=False)
    return _save(fig, out_dir, "category_performance")


def monthly_sales(df: pd.DataFrame, out_dir: Path) -> Path:
    m = analysis.monthly_trend(df)
    fig, ax = plt.subplots(figsize=(11, 4.6))
    ax.plot(m.index, m["Sales"], color=MUTED, linewidth=1, label="Monthly sales")
    ax.plot(m.index, m["Sales 3M Avg"], color=PRIMARY, linewidth=2.4, label="3-month average")
    ax.yaxis.set_major_formatter(money)
    ax.set_title("Monthly Sales Trend")
    ax.legend(frameon=False)
    return _save(fig, out_dir, "monthly_sales")


def subcategory_profit(df: pd.DataFrame, out_dir: Path) -> Path:
    b = analysis.breakdown(df, "Sub-Category").sort_values("Profit")
    fig, ax = plt.subplots(figsize=(9, 6.2))
    colors = [NEGATIVE if p < 0 else POSITIVE for p in b["Profit"]]
    ax.barh(b.index, b["Profit"], color=colors)
    ax.axvline(0, color="#334155", linewidth=0.8)
    ax.xaxis.set_major_formatter(money)
    ax.set_title("Profit by Sub-Category (red = losing money)")
    return _save(fig, out_dir, "subcategory_profit")


def top_products(df: pd.DataFrame, out_dir: Path, n: int = 10) -> Path:
    b = analysis.top_products(df, n).iloc[::-1]
    labels = [name if len(name) <= 45 else name[:42] + "…" for name in b.index]
    fig, ax = plt.subplots(figsize=(10, 5.4))
    ax.barh(labels, b["Sales"], color=PRIMARY)
    ax.xaxis.set_major_formatter(money)
    ax.set_title(f"Top {n} Products by Sales")
    return _save(fig, out_dir, "top_products")


def discount_vs_margin(df: pd.DataFrame, out_dir: Path) -> Path:
    d = analysis.discount_impact(df)
    fig, ax = plt.subplots(figsize=(9, 4.6))
    colors = [NEGATIVE if m < 0 else POSITIVE for m in d["Margin"]]
    ax.bar(d.index.astype(str), d["Margin"], color=colors)
    ax.axhline(0, color="#334155", linewidth=0.8)
    ax.yaxis.set_major_formatter(PercentFormatter(1.0))
    ax.set_xlabel("Discount band")
    ax.set_title("Profit Margin by Discount Level")
    return _save(fig, out_dir, "discount_vs_margin")


def region_performance(df: pd.DataFrame, out_dir: Path) -> Path:
    b = analysis.breakdown(df, "Region")
    fig, ax = plt.subplots(figsize=(9, 4.6))
    ax.bar(b.index, b["Sales"], color=PRIMARY)
    ax.yaxis.set_major_formatter(money)
    for i, (s, m) in enumerate(zip(b["Sales"], b["Margin"], strict=True)):
        ax.annotate(f"{m:.1%}", (i, s), ha="center", va="bottom", fontsize=9)
    ax.set_title("Sales by Region (label = profit margin)")
    return _save(fig, out_dir, "region_performance")


ALL_CHARTS = [category_performance, monthly_sales, region_performance, subcategory_profit,
              discount_vs_margin, top_products]  # fmt: skip


def save_all(df: pd.DataFrame, out_dir: str | Path) -> list[Path]:
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    return [chart(df, out_dir) for chart in ALL_CHARTS]
