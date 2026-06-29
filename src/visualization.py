import os
import matplotlib.pyplot as plt
import seaborn as sns

sns.set_theme(style="whitegrid")


def create_output_folder():
    os.makedirs("../outputs/charts", exist_ok=True)


def sales_by_category(df):

    plt.figure(figsize=(8, 5))

    (
        df.groupby("Category")["Sales"]
        .sum()
        .sort_values(ascending=False)
        .plot(kind="bar")
    )

    plt.title("Sales by Category")
    plt.ylabel("Sales")
    plt.tight_layout()

    plt.savefig("../outputs/charts/sales_by_category.png")
    plt.close()


def profit_by_category(df):

    plt.figure(figsize=(8, 5))

    (
        df.groupby("Category")["Profit"]
        .sum()
        .sort_values(ascending=False)
        .plot(kind="bar")
    )

    plt.title("Profit by Category")
    plt.ylabel("Profit")
    plt.tight_layout()

    plt.savefig("../outputs/charts/profit_by_category.png")
    plt.close()


def top_10_products(df):

    plt.figure(figsize=(12, 6))

    (
        df.groupby("Product Name")["Sales"]
        .sum()
        .sort_values(ascending=False)
        .head(10)
        .plot(kind="bar")
    )

    plt.title("Top 10 Products by Sales")
    plt.ylabel("Sales")
    plt.tight_layout()

    plt.savefig("../outputs/charts/top_10_products.png")
    plt.close()


def monthly_sales(df):

    monthly = (
        df.groupby(df["Order Date"].dt.to_period("M"))["Sales"]
        .sum()
    )

    plt.figure(figsize=(12, 5))

    monthly.plot()

    plt.title("Monthly Sales Trend")
    plt.ylabel("Sales")
    plt.tight_layout()

    plt.savefig("../outputs/charts/monthly_sales.png")
    plt.close()