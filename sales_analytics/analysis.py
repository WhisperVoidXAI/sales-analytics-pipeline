"""KPIs, breakdowns and automatically generated business insights."""

from __future__ import annotations

import calendar
from dataclasses import asdict, dataclass

import pandas as pd


@dataclass(frozen=True)
class KPIs:
    total_sales: float
    total_profit: float
    profit_margin: float
    total_orders: int
    total_customers: int
    avg_order_value: float
    avg_discount: float
    avg_shipping_days: float
    yoy_sales_growth: float | None  # last full year vs previous year

    def as_display(self) -> dict[str, str]:
        growth = "n/a" if self.yoy_sales_growth is None else f"{self.yoy_sales_growth:+.1%}"
        return {
            "Total Sales": f"${self.total_sales:,.0f}",
            "Total Profit": f"${self.total_profit:,.0f}",
            "Profit Margin": f"{self.profit_margin:.1%}",
            "Orders": f"{self.total_orders:,}",
            "Customers": f"{self.total_customers:,}",
            "Average Order Value": f"${self.avg_order_value:,.2f}",
            "Average Discount": f"{self.avg_discount:.1%}",
            "Average Shipping Time": f"{self.avg_shipping_days:.1f} days",
            "YoY Sales Growth": growth,
        }

    def to_dict(self) -> dict:
        return asdict(self)


def _safe_div(a: float, b: float) -> float:
    return float(a) / float(b) if b else 0.0


def calculate_kpis(df: pd.DataFrame) -> KPIs:
    sales, profit = df["Sales"].sum(), df["Profit"].sum()
    orders = df["Order ID"].nunique()

    yearly = df.groupby("Year")["Sales"].sum().sort_index()
    growth = None
    if len(yearly) >= 2 and yearly.iloc[-2]:
        growth = float(yearly.iloc[-1] / yearly.iloc[-2] - 1)

    return KPIs(
        total_sales=round(float(sales), 2),
        total_profit=round(float(profit), 2),
        profit_margin=_safe_div(profit, sales),
        total_orders=int(orders),
        total_customers=int(df["Customer ID"].nunique()),
        avg_order_value=round(_safe_div(sales, orders), 2),
        avg_discount=float(df["Discount"].mean()) if len(df) else 0.0,
        avg_shipping_days=float(df["Shipping Days"].mean()) if len(df) else 0.0,
        yoy_sales_growth=growth,
    )


def breakdown(df: pd.DataFrame, by: str | list[str]) -> pd.DataFrame:
    """Sales, profit, margin, orders and share of sales per group, sorted by sales."""
    out = df.groupby(by).agg(
        Sales=("Sales", "sum"), Profit=("Profit", "sum"), Orders=("Order ID", "nunique"),
        Quantity=("Quantity", "sum"),
    )  # fmt: skip
    out["Margin"] = out["Profit"] / out["Sales"]
    out["Share"] = out["Sales"] / out["Sales"].sum()
    return out.sort_values("Sales", ascending=False)


def top_products(df: pd.DataFrame, n: int = 10) -> pd.DataFrame:
    return breakdown(df, "Product Name").head(n)


def loss_making(df: pd.DataFrame, by: str = "Sub-Category") -> pd.DataFrame:
    b = breakdown(df, by)
    return b[b["Profit"] < 0].sort_values("Profit")


def monthly_trend(df: pd.DataFrame) -> pd.DataFrame:
    m = df.groupby("Month").agg(Sales=("Sales", "sum"), Profit=("Profit", "sum")).sort_index()
    m["Sales 3M Avg"] = m["Sales"].rolling(3, min_periods=1).mean()
    return m


DISCOUNT_BINS = [-0.001, 0.0, 0.1, 0.2, 0.3, 0.5, 1.0]
DISCOUNT_LABELS = ["0%", "1–10%", "11–20%", "21–30%", "31–50%", ">50%"]


def discount_impact(df: pd.DataFrame) -> pd.DataFrame:
    bands = pd.cut(df["Discount"], bins=DISCOUNT_BINS, labels=DISCOUNT_LABELS)
    out = df.groupby(bands, observed=True).agg(
        Sales=("Sales", "sum"), Profit=("Profit", "sum"), Lines=("Sales", "size")
    )
    out["Margin"] = out["Profit"] / out["Sales"]
    out.index.name = "Discount Band"
    return out


def generate_insights(df: pd.DataFrame) -> list[str]:
    """Plain-language findings for the report and dashboard."""
    insights: list[str] = []
    k = calculate_kpis(df)
    if df.empty:
        return insights

    cat = breakdown(df, "Category")
    insights.append(
        f"{cat.index[0]} is the largest category with {cat['Share'].iloc[0]:.0%} of sales; "
        f"{cat['Margin'].idxmax()} has the best margin ({cat['Margin'].max():.1%})."
    )

    region = breakdown(df, "Region")
    insights.append(
        f"The {region.index[0]} region leads sales (${region['Sales'].iloc[0]:,.0f}), while "
        f"{region['Margin'].idxmin()} has the weakest margin ({region['Margin'].min():.1%})."
    )

    losses = loss_making(df)
    if not losses.empty:
        names = ", ".join(losses.index[:3])
        insights.append(
            f"Loss-making sub-categories: {names} (combined loss ${-losses['Profit'].sum():,.0f}). "
            "Review pricing and discounts for these lines."
        )

    disc = discount_impact(df)
    negative = disc[disc["Margin"] < 0]
    if not negative.empty:
        insights.append(
            f"Every discount band from {negative.index[0]} upward loses money (margin "
            f"{negative['Margin'].iloc[0]:.1%} down to {negative['Margin'].iloc[-1]:.1%}); "
            "capping discounts at 20% would protect profit."
        )

    if k.yoy_sales_growth is not None:
        direction = "grew" if k.yoy_sales_growth >= 0 else "declined"
        insights.append(f"Sales {direction} {abs(k.yoy_sales_growth):.1%} in the latest year versus the year before.")

    month = monthly_trend(df)["Sales"]
    best = month.groupby(month.index.month).mean()
    insights.append(
        f"Seasonality: {calendar.month_name[int(best.idxmax())]} is the strongest month on average, "
        f"{calendar.month_name[int(best.idxmin())]} the weakest."
    )
    return insights
