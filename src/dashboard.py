import sys
import os

# إضافة root project path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import streamlit as st
import pandas as pd

from data_cleaning import load_data, clean_data
from analysis import calculate_kpis

# إعداد الصفحة
st.set_page_config(page_title="Sales Dashboard", layout="wide")

st.title("📊 Sales Data Analysis Dashboard")

# تحميل البيانات
df = load_data("data/superstore.csv")
df = clean_data(df)

# KPIs
kpis = calculate_kpis(df)

st.header("Key Performance Indicators")

col1, col2, col3, col4 = st.columns(4)

col1.metric("Total Sales", f"{kpis['Total Sales']:,}")
col2.metric("Total Profit", f"{kpis['Total Profit']:,}")
col3.metric("Total Orders", kpis["Total Orders"])
col4.metric("Customers", kpis["Total Customers"])

# فلتر بسيط
st.sidebar.header("Filters")

region = st.sidebar.multiselect(
    "Select Region",
    df["Region"].unique(),
    default=df["Region"].unique()
)

filtered_df = df[df["Region"].isin(region)]

st.subheader("Sales by Category")

st.bar_chart(filtered_df.groupby("Category")["Sales"].sum())

st.subheader("Profit by Category")

st.bar_chart(filtered_df.groupby("Category")["Profit"].sum())

st.subheader("Top Products")

top_products = (
    filtered_df.groupby("Product Name")["Sales"]
    .sum()
    .sort_values(ascending=False)
    .head(10)
)

st.bar_chart(top_products)