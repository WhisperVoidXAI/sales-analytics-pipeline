def calculate_kpis(df):

    total_sales = df["Sales"].sum()

    total_profit = df["Profit"].sum()

    total_orders = df["Order ID"].nunique()

    total_customers = df["Customer ID"].nunique()

    avg_order_value = total_sales / total_orders

    return {
        "Total Sales": round(total_sales, 2),
        "Total Profit": round(total_profit, 2),
        "Total Orders": total_orders,
        "Total Customers": total_customers,
        "Average Order Value": round(avg_order_value, 2)
    }


def top_products(df, n=10):

    return (
        df.groupby("Product Name")["Sales"]
        .sum()
        .sort_values(ascending=False)
        .head(n)
    )


def top_states(df, n=10):

    return (
        df.groupby("State")["Sales"]
        .sum()
        .sort_values(ascending=False)
        .head(n)
    )


def category_sales(df):

    return (
        df.groupby("Category")["Sales"]
        .sum()
        .sort_values(ascending=False)
    )