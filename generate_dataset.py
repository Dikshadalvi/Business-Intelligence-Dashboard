"""
Generate a realistic raw business sales dataset with intentional data quality
issues so the data cleaning pipeline demonstrates genuine preprocessing steps.
"""

from pathlib import Path
import numpy as np
import pandas as pd


RAW_OUTPUT_PATH = Path(__file__).resolve().parent / "raw_business_sales.csv"


def generate_raw_business_sales(seed: int = 42) -> pd.DataFrame:
    rng = np.random.default_rng(seed)

    regions_states = {
        "North": [("Illinois", "Chicago"), ("Michigan", "Detroit"), ("Ohio", "Columbus"), ("Minnesota", "Minneapolis")],
        "South": [("Texas", "Dallas"), ("Florida", "Miami"), ("Georgia", "Atlanta"), ("North Carolina", "Charlotte")],
        "East": [("New York", "New York City"), ("Pennsylvania", "Philadelphia"), ("Massachusetts", "Boston"), ("New Jersey", "Newark")],
        "West": [("California", "Los Angeles"), ("Washington", "Seattle"), ("Colorado", "Denver"), ("Arizona", "Phoenix")],
    }

    region_weights = {"West": 0.31, "East": 0.27, "South": 0.23, "North": 0.19}
    segments = ["Consumer", "Corporate", "Home Office"]
    segment_weights = [0.50, 0.32, 0.18]
    ship_modes = ["Standard Class", "Second Class", "First Class", "Same Day"]
    ship_mode_weights = [0.58, 0.20, 0.15, 0.07]
    ship_days_map = {"Standard Class": (4, 6), "Second Class": (2, 4), "First Class": (1, 2), "Same Day": (0, 1)}

    products = [
        ("TEC-PH-001", "Technology", "Phones", "Apple iPhone 15 Pro", 999.0, 0.26),
        ("TEC-PH-002", "Technology", "Phones", "Samsung Galaxy S24", 849.0, 0.24),
        ("TEC-LP-001", "Technology", "Laptops", "Dell XPS 15 Workstation", 1599.0, 0.22),
        ("TEC-LP-002", "Technology", "Laptops", "Lenovo ThinkPad X1 Carbon", 1420.0, 0.25),
        ("TEC-AC-001", "Technology", "Accessories", "Logitech MX Master 3S", 99.0, 0.38),
        ("TEC-AC-002", "Technology", "Accessories", "LG UltraWide 34 Monitor", 549.0, 0.27),
        ("TEC-CO-001", "Technology", "Copiers", "Canon ImageRunner Laser Copier", 1899.0, 0.29),
        ("FUR-CH-001", "Furniture", "Chairs", "Herman Miller Aeron Chair", 1150.0, 0.21),
        ("FUR-CH-002", "Furniture", "Chairs", "HON Ergonomic Mesh Chair", 320.0, 0.18),
        ("FUR-TB-001", "Furniture", "Tables", "Bretford Conference Table", 780.0, 0.08),
        ("FUR-TB-002", "Furniture", "Tables", "Oak Executive Standing Desk", 640.0, 0.11),
        ("FUR-BK-001", "Furniture", "Bookcases", "Sauder 5-Shelf Library Bookcase", 240.0, 0.14),
        ("OFF-BI-001", "Office Supplies", "Binders", "Avery Heavy-Duty View Binder", 28.0, 0.42),
        ("OFF-BI-002", "Office Supplies", "Binders", "Fellowes Binding Machine", 185.0, 0.31),
        ("OFF-PA-001", "Office Supplies", "Paper", "Hammermill Copy Paper Case", 48.0, 0.36),
        ("OFF-ST-001", "Office Supplies", "Storage", "Fellowes Bankers Box 12-Pack", 64.0, 0.32),
        ("OFF-ST-002", "Office Supplies", "Storage", "Sandisk 2TB Portable SSD", 179.0, 0.28),
        ("OFF-AP-001", "Office Supplies", "Appliances", "Keurig K-Elite Office Brewer", 189.0, 0.25),
    ]

    first_names = [
        "Aarav", "Emma", "Liam", "Sophia", "Noah", "Olivia", "Ethan", "Mia",
        "Lucas", "Ava", "Mason", "Isabella", "Rohan", "Priya", "Daniel", "Chloe",
        "James", "Amelia", "Benjamin", "Harper", "Kabir", "Ananya", "Henry", "Ella",
    ]
    last_names = [
        "Patel", "Johnson", "Williams", "Brown", "Jones", "Garcia", "Miller", "Davis",
        "Sharma", "Martinez", "Taylor", "Anderson", "Thomas", "Moore", "Jackson", "Lee",
        "Verma", "Harris", "Clark", "Lewis", "Walker", "Hall", "Young", "King",
    ]

    # Build 220 distinct customers
    customers = []
    region_list = list(regions_states.keys())
    region_probs = [region_weights[r] for r in region_list]
    for idx in range(1, 221):
        cid = f"CUST-{1000 + idx}"
        cname = f"{rng.choice(first_names)} {rng.choice(last_names)}"
        cseg = rng.choice(segments, p=segment_weights)
        creg = rng.choice(region_list, p=region_probs)
        state, city = regions_states[creg][int(rng.integers(0, len(regions_states[creg])))]
        customers.append((cid, cname, cseg, creg, state, city))

    # Build ~680 orders across 2024-01-01 to 2025-12-28 with Q4 seasonality & YoY growth
    start_date = pd.Timestamp("2024-01-01")
    end_date = pd.Timestamp("2025-12-28")
    all_days = pd.date_range(start_date, end_date, freq="D")

    day_weights = []
    for d in all_days:
        w = 1.0
        if d.year == 2025:
            w *= 1.18  # YoY growth
        if d.month in (11, 12):
            w *= 1.55  # Holiday peak
        elif d.month in (3, 6, 9):
            w *= 1.22  # Quarter-end push
        elif d.month in (1, 2):
            w *= 0.82
        day_weights.append(w)
    day_weights = np.array(day_weights) / np.sum(day_weights)

    records = []
    num_orders = 680
    for order_num in range(1, num_orders + 1):
        order_id = f"ORD-{2024000 + order_num}"
        order_dt = pd.Timestamp(rng.choice(all_days, p=day_weights))
        ship_mode = str(rng.choice(ship_modes, p=ship_mode_weights))
        min_d, max_d = ship_days_map[ship_mode]
        ship_dt = order_dt + pd.Timedelta(days=int(rng.integers(min_d, max_d + 1)))

        cust = customers[int(rng.integers(0, len(customers)))]
        cid, cname, cseg, creg, state, city = cust

        # 1 to 3 line items per order
        n_items = int(rng.choice([1, 2, 3], p=[0.48, 0.36, 0.16]))
        chosen_indices = rng.choice(len(products), size=n_items, replace=False)

        for p_idx in chosen_indices:
            pid, cat, subcat, pname, unit_price, base_margin = products[int(p_idx)]
            qty = int(rng.choice([1, 2, 3, 4, 5, 6], p=[0.35, 0.28, 0.18, 0.10, 0.06, 0.03]))

            # Corporate and Furniture/Binders sometimes get higher discounts
            if cseg == "Corporate":
                discount = float(rng.choice([0.0, 0.05, 0.10, 0.15, 0.20], p=[0.35, 0.20, 0.25, 0.12, 0.08]))
            elif cat == "Furniture":
                discount = float(rng.choice([0.0, 0.10, 0.15, 0.25, 0.30], p=[0.35, 0.25, 0.18, 0.14, 0.08]))
            else:
                discount = float(rng.choice([0.0, 0.05, 0.10, 0.15, 0.20], p=[0.50, 0.20, 0.16, 0.09, 0.05]))

            gross = unit_price * qty
            sales = round(gross * (1.0 - discount), 2)
            # Cost stays anchored to gross minus base_margin plus small noise
            noise = float(rng.normal(0.0, 0.03))
            cost = round(gross * (1.0 - base_margin + noise), 2)
            profit = round(sales - cost, 2)

            records.append(
                {
                    "Order_ID": order_id,
                    "Order_Date": order_dt.strftime("%Y-%m-%d"),
                    "Ship_Date": ship_dt.strftime("%Y-%m-%d"),
                    "Ship_Mode": ship_mode,
                    "Customer_ID": cid,
                    "Customer_Name": cname,
                    "Customer_Segment": cseg,
                    "Region": creg,
                    "State": state,
                    "City": city,
                    "Product_ID": pid,
                    "Category": cat,
                    "Sub_Category": subcat,
                    "Product_Name": pname,
                    "Quantity": qty,
                    "Unit_Price": unit_price,
                    "Discount": discount,
                    "Cost": cost,
                    "Sales": sales,
                    "Profit": profit,
                }
            )

    df = pd.DataFrame(records)

    # Inject realistic data quality issues for the cleaning script to resolve
    # 1. Mixed casing & extra whitespace
    dirty_idx_region = rng.choice(df.index, size=28, replace=False)
    df.loc[dirty_idx_region[:14], "Region"] = df.loc[dirty_idx_region[:14], "Region"].str.lower() + " "
    df.loc[dirty_idx_region[14:], "Region"] = "  " + df.loc[dirty_idx_region[14:], "Region"].str.upper()

    dirty_idx_cat = rng.choice(df.index, size=18, replace=False)
    df.loc[dirty_idx_cat, "Category"] = " " + df.loc[dirty_idx_cat, "Category"].str.lower() + " "

    # 2. Missing Ship_Date, Profit, and Customer_Name in a small subset
    missing_ship_idx = rng.choice(df.index, size=10, replace=False)
    df.loc[missing_ship_idx, "Ship_Date"] = np.nan

    missing_profit_idx = rng.choice(df.index, size=12, replace=False)
    df.loc[missing_profit_idx, "Profit"] = np.nan

    missing_cname_idx = rng.choice(df.index, size=6, replace=False)
    df.loc[missing_cname_idx, "Customer_Name"] = np.nan

    # 3. Currency string formatting in a few Sales cells
    df["Sales"] = df["Sales"].astype(object)
    str_sales_idx = rng.choice(df.index, size=15, replace=False)
    for idx in str_sales_idx:
        df.at[idx, "Sales"] = f"${float(df.at[idx, 'Sales']):,.2f}"

    # 4. Alternative date string format in a few rows (MM/DD/YYYY)
    alt_date_idx = rng.choice(df.index, size=12, replace=False)
    for idx in alt_date_idx:
        parsed = pd.Timestamp(df.at[idx, "Order_Date"])
        df.at[idx, "Order_Date"] = parsed.strftime("%m/%d/%Y")

    # 5. Append 14 exact duplicate rows
    dup_rows = df.sample(n=14, random_state=seed)
    df = pd.concat([df, dup_rows], ignore_index=True)

    # 6. Append 4 invalid rows (negative/zero quantity or missing Order_ID)
    invalid_rows = df.sample(n=4, random_state=seed + 1).copy()
    invalid_rows.iloc[0, invalid_rows.columns.get_loc("Quantity")] = 0
    invalid_rows.iloc[1, invalid_rows.columns.get_loc("Quantity")] = -2
    invalid_rows.iloc[2, invalid_rows.columns.get_loc("Sales")] = -150.0
    invalid_rows.iloc[3, invalid_rows.columns.get_loc("Order_ID")] = np.nan
    df = pd.concat([df, invalid_rows], ignore_index=True)

    # Shuffle rows
    df = df.sample(frac=1.0, random_state=seed).reset_index(drop=True)
    return df


def main() -> None:
    df_raw = generate_raw_business_sales()
    RAW_OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    df_raw.to_csv(RAW_OUTPUT_PATH, index=False)
    print(f"Generated raw dataset: {RAW_OUTPUT_PATH} ({len(df_raw)} rows, {df_raw.shape[1]} columns)")


if __name__ == "__main__":
    main()
