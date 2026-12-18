"""Loading, validating and cleaning the Superstore sales dataset."""

from __future__ import annotations

import logging
from pathlib import Path

import pandas as pd

logger = logging.getLogger(__name__)

REQUIRED_COLUMNS = [
    "Order ID", "Order Date", "Ship Date", "Ship Mode", "Customer ID", "Segment", "City", "State",
    "Region", "Product ID", "Category", "Sub-Category", "Product Name", "Sales", "Quantity",
    "Discount", "Profit",
]  # fmt: skip

NUMERIC_COLUMNS = ["Sales", "Quantity", "Discount", "Profit"]


class DataValidationError(ValueError):
    """The input file does not have the expected structure."""


def load_data(path: str | Path) -> pd.DataFrame:
    path = Path(path)
    if not path.exists():
        raise FileNotFoundError(f"Dataset not found: {path}")
    df = pd.read_csv(path, encoding="utf-8")
    missing = [c for c in REQUIRED_COLUMNS if c not in df.columns]
    if missing:
        raise DataValidationError(f"Missing required columns: {', '.join(missing)}")
    logger.info("Loaded %s rows from %s", f"{len(df):,}", path.name)
    return df


def clean_data(df: pd.DataFrame) -> pd.DataFrame:
    """Return a cleaned copy with typed columns and useful derived features."""
    df = df.copy()
    before = len(df)

    df = df.drop_duplicates()
    for col in ("Order Date", "Ship Date"):
        df[col] = pd.to_datetime(df[col], errors="coerce")
    for col in NUMERIC_COLUMNS:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    df = df.dropna(subset=["Order Date", "Sales", "Profit", "Quantity"])
    df = df[(df["Sales"] > 0) & (df["Quantity"] > 0)]
    df["Discount"] = df["Discount"].fillna(0).clip(0, 1)
    if "Postal Code" in df.columns:
        df["Postal Code"] = df["Postal Code"].astype("string").str.replace(r"\.0$", "", regex=True)

    df["Year"] = df["Order Date"].dt.year
    df["Month"] = df["Order Date"].dt.to_period("M").dt.to_timestamp()
    df["Shipping Days"] = (df["Ship Date"] - df["Order Date"]).dt.days
    df["Profit Margin"] = df["Profit"] / df["Sales"]

    removed = before - len(df)
    if removed:
        logger.info("Removed %s duplicate or invalid rows", removed)
    return df.reset_index(drop=True)
