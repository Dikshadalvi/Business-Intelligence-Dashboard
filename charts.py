"""
Interactive Plotly chart builders for the Business Intelligence Dashboard.
Each function accepts a filtered Pandas DataFrame and returns a styled plotly.graph_objects.Figure.
"""

from __future__ import annotations

import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots


PALETTE = {
    "primary": "#2563EB",      # Royal Blue
    "primary_soft": "rgba(37, 99, 235, 0.14)",
    "secondary": "#0D9488",    # Teal / Emerald
    "accent": "#F59E0B",       # Amber
    "danger": "#E11D48",       # Rose Red
    "slate": "#334155",
    "muted": "#64748B",
    "grid": "#E2E8F0",
    "bg": "#FFFFFF",
    "cat_colors": {
        "Technology": "#2563EB",
        "Furniture": "#F59E0B",
        "Office Supplies": "#0D9488",
    },
    "segment_colors": ["#2563EB", "#0D9488", "#8B5CF6"],
}

FONT_FAMILY = "Inter, Segoe UI, -apple-system, BlinkMacSystemFont, sans-serif"


def _empty_figure(title: str, message: str = "No data matches the selected filters.") -> go.Figure:
    """Return a clean placeholder figure when filter results are empty."""
    fig = go.Figure()
    fig.add_annotation(
        text=message,
        xref="paper",
        yref="paper",
        x=0.5,
        y=0.5,
        showarrow=False,
        font={"size": 14, "color": PALETTE["muted"], "family": FONT_FAMILY},
    )
    fig.update_layout(
        title={"text": title, "x": 0.02, "font": {"size": 15, "color": "#0F172A"}},
        plot_bgcolor=PALETTE["bg"],
        paper_bgcolor=PALETTE["bg"],
        xaxis={"visible": False},
        yaxis={"visible": False},
        margin={"l": 20, "r": 20, "t": 50, "b": 20},
        height=350,
    )
    return fig


def _base_layout(fig: go.Figure, height: int = 360) -> go.Figure:
    """Apply consistent executive BI styling across all figures."""
    fig.update_layout(
        font={"family": FONT_FAMILY, "color": PALETTE["slate"], "size": 12},
        plot_bgcolor=PALETTE["bg"],
        paper_bgcolor=PALETTE["bg"],
        hovermode="closest",
        hoverlabel={
            "bgcolor": "#0F172A",
            "bordercolor": "#0F172A",
            "font": {"color": "#F8FAFC", "size": 12, "family": FONT_FAMILY},
        },
        margin={"l": 48, "r": 24, "t": 28, "b": 42},
        height=height,
    )
    return fig


def build_monthly_trend_chart(df: pd.DataFrame) -> go.Figure:
    """Build an interactive dual-series Monthly Sales & Profit trend chart."""
    if df.empty:
        return _empty_figure("Monthly Sales & Profit Trend")

    monthly = (
        df.groupby("Year_Month", as_index=False)
        .agg(
            Sales=("Sales", "sum"),
            Profit=("Profit", "sum"),
            Orders=("Order_ID", "nunique"),
        )
        .sort_values("Year_Month")
    )
    monthly["Margin_Pct"] = (monthly["Profit"] / monthly["Sales"] * 100).round(1)
    monthly["Date_Label"] = pd.to_datetime(monthly["Year_Month"] + "-01")

    fig = go.Figure()

    fig.add_trace(
        go.Scatter(
            x=monthly["Date_Label"],
            y=monthly["Sales"],
            name="Monthly Sales",
            mode="lines+markers",
            line={"color": PALETTE["primary"], "width": 3, "shape": "spline"},
            marker={"size": 6, "color": PALETTE["primary"], "line": {"width": 1.5, "color": "#FFFFFF"}},
            fill="tozeroy",
            fillcolor=PALETTE["primary_soft"],
            customdata=monthly[["Profit", "Orders", "Margin_Pct"]].values,
            hovertemplate=(
                "<b>%{x|%b %Y}</b><br>"
                "Sales: <b>$%{y:,.0f}</b><br>"
                "Profit: <b>$%{customdata[0]:,.0f}</b><br>"
                "Margin: %{customdata[2]:.1f}%<br>"
                "Orders: %{customdata[1]:,}<extra></extra>"
            ),
        )
    )

    fig.add_trace(
        go.Scatter(
            x=monthly["Date_Label"],
            y=monthly["Profit"],
            name="Monthly Profit",
            mode="lines+markers",
            line={"color": PALETTE["secondary"], "width": 2.5, "dash": "solid", "shape": "spline"},
            marker={"size": 5, "color": PALETTE["secondary"]},
            hovertemplate="<b>%{x|%b %Y}</b><br>Profit: <b>$%{y:,.0f}</b><extra></extra>",
        )
    )

    _base_layout(fig, height=360)
    fig.update_layout(
        hovermode="x unified",
        legend={
            "orientation": "h",
            "yanchor": "bottom",
            "y": 1.02,
            "xanchor": "right",
            "x": 1.0,
            "bgcolor": "rgba(0,0,0,0)",
        },
        xaxis={
            "title": None,
            "showgrid": False,
            "tickformat": "%b %Y",
            "linecolor": PALETTE["grid"],
        },
        yaxis={
            "title": "Amount (USD)",
            "gridcolor": PALETTE["grid"],
            "tickprefix": "$",
            "zeroline": False,
        },
    )
    return fig


