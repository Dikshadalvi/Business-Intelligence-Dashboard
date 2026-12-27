"""
Data cleaning and preprocessing pipeline for the Business Intelligence Dashboard.
Reads raw_business_sales.csv, cleans data quality issues, engineers time and
margin features, exports cleaned_business_sales.csv, and writes a JSON summary.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd


DATASET_DIR = Path(__file__).resolve().parent
RAW_PATH = DATASET_DIR / "raw_business_sales.csv"
CLEANED_PATH = DATASET_DIR / "cleaned_business_sales.csv"
REPORT_PATH = DATASET_DIR / "cleaning_report.json"


def _parse_currency(series: pd.Series) -> pd.Series:
    """Convert numeric or currency-formatted strings (e.g. '$1,240.50') to float."""
    cleaned = (
        series.astype(str)
        .str.strip()
        .str.replace("$", "", regex=False)
        .str.replace(",", "", regex=False)
    )
    return pd.to_numeric(cleaned, errors="coerce")


def clean_business_sales(
    raw_path: Path = RAW_PATH,
    cleaned_path: Path = CLEANED_PATH,
    report_path: Path = REPORT_PATH,
) -> tuple[pd.DataFrame, dict[str, Any]]:
    """Clean, validate, and enrich the raw business sales dataset."""
    df = pd.read_csv(raw_path)
    initial_rows = len(df)

    # 1. Drop records missing critical identifiers
    missing_id_count = int(df["Order_ID"].isna().sum())
    df = df.dropna(subset=["Order_ID", "Customer_ID", "Product_ID"]).copy()

    # 2. Standardize string columns (trim whitespace & normalize casing)
    title_cols = [
        "Ship_Mode",
        "Customer_Segment",
        "Region",
        "State",
        "City",
        "Category",
        "Sub_Category",
    ]
    for col in title_cols:
        df[col] = df[col].astype(str).str.strip().str.title()

    df["Product_Name"] = df["Product_Name"].astype(str).str.strip()
    df["Order_ID"] = df["Order_ID"].astype(str).str.strip()
    df["Customer_ID"] = df["Customer_ID"].astype(str).str.strip()
    df["Product_ID"] = df["Product_ID"].astype(str).str.strip()

    # 3. Parse numeric & currency columns
    df["Sales"] = _parse_currency(df["Sales"])
    for num_col in ["Quantity", "Unit_Price", "Discount", "Cost", "Profit"]:
        df[num_col] = pd.to_numeric(df[num_col], errors="coerce")

    # 4. Remove exact duplicate rows after normalizing formatting
    before_dedup = len(df)
    df = df.drop_duplicates().reset_index(drop=True)
    duplicates_removed = before_dedup - len(df)

    # 5. Remove invalid business records (Quantity <= 0 or Sales <= 0)
    before_invalid = len(df)
    df = df[(df["Quantity"] > 0) & (df["Sales"] > 0) & (df["Cost"] >= 0)].copy()
    invalid_rows_removed = before_invalid - len(df)
    df["Quantity"] = df["Quantity"].astype(int)

    # 6. Parse mixed-format dates
    df["Order_Date"] = pd.to_datetime(df["Order_Date"], format="mixed", errors="coerce")
    df["Ship_Date"] = pd.to_datetime(df["Ship_Date"], format="mixed", errors="coerce")
    df = df.dropna(subset=["Order_Date"]).copy()

    # 7. Impute missing Ship_Date using median shipping lag per Ship_Mode
    missing_ship_imputed = int(df["Ship_Date"].isna().sum())
    valid_lag = (df["Ship_Date"] - df["Order_Date"]).dt.days
    df["_lag"] = valid_lag
    median_lags = df.groupby("Ship_Mode")["_lag"].median().fillna(3).round().astype(int).to_dict()

    missing_ship_mask = df["Ship_Date"].isna()
    for mode, lag_days in median_lags.items():
        mask = missing_ship_mask & (df["Ship_Mode"] == mode)
        df.loc[mask, "Ship_Date"] = df.loc[mask, "Order_Date"] + pd.to_timedelta(lag_days, unit="D")
    df = df.drop(columns=["_lag"])

    # Guard against Ship_Date earlier than Order_Date
    df["Ship_Date"] = np.where(df["Ship_Date"] < df["Order_Date"], df["Order_Date"], df["Ship_Date"])
    df["Ship_Date"] = pd.to_datetime(df["Ship_Date"])

    # 8. Recalculate missing Profit from Sales - Cost
    missing_profit_recalculated = int(df["Profit"].isna().sum())
    df["Profit"] = df["Profit"].fillna((df["Sales"] - df["Cost"]).round(2))

    # 9. Impute missing Customer_Name using Customer_ID lookup, fallback to placeholder
    missing_customer_imputed = int(df["Customer_Name"].isna().sum())
    cid_to_name = (
        df.dropna(subset=["Customer_Name"])
        .drop_duplicates(subset=["Customer_ID"])
        .set_index("Customer_ID")["Customer_Name"]
        .to_dict()
    )
    df["Customer_Name"] = df["Customer_Name"].fillna(df["Customer_ID"].map(cid_to_name))
    df["Customer_Name"] = df["Customer_Name"].fillna("Unknown Customer").str.strip()

    # 10. Feature engineering for BI analytics
    df["Order_Year"] = df["Order_Date"].dt.year
    df["Order_Month"] = df["Order_Date"].dt.month
    df["Order_Month_Name"] = df["Order_Date"].dt.strftime("%b")
    df["Year_Month"] = df["Order_Date"].dt.to_period("M").astype(str)
    df["Order_Quarter"] = "Q" + df["Order_Date"].dt.quarter.astype(str)
    df["Shipping_Days"] = (df["Ship_Date"] - df["Order_Date"]).dt.days
    df["Profit_Margin_Pct"] = ((df["Profit"] / df["Sales"]) * 100.0).round(2)
    df["Profit_Status"] = np.where(df["Profit"] >= 0, "Profitable", "Loss-Making")

    # Sort chronologically for clean inspection & Tableau compatibility
    df = df.sort_values(["Order_Date", "Order_ID", "Product_ID"]).reset_index(drop=True)

    # Save cleaned dataset (ISO dates for clean CSV & Tableau Public import)
    df_export = df.copy()
    df_export["Order_Date"] = df_export["Order_Date"].dt.strftime("%Y-%m-%d")
    df_export["Ship_Date"] = df_export["Ship_Date"].dt.strftime("%Y-%m-%d")
    df_export.to_csv(cleaned_path, index=False)

    report = {
        "raw_rows": initial_rows,
        "cleaned_rows": len(df),
        "missing_order_id_dropped": missing_id_count,
        "duplicates_removed": duplicates_removed,
        "invalid_rows_removed": invalid_rows_removed,
        "missing_ship_dates_imputed": missing_ship_imputed,
        "missing_profits_recalculated": missing_profit_recalculated,
        "missing_customer_names_imputed": missing_customer_imputed,
        "date_range": {
            "min": df_export["Order_Date"].min(),
            "max": df_export["Order_Date"].max(),
        },
        "summary_kpis": {
            "total_sales": round(float(df["Sales"].sum()), 2),
            "total_profit": round(float(df["Profit"].sum()), 2),
            "profit_margin_pct": round(float(df["Profit"].sum() / df["Sales"].sum() * 100), 2),
            "total_orders": int(df["Order_ID"].nunique()),
            "total_customers": int(df["Customer_ID"].nunique()),
            "total_line_items": int(len(df)),
        },
    }
    report_path.write_text(json.dumps(report, indent=2), encoding="utf-8")
    return df, report


def main() -> None:
    df, report = clean_business_sales()
    print("Data Cleaning Complete:")
    print(json.dumps(report, indent=2))
    print(f"Saved cleaned dataset to: {CLEANED_PATH} ({len(df)} rows)")


if __name__ == "__main__":
    main()
