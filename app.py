"""
Business Intelligence Dashboard (Plotly Dash Application)
Week 4 Internship Assignment - Interactive Executive Sales & Profit Analytics.
"""

from __future__ import annotations

from dash import Dash, Input, Output, callback, dcc, html

from charts import (
    build_customer_segmentation_chart,
    build_monthly_trend_chart,
    build_profit_analysis_chart,
    build_regional_performance_chart,
    build_top_products_chart,
)
from data_loader import compute_kpis, filter_sales_data, load_sales_data


df_master = load_sales_data()

MIN_DATE = df_master["Order_Date"].min().date()
MAX_DATE = df_master["Order_Date"].max().date()
REGION_OPTIONS = [{"label": r, "value": r} for r in sorted(df_master["Region"].unique())]
CATEGORY_OPTIONS = [{"label": c, "value": c} for c in sorted(df_master["Category"].unique())]

app = Dash(
    __name__,
    title="Business Intelligence Dashboard",
    meta_tags=[{"name": "viewport", "content": "width=device-width, initial-scale=1"}],
)
server = app.server


def _kpi_card(card_class: str, title: str, badge: str, value_id: str, subtext_id: str) -> html.Div:
    return html.Div(
        className=f"kpi-card {card_class}",
        children=[
            html.Div(
                className="kpi-top-row",
                children=[
                    html.Span(title, className="kpi-label"),
                    html.Span(badge, className="kpi-badge"),
                ],
            ),
            html.Div(id=value_id, className="kpi-value"),
            html.Div(id=subtext_id, className="kpi-subtext"),
        ],
    )


app.layout = html.Div(
    className="dashboard-shell",
    children=[
        # Executive Header
        html.Header(
            className="hero-header",
            children=[
                html.Div(
                    children=[
                        html.Div("Week 4 Internship Assignment · Executive Analytics", className="hero-eyebrow"),
                        html.H1("Business Intelligence Dashboard", className="hero-title"),
                        html.P(
                            "Interactive sales, profitability, regional performance, and customer segmentation analytics.",
                            className="hero-subtitle",
                        ),
                    ]
                ),
                html.Div(id="active-scope-pill", className="hero-status-pill"),
            ],
        ),
        # Interactive Filter Bar
        html.Section(
            className="filter-bar",
            children=[
                html.Div(
                    className="filter-group",
                    children=[
                        html.Label("Order Date Range", className="filter-label"),
                        dcc.DatePickerRange(
                            id="date-filter",
                            min_date_allowed=MIN_DATE,
                            max_date_allowed=MAX_DATE,
                            start_date=MIN_DATE,
                            end_date=MAX_DATE,
                            display_format="YYYY-MM-DD",
                        ),
                    ],
                ),
                html.Div(
                    className="filter-group",
                    children=[
                        html.Label("Region", className="filter-label"),
                        dcc.Dropdown(
                            id="region-filter",
                            options=REGION_OPTIONS,
                            value=[],
                            multi=True,
                            placeholder="All Regions",
                        ),
                    ],
                ),
                html.Div(
                    className="filter-group",
                    children=[
                        html.Label("Product Category", className="filter-label"),
                        dcc.Dropdown(
                            id="category-filter",
                            options=CATEGORY_OPTIONS,
                            value=[],
                            multi=True,
                            placeholder="All Categories",
                        ),
                    ],
                ),
                html.Button("Reset Filters", id="reset-filters-btn", n_clicks=0, className="reset-btn"),
            ],
        ),
        # 4 Executive KPI Cards
        html.Section(
            className="kpi-grid",
            children=[
                _kpi_card("kpi-sales", "Total Sales", "Revenue", "kpi-total-sales", "kpi-sales-sub"),
                _kpi_card("kpi-profit", "Total Profit", "Net Margin", "kpi-total-profit", "kpi-profit-sub"),
                _kpi_card("kpi-orders", "Total Orders", "Fulfillment", "kpi-total-orders", "kpi-orders-sub"),
                _kpi_card("kpi-customers", "Customers", "Active Base", "kpi-total-customers", "kpi-customers-sub"),
            ],
        ),
        # Interactive Visualizations Grid
        html.Main(
            className="charts-grid",
            children=[
                # 1. Monthly Sales Trends (8 cols)
                html.Div(
                    className="chart-card span-8",
                    children=[
                        html.Div(
                            className="card-header",
                            children=[
                                html.Div(
                                    children=[
                                        html.H3("Monthly Sales & Profit Trends", className="card-title"),
                                        html.P(
                                            "Chronological revenue growth, seasonality peaks, and monthly net profit trajectory.",
                                            className="card-subtitle",
                                        ),
                                    ]
                                ),
                            ],
                        ),
                        dcc.Graph(id="monthly-trend-chart", config={"displayModeBar": False}),
                    ],
                ),
                # 2. Customer Segmentation (4 cols)
                html.Div(
                    className="chart-card span-4",
                    children=[
                        html.Div(
                            className="card-header",
                            children=[
                                html.Div(
                                    children=[
                                        html.H3("Customer Segmentation", className="card-title"),
                                        html.P(
                                            "Revenue contribution across Consumer, Corporate, and Home Office tiers.",
                                            className="card-subtitle",
                                        ),
                                    ]
                                ),
                            ],
                        ),
                        dcc.Graph(id="customer-seg-chart", config={"displayModeBar": False}),
                    ],
                ),
                # 3. Regional Sales Performance (6 cols)
                html.Div(
                    className="chart-card span-6",
                    children=[
                        html.Div(
                            className="card-header",
                            children=[
                                html.Div(
                                    children=[
                                        html.H3("Regional Sales Performance", className="card-title"),
                                        html.P(
                                            "Sales vs. profit comparison across territories with profit margin labels.",
                                            className="card-subtitle",
                                        ),
                                    ]
                                ),
                            ],
                        ),
                        dcc.Graph(id="regional-chart", config={"displayModeBar": False}),
                    ],
                ),
                # 4. Top-Selling Products (6 cols)
                html.Div(
                    className="chart-card span-6",
                    children=[
                        html.Div(
                            className="card-header",
                            children=[
                                html.Div(
                                    children=[
                                        html.H3("Top-Selling Products", className="card-title"),
                                        html.P(
                                            "Top 10 revenue-generating SKUs color-coded by product category.",
                                            className="card-subtitle",
                                        ),
                                    ]
                                ),
                                html.Div(
                                    className="category-legend-pills",
                                    children=[
                                        html.Span([html.Span(className="legend-dot", style={"backgroundColor": "#2563EB"}), "Technology"]),
                                        html.Span([html.Span(className="legend-dot", style={"backgroundColor": "#F59E0B"}), "Furniture"]),
                                        html.Span([html.Span(className="legend-dot", style={"backgroundColor": "#0D9488"}), "Office Supplies"]),
                                    ],
                                ),
                            ],
                        ),
                        dcc.Graph(id="top-products-chart", config={"displayModeBar": False}),
                    ],
                ),
                # 5. Profit Analysis (12 cols)
                html.Div(
                    className="chart-card span-12",
                    children=[
                        html.Div(
                            className="card-header",
                            children=[
                                html.Div(
                                    children=[
                                        html.H3("Profitability & Margin Analysis", className="card-title"),
                                        html.P(
                                            "Identify high-margin drivers versus discount-sensitive or low-margin lines.",
                                            className="card-subtitle",
                                        ),
                                    ]
                                ),
                                dcc.RadioItems(
                                    id="profit-view-toggle",
                                    className="profit-toggle",
                                    options=[
                                        {"label": "By Sub-Category", "value": "subcategory"},
                                        {"label": "Profit vs. Discount", "value": "discount"},
                                    ],
                                    value="subcategory",
                                    inline=True,
                                ),
                            ],
                        ),
                        dcc.Graph(id="profit-analysis-chart", config={"displayModeBar": False}),
                    ],
                ),
            ],
        ),
        # Footer
        html.Footer(
            className="dashboard-footer",
            children=[
                html.Span("Built with Python, Pandas & Plotly Dash · Source: Dataset/cleaned_business_sales.csv"),
                html.Span("Use the filters above to slice all KPIs and charts dynamically."),
            ],
        ),
    ],
)