def build_regional_performance_chart(df: pd.DataFrame) -> go.Figure:
    """Build a Regional Sales & Profit comparison chart with margin annotations."""
    if df.empty:
        return _empty_figure("Regional Sales Performance")

    regional = (
        df.groupby("Region", as_index=False)
        .agg(
            Sales=("Sales", "sum"),
            Profit=("Profit", "sum"),
            Orders=("Order_ID", "nunique"),
            Customers=("Customer_ID", "nunique"),
        )
        .sort_values("Sales", ascending=False)
    )
    regional["Margin_Pct"] = (regional["Profit"] / regional["Sales"] * 100).round(1)

    fig = go.Figure()
    fig.add_trace(
        go.Bar(
            x=regional["Region"],
            y=regional["Sales"],
            name="Total Sales",
            marker={"color": PALETTE["primary"], "cornerradius": 6},
            text=regional["Sales"].map(lambda v: f"${v/1000:,.0f}K"),
            textposition="outside",
            customdata=regional[["Profit", "Margin_Pct", "Orders", "Customers"]].values,
            hovertemplate=(
                "<b>%{x} Region</b><br>"
                "Sales: <b>$%{y:,.0f}</b><br>"
                "Profit: <b>$%{customdata[0]:,.0f}</b> (%{customdata[1]:.1f}%)<br>"
                "Orders: %{customdata[2]:,} | Customers: %{customdata[3]:,}<extra></extra>"
            ),
        )
    )

    fig.add_trace(
        go.Bar(
            x=regional["Region"],
            y=regional["Profit"],
            name="Total Profit",
            marker={"color": PALETTE["secondary"], "cornerradius": 6},
            text=regional["Margin_Pct"].map(lambda m: f"{m:.1f}%"),
            textposition="outside",
            hovertemplate="<b>%{x} Region</b><br>Profit: <b>$%{y:,.0f}</b><extra></extra>",
        )
    )

    _base_layout(fig, height=360)
    max_val = float(regional["Sales"].max()) if not regional.empty else 100
    fig.update_layout(
        barmode="group",
        bargap=0.28,
        bargroupgap=0.1,
        legend={
            "orientation": "h",
            "yanchor": "bottom",
            "y": 1.02,
            "xanchor": "right",
            "x": 1.0,
        },
        xaxis={"title": None, "showgrid": False, "linecolor": PALETTE["grid"]},
        yaxis={
            "title": "USD",
            "gridcolor": PALETTE["grid"],
            "tickprefix": "$",
            "range": [0, max_val * 1.18],
        },
    )
    return fig


def build_top_products_chart(df: pd.DataFrame, top_n: int = 10) -> go.Figure:
    """Build a horizontal bar chart of Top-Selling Products colored by Category."""
    if df.empty:
        return _empty_figure("Top-Selling Products")

    prod = (
        df.groupby(["Product_Name", "Category"], as_index=False)
        .agg(
            Sales=("Sales", "sum"),
            Profit=("Profit", "sum"),
            Quantity=("Quantity", "sum"),
        )
        .sort_values("Sales", ascending=False)
        .head(top_n)
        .sort_values("Sales", ascending=True)
    )
    prod["Margin_Pct"] = (prod["Profit"] / prod["Sales"] * 100).round(1)
    colors = [PALETTE["cat_colors"].get(cat, PALETTE["primary"]) for cat in prod["Category"]]

    fig = go.Figure(
        go.Bar(
            x=prod["Sales"],
            y=prod["Product_Name"],
            orientation="h",
            marker={"color": colors, "cornerradius": 5},
            text=prod["Sales"].map(lambda v: f"${v/1000:,.1f}K"),
            textposition="outside",
            customdata=prod[["Category", "Profit", "Margin_Pct", "Quantity"]].values,
            hovertemplate=(
                "<b>%{y}</b><br>"
                "Category: %{customdata[0]}<br>"
                "Sales: <b>$%{x:,.0f}</b><br>"
                "Profit: <b>$%{customdata[1]:,.0f}</b> (%{customdata[2]:.1f}%)<br>"
                "Units Sold: %{customdata[3]:,}<extra></extra>"
            ),
        )
    )

    _base_layout(fig, height=380)
    max_sales = float(prod["Sales"].max()) if not prod.empty else 100
    fig.update_layout(
        margin={"l": 195, "r": 50, "t": 20, "b": 40},
        xaxis={
            "title": "Total Sales (USD)",
            "gridcolor": PALETTE["grid"],
            "tickprefix": "$",
            "range": [0, max_sales * 1.18],
        },
        yaxis={"title": None, "showgrid": False},
        showlegend=False,
    )
    return fig


