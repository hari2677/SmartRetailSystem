
import pandas as pd
from sqlalchemy import text

from src.database import get_connection


def get_daily_sales():
    query = text("""
        SELECT
            SUBSTRING(sale_date, 1, 10) AS date,
            SUM(quantity * unit_price) AS revenue,
            SUM(quantity * (unit_price - unit_cost)) AS profit
        FROM sales
        GROUP BY SUBSTRING(sale_date, 1, 10)
        ORDER BY date
    """)

    with get_connection() as conn:
        return pd.read_sql_query(query, conn)


def get_top_products():
    query = text("""
        SELECT
            p.product_name,
            SUM(s.quantity) AS units_sold,
            SUM(s.quantity * s.unit_price) AS revenue,
            SUM(s.quantity * (s.unit_price - s.unit_cost)) AS profit
        FROM sales s
        JOIN products p
            ON s.product_id = p.product_id
        GROUP BY p.product_id, p.product_name
        ORDER BY revenue DESC
    """)

    with get_connection() as conn:
        return pd.read_sql_query(query, conn)


def get_category_performance():
    query = text("""
        SELECT
            p.category,
            SUM(s.quantity) AS units_sold,
            SUM(s.quantity * s.unit_price) AS revenue,
            SUM(s.quantity * (s.unit_price - s.unit_cost)) AS profit
        FROM sales s
        JOIN products p
            ON s.product_id = p.product_id
        GROUP BY p.category
        ORDER BY revenue DESC
    """)

    with get_connection() as conn:
        return pd.read_sql_query(query, conn)


def get_inventory_alerts():
    query = text("""
        SELECT
            product_name,
            category,
            current_stock,
            reorder_level
        FROM products
        WHERE current_stock <= reorder_level
        ORDER BY current_stock ASC
    """)

    with get_connection() as conn:
        return pd.read_sql_query(query, conn)
