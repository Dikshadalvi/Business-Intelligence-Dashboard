# Data Dictionary & Preprocessing Summary

## Dataset Files

| File | Description |
| --- | --- |
| `Dataset/raw_business_sales.csv` | Raw transactional sales export containing intentional data-quality anomalies (mixed casing, whitespace, currency strings, mixed date formats, duplicates, missing values, and invalid quantities). |
| `Dataset/cleaned_business_sales.csv` | Cleaned, validated, and feature-engineered dataset ready for both the Plotly Dash dashboard and Tableau Public import. |
| `Dataset/cleaning_report.json` | Machine-readable audit summary produced by `Dataset/data_cleaning.py`. |

---

## Schema (`cleaned_business_sales.csv`)

| Column | Type | Description |
| --- | --- | --- |
| `Order_ID` | String | Unique order identifier (e.g., `ORD-2024001`). Multiple line items can share an `Order_ID`. |
| `Order_Date` | Date (`YYYY-MM-DD`) | Date the customer placed the order (`2024-01-01` to `2025-12-28`). |
| `Ship_Date` | Date (`YYYY-MM-DD`) | Date the order shipped. Missing values imputed using median shipping lag per `Ship_Mode`. |
| `Ship_Mode` | String | Shipping tier (`Standard Class`, `Second Class`, `First Class`, `Same Day`). |
| `Customer_ID` | String | Unique customer identifier (`CUST-1001` – `CUST-1220`). |
| `Customer_Name` | String | Customer full name. Missing names backfilled via `Customer_ID` lookup. |
| `Customer_Segment` | String | Market segment (`Consumer`, `Corporate`, `Home Office`). |
| `Region` | String | Sales territory (`North`, `South`, `East`, `West`). |
| `State` | String | U.S. state corresponding to the customer's region. |
| `City` | String | City within the customer's state. |
| `Product_ID` | String | Unique SKU code (e.g., `TEC-PH-001`). |
| `Category` | String | Top-level product category (`Technology`, `Furniture`, `Office Supplies`). |
| `Sub_Category` | String | Detailed product sub-category (e.g., `Phones`, `Laptops`, `Chairs`, `Tables`). |
| `Product_Name` | String | Descriptive product name (18 SKUs). |
| `Quantity` | Integer | Units purchased on the line item (`> 0`). |
| `Unit_Price` | Float | Catalog list price per unit (USD). |
| `Discount` | Float | Applied fractional discount (`0.00` to `0.30`). |
| `Cost` | Float | Estimated cost of goods sold (USD). |
| `Sales` | Float | Net line-item revenue after discount (`Unit_Price * Quantity * (1 - Discount)`). |
| `Profit` | Float | Net profit (`Sales - Cost`). Missing values recalculated from `Sales - Cost`. |
| `Order_Year` | Integer | Derived calendar year (`2024` or `2025`). |
| `Order_Month` | Integer | Derived numeric month (`1`–`12`). |
| `Order_Month_Name` | String | Derived 3-letter month abbreviation (`Jan`–`Dec`). |
| `Year_Month` | String | Derived `YYYY-MM` period key for chronological trend aggregation. |
| `Order_Quarter` | String | Derived fiscal/calendar quarter (`Q1`–`Q4`). |
| `Shipping_Days` | Integer | Derived fulfillment duration (`Ship_Date - Order_Date` in days). |
| `Profit_Margin_Pct` | Float | Derived line-item margin percentage (`Profit / Sales * 100`). |
| `Profit_Status` | String | Classification flag (`Profitable` when `Profit >= 0`, else `Loss-Making`). |

---

## Cleaning & Preprocessing Steps (`Dataset/data_cleaning.py`)

1. **Identifier Validation:** Drops rows missing `Order_ID`, `Customer_ID`, or `Product_ID`.
2. **Text Normalization:** Trims leading/trailing spaces and standardizes Title Case across `Region`, `Category`, `Sub_Category`, `Customer_Segment`, `Ship_Mode`, `State`, and `City`.
3. **Numeric & Currency Parsing:** Strips `$` and `,` characters from `Sales` and coerces numeric columns (`Quantity`, `Unit_Price`, `Discount`, `Cost`, `Profit`).
4. **Deduplication:** Removes exact duplicate rows after text/numeric normalization.
5. **Business Rule Filtering:** Excludes invalid rows with `Quantity <= 0`, `Sales <= 0`, or negative `Cost`.
6. **Date Parsing & Imputation:** Normalizes mixed date formats (`YYYY-MM-DD` and `MM/DD/YYYY`) and imputes missing `Ship_Date` using the median lag per `Ship_Mode`.
7. **Profit & Name Recovery:** Recalculates missing `Profit` values as `Sales - Cost` and restores missing `Customer_Name` from `Customer_ID`.
8. **Feature Engineering:** Adds `Order_Year`, `Order_Month`, `Year_Month`, `Order_Quarter`, `Shipping_Days`, `Profit_Margin_Pct`, and `Profit_Status`.