def build_customer_segmentation_chart(df: pd.DataFrame) -> go.Figure:
    """Build a modern Donut Chart for Customer Segmentation with revenue & customer metrics."""
    if df.empty:
        return _empty_figure("Customer Segmentation")

    seg = (
        df.groupby("Customer_Segment", as_index=False)
        .agg(
            Sales=("Sales", "sum"),
            Profit=("Profit", "sum"),
            Orders=("Order_ID", "nunique"),
            Customers=("Customer_ID", "nunique"),
        )
        .sort_values("Sales", ascending=False)
    )
    seg["AOV"] = (seg["Sales"] / seg["Orders"]).round(0)
    total_sales = float(seg["Sales"].sum())

    fig = go.Figure(
        go.Pie(
            labels=seg["Customer_Segment"],
            values=seg["Sales"],
            hole=0.60,
            sort=False,
            marker={
                "colors": PALETTE["segment_colors"][: len(seg)],
                "line": {"color": "#FFFFFF", "width": 2.5},
            },
            textinfo="percent+label",
            textposition="outside",
            customdata=seg[["Profit", "Orders", "Customers", "AOV"]].values,
            hovertemplate=(
                "<b>%{label} Segment</b><br>"
                "Sales: <b>$%{value:,.0f}</b> (%{percent})<br>"
                "Profit: <b>$%{customdata[0]:,.0f}</b><br>"
                "Customers: %{customdata[2]:,} | Orders: %{customdata[1]:,}<br>"
                "Avg Order Value: $%{customdata[3]:,.0f}<extra></extra>"
            ),
        )
    )

    fig.add_annotation(
        text=f"<b>${total_sales/1e6:,.2f}M</b><br><span style='font-size:11px;color:#64748B'>Segment Sales</span>"
        if total_sales >= 1_000_000
        else f"<b>${total_sales/1000:,.0f}K</b><br><span style='font-size:11px;color:#64748B'>Segment Sales</span>",
        x=0.5,
        y=0.5,
        showarrow=False,
        font={"size": 17, "color": "#0F172A", "family": FONT_FAMILY},
    )

    _base_layout(fig, height=360)
    fig.update_layout(
        margin={"l": 20, "r": 20, "t": 30, "b": 36},
        legend={
            "orientation": "h",
            "yanchor": "top",
            "y": -0.04,
            "xanchor": "center",
            "x": 0.5,
        },
    )
    return fig


