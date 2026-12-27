"""
Data loading, filtering, and aggregation utilities for the Business Intelligence Dashboard.
"""

from __future__ import annotations

from pathlib import Path
from typing import Iterable
import sys

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATASET_DIR = PROJECT_ROOT / "Dataset"
CLEANED_CSV_PATH = DATASET_DIR / "cleaned_business_sales.csv"


def load_sales_data(csv_path: Path = CLEANED_CSV_PATH) -> pd.DataFrame:
    """
    Load the cleaned business sales dataset.
    If cleaned_business_sales.csv does not exist yet, automatically run the
    cleaning pipeline (and dataset generator if raw CSV is also missing).
    """
    if not csv_path.exists():
        if str(DATASET_DIR) not in sys.path:
            sys.path.insert(0, str(DATASET_DIR))
        raw_path = DATASET_DIR / "raw_business_sales.csv"
        if not raw_path.exists():
            from generate_dataset import main as generate_main

            generate_main()
        from data_cleaning import main as clean_main

        clean_main()

    df = pd.read_csv(csv_path)
    df["Order_Date"] = pd.to_datetime(df["Order_Date"])
    df["Ship_Date"] = pd.to_datetime(df["Ship_Date"])
    return df


def filter_sales_data(
    df: pd.DataFrame,
    start_date: str | pd.Timestamp | None = None,
    end_date: str | pd.Timestamp | None = None,
    regions: Iterable[str] | None = None,
    categories: Iterable[str] | None = None,
) -> pd.DataFrame:
    """Filter the sales dataframe by date range, region(s), and product category(ies)."""
    filtered = df.copy()

    if start_date is not None:
        filtered = filtered[filtered["Order_Date"] >= pd.to_datetime(start_date)]
    if end_date is not None:
        filtered = filtered[filtered["Order_Date"] <= pd.to_datetime(end_date)]

    if regions:
        region_list = list(regions)
        if len(region_list) > 0:
            filtered = filtered[filtered["Region"].isin(region_list)]

    if categories:
        cat_list = list(categories)
        if len(cat_list) > 0:
            filtered = filtered[filtered["Category"].isin(cat_list)]

    return filtered


def compute_kpis(df: pd.DataFrame) -> dict[str, float | int]:
    """Compute executive KPI metrics for the filtered dataset."""
    if df.empty:
        return {
            "total_sales": 0.0,
            "total_profit": 0.0,
            "profit_margin_pct": 0.0,
            "total_orders": 0,
            "total_customers": 0,
            "total_units": 0,
            "avg_order_value": 0.0,
            "avg_shipping_days": 0.0,
        }

    total_sales = float(df["Sales"].sum())
    total_profit = float(df["Profit"].sum())
    total_orders = int(df["Order_ID"].nunique())
    total_customers = int(df["Customer_ID"].nunique())
    total_units = int(df["Quantity"].sum())
    profit_margin_pct = (total_profit / total_sales * 100.0) if total_sales > 0 else 0.0
    avg_order_value = (total_sales / total_orders) if total_orders > 0 else 0.0
    avg_shipping_days = float(df["Shipping_Days"].mean()) if "Shipping_Days" in df.columns else 0.0

    return {
        "total_sales": total_sales,
        "total_profit": total_profit,
        "profit_margin_pct": profit_margin_pct,
        "total_orders": total_orders,
        "total_customers": total_customers,
        "total_units": total_units,
        "avg_order_value": avg_order_value,
        "avg_shipping_days": avg_shipping_days,
    }
