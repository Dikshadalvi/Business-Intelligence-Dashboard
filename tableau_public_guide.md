# Tableau Public Companion Workbook Guide

> **Important Note:** The interactive web application in `Dashboard/app.py` is built with **Python, Pandas, and Plotly Dash**. It is **not** a Tableau workbook (`.twb` or `.twbx`), and Plotly figures cannot be exported directly into native Tableau workbook format.  
> Instead, this guide explains how to use the exact same cleaned dataset (`Dataset/cleaned_business_sales.csv`) to build and publish a matching **Tableau Public** workbook separately.

---

## Prerequisites

1. Run the data cleaning pipeline (if you have not already) so the clean CSV is up to date:
   ```bash
   python Dataset/data_cleaning.py
   ```
2. Install **Tableau Public Desktop** (free) from [public.tableau.com](https://public.tableau.com/) or sign in to **Tableau Public Web Authoring** in your browser.
3. Have a free Tableau Public account ready to publish and host your interactive workbook online.

---

## Step 1: Connect the Cleaned Dataset

1. Open **Tableau Public**.
2. Under **Connect -> To a File**, select **Text file** (or **More... -> CSV**).
3. Browse to `Dataset/cleaned_business_sales.csv` and open it.
4. On the **Data Source** tab, verify field data types:
   - `Order_Date` and `Ship_Date`: **Date** (calendar icon)
   - `State` and `City`: Set **Geographic Role** -> **State/Province** and **City** (if building a map)
   - `Sales`, `Profit`, `Cost`, `Unit_Price`, `Discount`, `Profit_Margin_Pct`: **Number (decimal)**
   - `Quantity`, `Shipping_Days`: **Number (whole)**

---

## Step 2: Create Calculated Fields

In any worksheet, go to **Analysis -> Create Calculated Field** and add:

1. **Profit Margin %**
   ```text
   SUM([Profit]) / SUM([Sales])
   ```
   *(Format as Percentage with 1 decimal place)*

2. **Total Orders**
   ```text
   COUNTD([Order_ID])
   ```

3. **Unique Customers**
   ```text
   COUNTD([Customer_ID])
   ```

4. **Average Order Value (AOV)**
   ```text
   SUM([Sales]) / COUNTD([Order_ID])
   ```

---

## Step 3: Build the KPI Cards & Worksheets

Create the following sheets to mirror the Plotly Dash application:

### A. KPI Banner Sheets (4 separate sheets)
1. **KPI - Total Sales**: Drag `Sales` (`SUM`) onto **Text**. Format as `$#,##0`.
2. **KPI - Total Profit**: Drag `Profit` (`SUM`) onto **Text** and `Profit Margin %` below it.
3. **KPI - Total Orders**: Drag `Total Orders` onto **Text**.
4. **KPI - Customers**: Drag `Unique Customers` onto **Text**.

### B. Five Core Visualizations
1. **Monthly Sales Trends (`Sheet: Monthly Trend`)**
   - Columns: `MONTH(Order_Date)` (Continuous)
   - Rows: `SUM(Sales)` and `SUM(Profit)` (use Dual Axis + Synchronize Axis, or Measure Values)
   - Mark Type: **Area** (for Sales) or **Line** with markers
2. **Regional Sales Performance (`Sheet: Regional Performance`)**
   - Columns: `Region` (sorted descending by `SUM(Sales)`)
   - Rows: `SUM(Sales)` and `SUM(Profit)` (side-by-side bars via `Measure Names` / `Measure Values`)
   - Label: `Profit Margin %`
3. **Top-Selling Products (`Sheet: Top Products`)**
   - Columns: `SUM(Sales)`
   - Rows: `Product_Name`
   - Color: `Category`
   - Filter: Drag `Product_Name` to **Filters** -> **Top** tab -> **By field: Top 10 by Sales (Sum)**
4. **Customer Segmentation (`Sheet: Customer Segmentation`)**
   - Mark Type: **Pie** (or Donut using a dual-axis `MIN(0)` placeholder)
   - Angle & Label: `SUM(Sales)` (add Quick Table Calculation -> **Percent of Total**)
   - Color: `Customer_Segment`
5. **Profit Analysis (`Sheet: Profit Analysis`)**
   - Columns: `Sub_Category` (sorted descending by `SUM(Profit)`)
   - Rows: `SUM(Profit)` (Bars) and `Profit Margin %` (Line on Dual Axis)
   - Color: `SUM(Profit)` diverging palette (Red for low/negative profit, Teal/Green for high profit)

---

## Step 4: Assemble the Interactive Dashboard & Filters

1. Click **New Dashboard** (`Size`: Fixed `1366 x 768` or Automatic).
2. Drag a **Horizontal** container at the top for the 4 KPI sheets.
3. Arrange the 5 chart worksheets in a clean 2-row or 3-row grid below the KPIs.
4. Add interactive filters from any worksheet (**More Options -> Filters**):
   - `Order_Date` (Range of Dates slider)
   - `Region` (Multiple Values Dropdown)
   - `Category` (Multiple Values Dropdown)
5. For each filter, click the dropdown arrow -> **Apply to Worksheets -> All Using This Data Source** so every KPI card and chart updates together.

---

## Step 5: Publish to Tableau Public

1. Go to **File -> Save to Tableau Public As...**
2. Sign in with your Tableau Public credentials.
3. Name the workbook **`Business Intelligence Dashboard`** and click **Save**.
4. Once published:
   - Copy the **Share Link** to include in your assignment submission or `README.md`.
   - Note: Tableau Public Desktop saves directly to your public cloud profile rather than local `.twbx` files. If you have **Tableau Desktop** (paid/student license), you can alternatively choose **File -> Export Packaged Workbook...** to save a standalone `.twbx` file inside `Documentation/`.
