
import streamlit as st
import pandas as pd
import plotly.express as px

from src.analytics import (
    get_daily_sales,
    get_top_products,
    get_category_performance,
    get_inventory_alerts
)

from src.database import initialize_database
from src.product_manager import (
    add_product,
    get_all_products,
    update_product,
    delete_product,
    search_products
)
from src.sales_manager import (
    record_sale,
    get_sales_history,
    get_sales_summary
)


# ==========================================
# 1. APPLICATION CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="Smart Retail Management",
    page_icon="🛒",
    layout="wide"
)

initialize_database()

st.title("🛒 Smart Retail Business Management System")
st.caption("Business Analytics | Product Management | Sales Management")


# ==========================================
# 2. SIDEBAR NAVIGATION
# ==========================================

menu = st.sidebar.radio(
    "Navigation",
    [
        "Dashboard",
        "Product Management",
        "Sales Management",
        "Business Analytics"
    ]
)

st.sidebar.divider()
st.sidebar.info("Smart Retail System | Portfolio Project")


# ==========================================
# 3. DASHBOARD
# ==========================================

if menu == "Dashboard":

    st.header("Business Overview")

    products = get_all_products()
    revenue, cost, units, profit = get_sales_summary()

    if products:

        df = pd.DataFrame(products, columns=[
            "ID",
            "Product",
            "Category",
            "Purchase Price",
            "Selling Price",
            "Stock",
            "Reorder Level"
        ])

        low_stock = df[
            df["Stock"] <= df["Reorder Level"]
        ]

        col1, col2, col3, col4 = st.columns(4)

        col1.metric("Total Products", len(df))
        col2.metric("Total Revenue", f"€{revenue:.2f}")
        col3.metric("Gross Profit", f"€{profit:.2f}")
        col4.metric("Low Stock Items", len(low_stock))

        st.divider()

        st.subheader("Inventory Overview")

        st.dataframe(
            df,
            use_container_width=True,
            hide_index=True
        )

        st.subheader("Inventory Alerts")

        if not low_stock.empty:

            st.warning("Some products require restocking.")

            st.dataframe(
                low_stock,
                use_container_width=True,
                hide_index=True
            )

        else:

            st.success("All products have sufficient stock.")

        st.subheader("Sales Overview")

        col1, col2 = st.columns(2)

        col1.metric("Units Sold", int(units))
        col2.metric("Total Cost of Goods Sold", f"€{cost:.2f}")

    else:

        st.info("No products available. Add products to get started.")


# ==========================================
# 4. PRODUCT MANAGEMENT
# ==========================================