@callback(
    Output("date-filter", "start_date"),
    Output("date-filter", "end_date"),
    Output("region-filter", "value"),
    Output("category-filter", "value"),
    Input("reset-filters-btn", "n_clicks"),
    prevent_initial_call=True,
)
def reset_all_filters(_n_clicks: int):
    return MIN_DATE, MAX_DATE, [], []


@callback(
    Output("kpi-total-sales", "children"),
    Output("kpi-sales-sub", "children"),
    Output("kpi-total-profit", "children"),
    Output("kpi-profit-sub", "children"),
    Output("kpi-total-orders", "children"),
    Output("kpi-orders-sub", "children"),
    Output("kpi-total-customers", "children"),
    Output("kpi-customers-sub", "children"),
    Output("active-scope-pill", "children"),
    Output("monthly-trend-chart", "figure"),
    Output("regional-chart", "figure"),
    Output("top-products-chart", "figure"),
    Output("customer-seg-chart", "figure"),
    Output("profit-analysis-chart", "figure"),
    Input("date-filter", "start_date"),
    Input("date-filter", "end_date"),
    Input("region-filter", "value"),
    Input("category-filter", "value"),
    Input("profit-view-toggle", "value"),
)
def update_dashboard(start_date, end_date, regions, categories, profit_view):
    filtered = filter_sales_data(
        df_master,
        start_date=start_date,
        end_date=end_date,
        regions=regions,
        categories=categories,
    )
    kpis = compute_kpis(filtered)

    sales_str = f"${kpis['total_sales']:,.0f}"
    sales_sub = f"Avg Order Value: ${kpis['avg_order_value']:,.0f}"

    profit_str = f"${kpis['total_profit']:,.0f}"
    profit_sub = f"Overall Margin: {kpis['profit_margin_pct']:.1f}%"

    orders_str = f"{kpis['total_orders']:,}"
    orders_sub = f"{kpis['total_units']:,} units · Avg {kpis['avg_shipping_days']:.1f}d ship"

    customers_str = f"{kpis['total_customers']:,}"
    orders_per_cust = (kpis["total_orders"] / kpis["total_customers"]) if kpis["total_customers"] else 0.0
    customers_sub = f"{orders_per_cust:.2f} orders per customer"

    reg_label = ", ".join(regions) if regions else "All Regions"
    cat_label = ", ".join(categories) if categories else "All Categories"
    scope_pill = f"Showing {len(filtered):,} line items · {reg_label} · {cat_label}"

    return (
        sales_str,
        sales_sub,
        profit_str,
        profit_sub,
        orders_str,
        orders_sub,
        customers_str,
        customers_sub,
        scope_pill,
        build_monthly_trend_chart(filtered),
        build_regional_performance_chart(filtered),
        build_top_products_chart(filtered),
        build_customer_segmentation_chart(filtered),
        build_profit_analysis_chart(filtered, view_mode=profit_view or "subcategory"),
    )


if __name__ == "__main__":
    app.run(debug=False, host="127.0.0.1", port=8050)
