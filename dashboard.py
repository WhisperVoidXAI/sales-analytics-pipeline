"""Interactive dashboard: ``streamlit run dashboard.py``."""

from __future__ import annotations

import pandas as pd
import plotly.express as px
import streamlit as st

from sales_analytics import PROJECT_ROOT, analysis
from sales_analytics.data import clean_data, load_data

st.set_page_config(page_title="Sales Analytics Dashboard", page_icon="📊", layout="wide")


@st.cache_data
def get_data() -> pd.DataFrame:
    return clean_data(load_data(PROJECT_ROOT / "data" / "superstore.csv"))


df_all = get_data()

# ---------------- Sidebar filters ----------------
st.sidebar.title("Filters")
min_d, max_d = df_all["Order Date"].min().date(), df_all["Order Date"].max().date()
date_range = st.sidebar.date_input("Order date", (min_d, max_d), min_value=min_d, max_value=max_d)


def multiselect(label: str, column: str) -> list[str]:
    options = sorted(df_all[column].unique())
    return st.sidebar.multiselect(label, options, default=options)


regions = multiselect("Region", "Region")
segments = multiselect("Segment", "Segment")
categories = multiselect("Category", "Category")

start, end = date_range if isinstance(date_range, tuple) and len(date_range) == 2 else (min_d, max_d)
mask = (
    df_all["Order Date"].dt.date.between(start, end)
    & df_all["Region"].isin(regions)
    & df_all["Segment"].isin(segments)
    & df_all["Category"].isin(categories)
)
df = df_all[mask]

st.title("📊 Sales Analytics Dashboard")
st.caption(f"{len(df):,} of {len(df_all):,} order lines · {start:%d %b %Y} – {end:%d %b %Y}")

if df.empty:
    st.warning("No data for the selected filters.")
    st.stop()

# ---------------- KPIs ----------------
k = analysis.calculate_kpis(df)
c = st.columns(5)
c[0].metric("Sales", f"${k.total_sales:,.0f}", None if k.yoy_sales_growth is None else f"{k.yoy_sales_growth:+.1%} YoY")
c[1].metric("Profit", f"${k.total_profit:,.0f}")
c[2].metric("Margin", f"{k.profit_margin:.1%}")
c[3].metric("Orders", f"{k.total_orders:,}")
c[4].metric("Avg order value", f"${k.avg_order_value:,.0f}")

with st.expander("💡 Key insights", expanded=True):
    for line in analysis.generate_insights(df):
        st.markdown(f"- {line}")

# ---------------- Charts ----------------
trend = analysis.monthly_trend(df).reset_index()
fig = px.line(trend, x="Month", y=["Sales", "Sales 3M Avg"], title="Monthly sales")
fig.update_layout(legend_title_text="", yaxis_tickprefix="$")
st.plotly_chart(fig, width="stretch")

left, right = st.columns(2)
cat = analysis.breakdown(df, "Category").reset_index()
left.plotly_chart(
    px.bar(cat, x="Category", y=["Sales", "Profit"], barmode="group", title="Sales and profit by category"),
    width="stretch",
)
reg = analysis.breakdown(df, "Region").reset_index()
right.plotly_chart(
    px.bar(
        reg,
        x="Region",
        y="Sales",
        color="Margin",
        color_continuous_scale="RdYlGn",
        title="Sales by region (colour = margin)",
    ),
    width="stretch",
)

left, right = st.columns(2)
sub = analysis.breakdown(df, "Sub-Category").sort_values("Profit").reset_index()
sub["Result"] = sub["Profit"].map(lambda p: "Loss" if p < 0 else "Profit")
left.plotly_chart(
    px.bar(
        sub,
        x="Profit",
        y="Sub-Category",
        orientation="h",
        color="Result",
        color_discrete_map={"Loss": "#DC2626", "Profit": "#16A34A"},
        title="Profit by sub-category",
    ),
    width="stretch",
)
disc = analysis.discount_impact(df).reset_index()
right.plotly_chart(
    px.bar(disc, x="Discount Band", y="Margin", title="Margin by discount level").update_yaxes(tickformat=".0%"),
    width="stretch",
)

st.subheader("Top products")
top = analysis.top_products(df, 15).assign(**{"Margin %": lambda t: t["Margin"] * 100})
st.dataframe(
    top[["Sales", "Profit", "Margin %", "Quantity"]],
    column_config={
        "Sales": st.column_config.NumberColumn(format="$%.0f"),
        "Profit": st.column_config.NumberColumn(format="$%.0f"),
        "Margin %": st.column_config.NumberColumn(format="%.1f%%"),
    },
    width="stretch",
)

st.download_button(
    "⬇️ Download filtered data (CSV)", df.to_csv(index=False).encode("utf-8"), "filtered_sales.csv", "text/csv"
)