elif menu == "Product Management":

    st.header("Product Management")

    tab1, tab2, tab3, tab4 = st.tabs([
        "View Products",
        "Add Product",
        "Edit Product",
        "Delete Product"
    ])

    # --------------------------------------
    # VIEW PRODUCTS
    # --------------------------------------

    with tab1:

        st.subheader("Available Products")

        keyword = st.text_input("Search product by name")

        if keyword:
            products = search_products(keyword)
        else:
            products = get_all_products()

        if products:

            df = pd.DataFrame(products, columns=[
                "ID",
                "Product",
                "Category",
                "Purchase Price",
                "Selling Price",
                "Stock",
                "Reorder Level"
            ])

            st.dataframe(
                df,
                use_container_width=True,
                hide_index=True
            )

        else:

            st.info("No matching products found.")

    # --------------------------------------
    # ADD PRODUCT
    # --------------------------------------

    with tab2:

        st.subheader("Add New Product")

        with st.form("add_product_form"):

            name = st.text_input("Product Name")

            category = st.selectbox(
                "Category",
                [
                    "Dairy",
                    "Bakery",
                    "Grocery",
                    "Fruits",
                    "Beverages",
                    "Snacks",
                    "Household",
                    "Other"
                ]
            )

            purchase_price = st.number_input(
                "Purchase Price (€)",
                min_value=0.01,
                value=1.00
            )

            selling_price = st.number_input(
                "Selling Price (€)",
                min_value=0.01,
                value=1.50
            )

            stock = st.number_input(
                "Available Stock",
                min_value=0,
                value=10,
                step=1
            )

            reorder = st.number_input(
                "Reorder Level",
                min_value=0,
                value=5,
                step=1
            )

            submitted = st.form_submit_button("Add Product")

            if submitted:

                if not name.strip():

                    st.error("Please enter a product name.")

                elif selling_price < purchase_price:

                    st.error(
                        "Selling price cannot be lower "
                        "than purchase price."
                    )

                else:

                    add_product(
                        name.strip(),
                        category,
                        purchase_price,
                        selling_price,
                        stock,
                        reorder
                    )

                    st.success("Product added successfully!")
                    st.rerun()

    # --------------------------------------
    # EDIT PRODUCT
    # --------------------------------------

    with tab3:

        st.subheader("Edit Existing Product")

        products = get_all_products()

        if products:

            product_options = {
                f"{p[0]} - {p[1]}": p
                for p in products
            }

            selected = st.selectbox(
                "Select Product",
                list(product_options.keys()),
                key="edit_product"
            )

            p = product_options[selected]

            categories = [
                "Dairy",
                "Bakery",
                "Grocery",
                "Fruits",
                "Beverages",
                "Snacks",
                "Household",
                "Other"
            ]

            with st.form("edit_product_form"):

                name = st.text_input(
                    "Product Name",
                    value=p[1]
                )

                category = st.selectbox(
                    "Category",
                    categories,
                    index=(
                        categories.index(p[2])
                        if p[2] in categories else 7
                    )
                )

                purchase = st.number_input(
                    "Purchase Price (€)",
                    min_value=0.01,
                    value=float(p[3])
                )

                selling = st.number_input(
                    "Selling Price (€)",
                    min_value=0.01,
                    value=float(p[4])
                )

                stock = st.number_input(
                    "Available Stock",
                    min_value=0,
                    value=int(p[5]),
                    step=1
                )

                reorder = st.number_input(
                    "Reorder Level",
                    min_value=0,
                    value=int(p[6]),
                    step=1
                )

                updated = st.form_submit_button("Update Product")

                if updated:

                    if not name.strip():

                        st.error("Product name is required.")

                    elif selling < purchase:

                        st.error(
                            "Selling price cannot be lower "
                            "than purchase price."
                        )

                    else:

                        update_product(
                            p[0],
                            name.strip(),
                            category,
                            purchase,
                            selling,
                            stock,
                            reorder
                        )

                        st.success("Product updated successfully!")
                        st.rerun()

        else:

            st.info("No products available to edit.")

    # --------------------------------------
    # DELETE PRODUCT
    # --------------------------------------

    with tab4:

        st.subheader("Delete Product")

        products = get_all_products()

        if products:

            delete_options = {
                f"{p[0]} - {p[1]}": p[0]
                for p in products
            }

            selected_delete = st.selectbox(
                "Select Product",
                list(delete_options.keys()),
                key="delete_product"
            )

            confirm = st.checkbox(
                "I confirm that I want to delete this product."
            )

            if st.button("Delete Product", type="primary"):
                 if confirm:
                    try:
                        delete_product(delete_options[selected_delete])
                        st.success("Product deleted successfully!")
                        st.rerun()
                    except ValueError as error:
                        st.error(str(error))
            else:
                 st.warning("Please confirm before deleting.") 
                

# ==========================================
# 5. SALES MANAGEMENT
# ==========================================

elif menu == "Sales Management":

    st.header("Sales Management")

    st.caption(
        "Record customer purchases, process transactions "
        "and monitor sales performance."
    )

    products = get_all_products()

    if "shopping_cart" not in st.session_state:
        st.session_state.shopping_cart = []

    # --------------------------------------
    # CREATE NEW SALE
    # --------------------------------------

    st.subheader("Create a New Sale")

    available_products = [
        p for p in products if p[5] > 0
    ]

    if available_products:

        product_options = {
            f"{p[1]} | Stock: {p[5]} | €{p[4]:.2f}": p
            for p in available_products
        }

        with st.form("add_to_cart_form"):

            selected = st.selectbox(
                "Select Product",
                list(product_options.keys())
            )

            quantity = st.number_input(
                "Quantity",
                min_value=1,
                value=1,
                step=1
            )

            add_to_cart = st.form_submit_button("Add to Cart")

            if add_to_cart:

                product = product_options[selected]

                existing_quantity = sum(
                    item["quantity"]
                    for item in st.session_state.shopping_cart
                    if item["product_id"] == product[0]
                )

                if existing_quantity + quantity > product[5]:

                    st.error(
                        f"Insufficient stock. Available: {product[5]}"
                    )

                else:

                    existing_item = next(
                        (
                            item for item in st.session_state.shopping_cart
                            if item["product_id"] == product[0]
                        ),
                        None
                    )

                    if existing_item:

                        existing_item["quantity"] += int(quantity)

                    else:

                        st.session_state.shopping_cart.append({
                            "product_id": product[0],
                            "product_name": product[1],
                            "quantity": int(quantity),
                            "unit_price": product[4]
                        })

                    st.success("Product added to cart!")
                    st.rerun()

    else:

        st.info("No products currently available for sale.")

    # --------------------------------------
    # SHOPPING CART
    # --------------------------------------

    st.divider()
    st.subheader("Shopping Cart")

    cart = st.session_state.shopping_cart

    if cart:

        cart_data = []

        for item in cart:

            cart_data.append({
                "Product": item["product_name"],
                "Quantity": item["quantity"],
                "Unit Price": item["unit_price"],
                "Subtotal": (
                    item["quantity"] * item["unit_price"]
                )
            })

        cart_df = pd.DataFrame(cart_data)

        st.dataframe(
            cart_df,
            use_container_width=True,
            hide_index=True
        )

        total = sum(
            item["quantity"] * item["unit_price"]
            for item in cart
        )

        st.metric("Total Cart Value", f"€{total:.2f}")

        col1, col2 = st.columns(2)

        with col1:

            if st.button("Complete Sale", type="primary"):

                try:

                    transaction_id = record_sale(cart)

                    st.session_state.shopping_cart = []

                    st.success(
                        f"Sale completed successfully! "
                        f"Transaction ID: {transaction_id}"
                    )

                    st.rerun()

                except (ValueError, KeyError) as error:

                    st.error(str(error))

                except Exception as error:

                    st.error(f"Transaction failed: {error}")

        with col2:

            if st.button("Clear Cart"):

                st.session_state.shopping_cart = []
                st.rerun()

    else:

        st.info("Your shopping cart is currently empty.")

    # --------------------------------------
    # SALES PERFORMANCE
    # --------------------------------------

    st.divider()
    st.subheader("Sales Performance")

    revenue, cost, units, profit = get_sales_summary()

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Total Revenue", f"€{revenue:.2f}")
    col2.metric("Total Cost", f"€{cost:.2f}")
    col3.metric("Units Sold", int(units))
    col4.metric("Gross Profit", f"€{profit:.2f}")

    # --------------------------------------
    # TRANSACTION HISTORY
    # --------------------------------------

    st.divider()
    st.subheader("Sales Transaction History")

    history = get_sales_history()

    if history:

        history_df = pd.DataFrame(history, columns=[
            "Sale ID",
            "Transaction ID",
            "Product",
            "Quantity",
            "Unit Price",
            "Unit Cost",
            "Revenue",
            "Gross Profit",
            "Sale Date"
        ])

        st.dataframe(
            history_df,
            use_container_width=True,
            hide_index=True
        )

    else:

        st.info("No sales transactions recorded yet.")


