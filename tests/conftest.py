import numpy as np
import pandas as pd
import pytest


@pytest.fixture
def raw_df():
    rng = np.random.default_rng(0)
    n = 240
    order_dates = pd.date_range("2022-01-01", periods=n, freq="3D")
    df = pd.DataFrame({
        "Order ID": [f"O-{i // 2}" for i in range(n)],
        "Order Date": order_dates.strftime("%Y-%m-%d"),
        "Ship Date": (order_dates + pd.Timedelta(days=4)).strftime("%Y-%m-%d"),
        "Ship Mode": "Standard Class",
        "Customer ID": [f"C-{i % 30}" for i in range(n)],
        "Segment": rng.choice(["Consumer", "Corporate"], n),
        "City": "X", "State": rng.choice(["Texas", "Ohio"], n), "Postal Code": 12345.0,
        "Region": rng.choice(["East", "West"], n),
        "Product ID": [f"P-{i % 12}" for i in range(n)],
        "Category": rng.choice(["Furniture", "Technology"], n),
        "Sub-Category": rng.choice(["Tables", "Phones", "Chairs"], n),
        "Product Name": [f"Product {i % 12}" for i in range(n)],
        "Sales": rng.uniform(10, 500, n).round(2),
        "Quantity": rng.integers(1, 5, n),
        "Discount": rng.choice([0.0, 0.2, 0.4], n),
    })  # fmt: skip
    df["Profit"] = (df["Sales"] * (0.25 - df["Discount"])).round(2)
    return df


@pytest.fixture
def csv_path(raw_df, tmp_path):
    path = tmp_path / "sales.csv"
    raw_df.to_csv(path, index=False)
    return path
