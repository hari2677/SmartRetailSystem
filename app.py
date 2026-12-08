
import streamlit as st
import pandas as pd
import plotly.express as px

from src.database import initialize_database
from src.product_manager import get_all_products, search_products
from src.sales_manager import get_sales_history, get_sales_summary
from src.analytics import (
    get_daily_sales,
    get_top_products,
    get_category_performance,
    get_inventory_alerts,
)

st.set_page_config(
    page_title="Smart Retail | Business Intelligence",
    page_icon="🛒",
    layout="wide",
)

initialize_database()

# --------------------------------------------------
# DESIGN
# --------------------------------------------------

st.markdown("""
<style>
.stApp {
    background: #F3F6FB;
    color: #17243A;
}
[data-testid="stHeader"] {
    background: rgba(243,246,251,.96);
}
[data-testid="stSidebar"] {
    background: #17243A;
    border-right: 1px solid #263852;
}
[data-testid="stSidebar"] * {
    color: #E2E8F0;
}
[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p {
    color: #94A3B8;
}
[data-testid="stSidebar"] [data-testid="stRadio"] label {
    border-radius: 8px;
    padding: 8px 10px;
    margin: 3px 0;
}
[data-testid="stSidebar"] [data-testid="stRadio"] label:hover {
    background: #263852;
}
.brand {
    color: white;
    font-size: 21px;
    font-weight: 800;
    letter-spacing: .3px;
    margin: 8px 0 2px;
}
.brand-sub {
    color: #94A3B8;
    font-size: 10px;
    font-weight: 700;
    letter-spacing: 1.2px;
    margin-bottom: 28px;
}
.side-label {
    color: #71839F;
    font-size: 10px;
    font-weight: 800;
    letter-spacing: 1.2px;
    margin: 12px 0;
}
.page-title {
    color: #17243A;
    font-size: 28px;
    font-weight: 800;
    line-height: 1.2;
    margin: 4px 0;
}
.page-sub {
    color: #7A8799;
    font-size: 13px;
    margin: 4px 0 18px;
}
.section-title {
    color: #17243A;
    font-size: 17px;
    font-weight: 750;
    margin: 6px 0 12px;
}
.metric-card {
    background: white;
    border: 1px solid #E1E7EF;
    border-radius: 12px;
    padding: 17px 18px;
    min-height: 108px;
    box-shadow: 0 1px 2px #17243A08;
}
.metric-label {
    color: #64748B;
    font-size: 12px;
    font-weight: 600;
    margin-bottom: 9px;
}
.metric-value {
    color: #17243A;
    font-size: 27px;
    font-weight: 800;
    line-height: 1.1;
}
.metric-note {
    color: #94A3B8;
    font-size: 11px;
    margin-top: 7px;
}
div[data-testid="stDataFrame"] {
    border: 1px solid #E1E7EF;
    border-radius: 8px;
    overflow: hidden;
}
div[data-testid="stMetric"] {
    background: white;
    border: 1px solid #E1E7EF;
    border-radius: 10px;
    padding: 12px 14px;
}
input, [data-baseweb="select"] > div {
    border-radius: 7px !important;
}
hr {
    border-color: #E1E7EF;
}
.readonly-notice {
    background: #E8F0FE;
    color: #1E40AF;
    border: 1px solid #C7D9FC;
    padding: 11px 14px;
    border-radius: 9px;
    font-size: 13px;
    margin-bottom: 18px;
}
.footer {
    color: #94A3B8;
    font-size: 11px;
    text-align: center;
    padding: 12px 0;
}
@media(max-width:700px) {
    .page-title {
        font-size: 23px;
    }
    .metric-card {
        min-height: 92px;
        padding: 13px;
    }
    .metric-value {
        font-size: 23px;
    }
}
</style>
""", unsafe_allow_html=True)


# --------------------------------------------------
# REUSABLE FUNCTIONS
# --------------------------------------------------

def header(title, subtitle):
    st.markdown(
        f'<div class="page-title">{title}</div>'
        f'<div class="page-sub">{subtitle}</div>',
        unsafe_allow_html=True,
    )