elif menu == "Business Analytics":

    st.header("📊 Business Analytics Dashboard")
    st.caption("Sales insights and inventory decision support")

    # 1. Daily Sales Trend
    st.subheader("Daily Revenue and Profit Trend")

    daily_df = get_daily_sales()

    if not daily_df.empty:
        fig = px.line(
            daily_df,
            x="sale_day",
            y=["revenue", "profit"],
            markers=True,
            title="Daily Revenue vs Gross Profit",
            labels={
                "sale_day": "Date",
                "value": "Amount (€)",
                "variable": "Metric"
            }
        )
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("No sales data available yet.")

    st.divider()

    # 2. Top Selling Products
    st.subheader("Best-Selling Products")

    top_df = get_top_products()

    if not top_df.empty:
        fig = px.bar(
            top_df,
            x="product_name",
            y="units_sold",
            color="units_sold",
            title="Products Ranked by Units Sold",
            labels={
                "product_name": "Product",
                "units_sold": "Units Sold"
            }
        )
        st.plotly_chart(fig, use_container_width=True)
        st.dataframe(top_df, use_container_width=True, hide_index=True)
    else:
        st.info("No product sales available yet.")

    st.divider()

    # 3. Category Performance
    st.subheader("Sales Performance by Category")

    category_df = get_category_performance()

    if not category_df.empty:
        fig = px.pie(
            category_df,
            names="category",
            values="revenue",
            title="Revenue Share by Category",
            hole=0.4
        )
        st.plotly_chart(fig, use_container_width=True)
        st.dataframe(category_df, use_container_width=True, hide_index=True)
    else:
        st.info("No category sales available yet.")

    st.divider()

    # 4. Inventory Alerts
    st.subheader("⚠️ Inventory Reorder Alerts")

    alerts_df = get_inventory_alerts()

    if not alerts_df.empty:
        st.warning(
            f"{len(alerts_df)} products are at or below their reorder level."
        )
        st.dataframe(alerts_df, use_container_width=True, hide_index=True)
    else:
        st.success("All products have sufficient stock.")

    st.divider()

    # 5. Business Insights
    st.subheader("Business Insights")

    if not category_df.empty:
        best_category = category_df.loc[
            category_df["revenue"].idxmax()
        ]

        most_profitable = category_df.loc[
            category_df["profit"].idxmax()
        ]

        col1, col2 = st.columns(2)

        col1.metric(
            "Top Revenue Category",
            best_category["category"],
            f"€{best_category['revenue']:.2f}"
        )

        col2.metric(
            "Most Profitable Category",
            most_profitable["category"],
            f"€{most_profitable['profit']:.2f}"
        )

# ==========================================
# 6. APPLICATION FOOTER
# ==========================================

st.divider()

st.caption(
    "Smart Retail Business Management System | "
    "Business Informatics Portfolio Project | "
    "Demonstration data"
)