def build_profit_analysis_chart(df: pd.DataFrame, view_mode: str = "subcategory") -> go.Figure:
    """
    Build the Profit Analysis chart supporting two interactive perspectives:
    - 'subcategory': Profit & Profit Margin % by Sub-Category (bars + margin line)
    - 'discount': Profit vs. Discount % impact across Categories (scatter)
    """
    if df.empty:
        return _empty_figure("Profit Analysis")

    if view_mode == "discount":
        fig = go.Figure()
        for cat in sorted(df["Category"].unique()):
            sub = df[df["Category"] == cat]
            fig.add_trace(
                go.Scatter(
                    x=sub["Discount"] * 100,
                    y=sub["Profit"],
                    mode="markers",
                    name=cat,
                    marker={
                        "size": 8,
                        "opacity": 0.72,
                        "color": PALETTE["cat_colors"].get(cat, PALETTE["primary"]),
                        "line": {"width": 0.8, "color": "#FFFFFF"},
                    },
                    customdata=sub[["Product_Name", "Sales", "Quantity", "Profit_Margin_Pct"]].values,
                    hovertemplate=(
                        "<b>%{customdata[0]}</b><br>"
                        "Discount: %{x:.0f}%<br>"
                        "Sales: $%{customdata[1]:,.0f} | Qty: %{customdata[2]}<br>"
                        "Profit: <b>$%{y:,.2f}</b> (%{customdata[3]:.1f}%)<extra></extra>"
                    ),
                )
            )
        fig.add_hline(y=0, line_dash="dash", line_color=PALETTE["danger"], line_width=1.5)
        _base_layout(fig, height=370)
        fig.update_layout(
            legend={"orientation": "h", "yanchor": "bottom", "y": 1.02, "xanchor": "right", "x": 1.0},
            xaxis={"title": "Discount Applied (%)", "gridcolor": PALETTE["grid"], "ticksuffix": "%"},
            yaxis={"title": "Line-Item Profit (USD)", "gridcolor": PALETTE["grid"], "tickprefix": "$"},
        )
        return fig

    # Default: Sub-Category Profit & Profit Margin %
    subcat = (
        df.groupby(["Sub_Category", "Category"], as_index=False)
        .agg(
            Sales=("Sales", "sum"),
            Profit=("Profit", "sum"),
            Avg_Discount=("Discount", "mean"),
        )
        .sort_values("Profit", ascending=False)
    )
    subcat["Margin_Pct"] = (subcat["Profit"] / subcat["Sales"] * 100).round(1)
    subcat["Avg_Discount_Pct"] = (subcat["Avg_Discount"] * 100).round(1)

    bar_colors = [
        PALETTE["danger"] if p < 0 else (PALETTE["accent"] if m < 12 else PALETTE["secondary"])
        for p, m in zip(subcat["Profit"], subcat["Margin_Pct"])
    ]
    max_profit = float(subcat["Profit"].max()) if not subcat.empty else 100.0
    min_profit = float(subcat["Profit"].min()) if not subcat.empty else 0.0
    min_margin = float(subcat["Margin_Pct"].min()) if not subcat.empty else 0.0
    max_margin = float(subcat["Margin_Pct"].max()) if not subcat.empty else 30.0

    # Place labels inside tall bars so they never collide with the overlaid margin line,
    # and outside short/negative bars for clean readability.
    text_positions = [
        "inside" if p >= max(0.22 * max_profit, 12000) else "outside"
        for p in subcat["Profit"]
    ]
    text_colors = [
        "#FFFFFF" if pos == "inside" else PALETTE["slate"]
        for pos in text_positions
    ]

    fig = make_subplots(specs=[[{"secondary_y": True}]])

    fig.add_trace(
        go.Bar(
            x=subcat["Sub_Category"],
            y=subcat["Profit"],
            name="Total Profit ($)",
            marker={"color": bar_colors, "cornerradius": 6},
            text=subcat["Profit"].map(lambda v: f"-${abs(v)/1000:,.1f}K" if v < 0 else f"${v/1000:,.1f}K"),
            textposition=text_positions,
            insidetextanchor="end",
            textfont={"size": 11, "color": text_colors},
            cliponaxis=False,
            customdata=subcat[["Category", "Sales", "Margin_Pct", "Avg_Discount_Pct"]].values,
            hovertemplate=(
                "<b>%{x}</b> (%{customdata[0]})<br>"
                "Profit: <b>$%{y:,.0f}</b><br>"
                "Sales: $%{customdata[1]:,.0f}<br>"
                "Profit Margin: <b>%{customdata[2]:.1f}%</b><br>"
                "Avg Discount: %{customdata[3]:.1f}%<extra></extra>"
            ),
        ),
        secondary_y=False,
    )

    fig.add_trace(
        go.Scatter(
            x=subcat["Sub_Category"],
            y=subcat["Margin_Pct"],
            name="Profit Margin (%)",
            mode="lines+markers",
            line={"color": "#0F172A", "width": 2.2},
            marker={"size": 7, "color": "#0F172A", "line": {"width": 1.5, "color": "#FFFFFF"}},
            hovertemplate="<b>%{x}</b><br>Profit Margin: <b>%{y:.1f}%</b><extra></extra>",
        ),
        secondary_y=True,
    )

    _base_layout(fig, height=380)
    y1_min = min(-10000.0, min_profit * 4.5) if min_profit < 0 else 0.0
    y2_min = min(-6.0, min_margin * 3.5) if min_margin < 0 else 0.0
    fig.update_layout(
        hovermode="x unified",
        legend={"orientation": "h", "yanchor": "bottom", "y": 1.02, "xanchor": "right", "x": 1.0},
        xaxis={"title": None, "showgrid": False, "linecolor": PALETTE["grid"]},
    )
    fig.update_yaxes(
        title_text="Profit (USD)",
        gridcolor=PALETTE["grid"],
        tickprefix="$",
        range=[y1_min, max(10000.0, max_profit * 1.18)],
        secondary_y=False,
    )
    fig.update_yaxes(
        title_text="Profit Margin (%)",
        showgrid=False,
        ticksuffix="%",
        range=[y2_min, max(45.0, max_margin * 1.28)],
        secondary_y=True,
    )
    return fig