def metric(label, value, note=""):
    st.markdown(
        f'<div class="metric-card">'
        f'<div class="metric-label">{label}</div>'
        f'<div class="metric-value">{value}</div>'
        f'<div class="metric-note">{note}</div>'
        f'</div>',
        unsafe_allow_html=True,
    )


def section(title):
    st.markdown(
        f'<div class="section-title">{title}</div>',
        unsafe_allow_html=True,
    )


def euros(value):
    return f"€{float(value):,.2f}"


def product_frame(rows):
    return pd.DataFrame(
        rows,
        columns=[
            "ID",
            "Product Name",
            "Category",
            "Purchase Price (€)",
            "Selling Price (€)",
            "Current Stock",
            "Reorder Level",
        ],
    )


def sales_frame(rows):
    return pd.DataFrame(
        rows,
        columns=[
            "Sale ID",
            "Transaction ID",
            "Product",
            "Quantity",
            "Unit Price",
            "Unit Cost",
            "Revenue",
            "Gross Profit",
            "Sale Date",
        ],
    )


# --------------------------------------------------
# SIDEBAR
# --------------------------------------------------

with st.sidebar:
    st.markdown(
        '<div class="brand">◆ SMART RETAIL</div>'
        '<div class="brand-sub">BUSINESS MANAGEMENT</div>',
        unsafe_allow_html=True,
    )

    st.markdown(
        '<div class="side-label">MAIN MENU</div>',
        unsafe_allow_html=True,
    )

    page = st.radio(
        "Navigation",
        ["Dashboard", "Products", "Sales History", "Analytics"],
        label_visibility="collapsed",
    )

    st.divider()

    st.markdown(
        """
        <div style="color:#8190A6;font-size:11px;line-height:1.7;padding:8px 4px">
        <b>SMART RETAIL SYSTEM</b><br>
        Business Informatics Project<br>
        Version 1.0
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.caption("● PUBLIC DEMO · READ ONLY")


# --------------------------------------------------
# READ-ONLY NOTICE
# --------------------------------------------------

st.markdown(
    '<div class="readonly-notice">'
    '🔒 <b>Public demonstration mode:</b> '
    'You can explore business data and analytics. '
    'Editing products and recording sales are disabled.'
    '</div>',
    unsafe_allow_html=True,
)


# --------------------------------------------------
# DASHBOARD
# --------------------------------------------------

if page == "Dashboard":

    header(
        "Business Overview",
        "Retail Business Intelligence",
    )

    products = get_all_products()
    revenue, cost, units, profit = get_sales_summary()
    history = get_sales_history()

    low = [p for p in products if int(p[5]) <= int(p[6])]

    cols = st.columns(4)

    dashboard_metrics = [
        ("Total Products", len(products), "Products in inventory"),
        ("Total Revenue", euros(revenue), "Lifetime sales revenue"),
        ("Gross Profit", euros(profit), "Revenue less recorded cost"),
        ("Low Stock Items", len(low), "At or below reorder level"),
    ]

    for col, (label, value, note) in zip(cols, dashboard_metrics):
        with col:
            metric(label, value, note)

    st.divider()

    left, right = st.columns([1.55, 1])

    with left:
        section("Sales Performance")

        a, b, c = st.columns(3)
        a.metric("Units Sold", int(units))
        b.metric("Total Cost", euros(cost))
        c.metric("Gross Profit", euros(profit))

        section("Recent Sales Transactions")

        if history:
            df = sales_frame(history[:5])

            st.dataframe(
                df[
                    [
                        "Transaction ID",
                        "Product",
                        "Quantity",
                        "Revenue",
                        "Sale Date",
                    ]
                ],
                use_container_width=True,
                hide_index=True,
            )
        else:
            st.info("No sales transactions recorded yet.")

    with right:
        section("Inventory Alerts")

        if low:
            st.warning(f"{len(low)} product(s) need attention.")

            st.dataframe(
                product_frame(low)[
                    [
                        "Product Name",
                        "Current Stock",
                        "Reorder Level",
                    ]
                ],
                use_container_width=True,
                hide_index=True,
            )
        else:
            st.success("All products have sufficient stock.")

        section("Inventory Overview")

        st.metric("Products in catalogue", len(products))
        st.metric(
            "Total units in stock",
            sum(int(p[5]) for p in products),
        )

    if st.button("Refresh Dashboard"):
        st.rerun()


# --------------------------------------------------
# PRODUCTS - VIEW ONLY
# --------------------------------------------------

elif page == "Products":

    header(
        "Product Catalogue",
        "Explore products, categories, prices and stock levels.",
    )

    products = get_all_products()
    low = [p for p in products if int(p[5]) <= int(p[6])]

    a, b = st.columns(2)

    with a:
        metric(
            "Total Products",
            len(products),
            "Products in catalogue",
        )

    with b:
        metric(
            "Low Stock Products",
            len(low),
            "Reorder attention required",
        )

    st.divider()

    section("Inventory Catalogue")

    c1, c2 = st.columns([2, 1])

    keyword = c1.text_input(
        "Search products",
        placeholder="Search by product name...",
    )

    categories = sorted(set(str(p[2]) for p in products))

    category = c2.selectbox(
        "Category",
        ["All Categories"] + categories,
    )

    filtered = (
        search_products(keyword)
        if keyword.strip()
        else get_all_products()
    )

    if category != "All Categories":
        filtered = [
            p for p in filtered
            if str(p[2]) == category
        ]

    if filtered:
        df = product_frame(filtered)

        df["Status"] = df.apply(
            lambda r: (
                "Low Stock"
                if r["Current Stock"] <= r["Reorder Level"]
                else "In Stock"
            ),
            axis=1,
        )

        st.dataframe(
            df,
            use_container_width=True,
            hide_index=True,
        )

        st.caption(
            f"Showing {len(filtered)} of {len(products)} products."
        )
    else:
        st.info("No matching products found.")

    st.divider()

    section("Stock Summary")

    total_stock = sum(int(p[5]) for p in products)
    st.metric("Total units currently in stock", total_stock)


# --------------------------------------------------
# SALES HISTORY - VIEW ONLY
# --------------------------------------------------

elif page == "Sales History":

    header(
        "Sales History",
        "Explore recorded transactions and sales performance.",
    )

    revenue, cost, units, profit = get_sales_summary()
    history = get_sales_history()

    transactions = len(set(str(s[1]) for s in history))

    cols = st.columns(4)

    sales_metrics = [
        ("Total Revenue", euros(revenue)),
        ("Gross Profit", euros(profit)),
        ("Units Sold", int(units)),
        ("Transactions", transactions),
    ]

    for col, (label, value) in zip(cols, sales_metrics):
        with col:
            metric(label, value)

    st.divider()

    section("Recorded Transactions")

    if history:
        df = sales_frame(history)

        st.dataframe(
            df[
                [
                    "Sale ID",
                    "Transaction ID",
                    "Product",
                    "Quantity",
                    "Unit Price",
                    "Revenue",
                    "Gross Profit",
                    "Sale Date",
                ]
            ],
            use_container_width=True,
            hide_index=True,
        )

        st.caption(f"{len(history)} recorded sales entries.")
    else:
        st.info("No sales transactions recorded yet.")


# --------------------------------------------------
# ANALYTICS
# --------------------------------------------------

elif page == "Analytics":

    header(
        "Performance Overview",
        "Monitor revenue, profitability and inventory.",
    )

    revenue, cost, units, profit = get_sales_summary()
    products = get_all_products()
    alerts = get_inventory_alerts()

    cols = st.columns(4)

    analytics_metrics = [
        ("Total Products", len(products)),
        ("Total Revenue", euros(revenue)),
        ("Gross Profit", euros(profit)),
        ("Low Stock Items", len(alerts)),
    ]

    for col, (label, value) in zip(cols, analytics_metrics):
        with col:
            metric(label, value)

    st.divider()

    section("Daily Sales Performance")

    daily = get_daily_sales()

    if not daily.empty:
        daily = daily.copy()
        daily["date"] = daily["date"].astype(str)

        fig = px.line(
            daily,
            x="date",
            y=["revenue", "profit"],
            markers=True,
            labels={
                "date": "Date",
                "value": "Amount (€)",
                "variable": "Metric",
            },
            color_discrete_sequence=[
                "#2563EB",
                "#16A34A",
            ],
        )

        fig.update_layout(
            paper_bgcolor="white",
            plot_bgcolor="white",
            margin=dict(l=12, r=12, t=20, b=12),
            legend_title_text="",
            font=dict(color="#34445C"),
        )

        fig.update_xaxes(showgrid=False)
        fig.update_yaxes(
            gridcolor="#E8EDF4",
            title="Amount (€)",
        )

        st.plotly_chart(
            fig,
            use_container_width=True,
        )
    else:
        st.info("No sales data available yet.")

    st.divider()

    left, right = st.columns(2)

    with left:
        section("Best-Selling Products")

        top = get_top_products()

        if not top.empty:
            chart = top.head(7).sort_values(
                "units_sold",
                ascending=True,
            )

            fig = px.bar(
                chart,
                x="units_sold",
                y="product_name",
                orientation="h",
                labels={
                    "units_sold": "Units Sold",
                    "product_name": "Product",
                },
                color_discrete_sequence=["#2563EB"],
            )

            fig.update_layout(
                paper_bgcolor="white",
                plot_bgcolor="white",
                margin=dict(l=8, r=8, t=12, b=8),
                showlegend=False,
            )

            fig.update_xaxes(gridcolor="#E8EDF4")
            fig.update_yaxes(title="")

            st.plotly_chart(
                fig,
                use_container_width=True,
            )

            st.dataframe(
                top,
                use_container_width=True,
                hide_index=True,
            )
        else:
            st.info("No product sales available yet.")

    with right:
        section("Revenue by Category")

        category = get_category_performance()

        if not category.empty:
            valid = category[category["revenue"] > 0]

            if not valid.empty:
                fig = px.pie(
                    valid,
                    names="category",
                    values="revenue",
                    hole=0.48,
                    color_discrete_sequence=[
                        "#2563EB",
                        "#16A34A",
                        "#F59E0B",
                        "#64748B",
                        "#8B5CF6",
                    ],
                )

                fig.update_layout(
                    paper_bgcolor="white",
                    margin=dict(l=8, r=8, t=12, b=8),
                    legend_title_text="",
                )

                st.plotly_chart(
                    fig,
                    use_container_width=True,
                )

            st.dataframe(
                category,
                use_container_width=True,
                hide_index=True,
            )
        else:
            st.info("No category sales available yet.")

    st.divider()

    section("Inventory Reorder Alerts")

    if not alerts.empty:
        st.warning(
            f"{len(alerts)} product(s) are at or below their reorder level."
        )

        st.dataframe(
            alerts,
            use_container_width=True,
            hide_index=True,
        )
    else:
        st.success("All products have sufficient stock.")

    section("Business Insights")

    if not category.empty:
        best = category.loc[category["revenue"].idxmax()]
        profitable = category.loc[category["profit"].idxmax()]

        c1, c2 = st.columns(2)

        c1.metric(
            "Top Revenue Category",
            str(best["category"]),
            euros(best["revenue"]),
        )

        c2.metric(
            "Most Profitable Category",
            str(profitable["category"]),
            euros(profitable["profit"]),
        )


# --------------------------------------------------
# FOOTER
# --------------------------------------------------

st.divider()

st.markdown(
    '<div class="footer">'
    'SMART RETAIL BUSINESS MANAGEMENT SYSTEM · '
    'BUSINESS INFORMATICS PORTFOLIO PROJECT · '
    'PUBLIC READ-ONLY DEMONSTRATION'
    '</div>',
    unsafe_allow_html=True,
)
