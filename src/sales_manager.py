
from datetime import datetime
from uuid import uuid4
from decimal import Decimal, InvalidOperation

from sqlalchemy import text
from src.database import get_connection


def record_sale(cart):
    if not cart:
        raise ValueError("Cart is empty.")

    transaction_id = uuid4().hex[:8].upper()
    sale_date = datetime.now().isoformat(timespec="seconds")

    try:
        with get_connection() as conn:

            for item in cart:
                product_id = item[0]
                quantity = item[1]

                if isinstance(quantity, bool) or not isinstance(quantity, int) or quantity <= 0:
                    raise ValueError("Quantity must be a positive whole number.")

                product = conn.execute(
                    text("""
                        SELECT purchase_price, selling_price, current_stock
                        FROM products
                        WHERE product_id = :product_id
                        FOR UPDATE
                    """),
                    {"product_id": product_id}
                ).fetchone()

                if product is None:
                    raise ValueError(
                        f"Product {product_id} does not exist."
                    )

                purchase_price = Decimal(str(product[0]))
                selling_price = Decimal(str(product[1]))
                current_stock = product[2]

                if current_stock < quantity:
                    raise ValueError(
                        f"Insufficient stock for product {product_id}."
                    )

                conn.execute(
                    text("""
                        INSERT INTO sales (
                            transaction_id,
                            product_id,
                            quantity,
                            unit_price,
                            unit_cost,
                            sale_date
                        )
                        VALUES (
                            :transaction_id,
                            :product_id,
                            :quantity,
                            :unit_price,
                            :unit_cost,
                            :sale_date
                        )
                    """),
                    {
                        "transaction_id": transaction_id,
                        "product_id": product_id,
                        "quantity": quantity,
                        "unit_price": selling_price,
                        "unit_cost": purchase_price,
                        "sale_date": sale_date
                    }
                )

                conn.execute(
                    text("""
                        UPDATE products
                        SET current_stock = current_stock - :quantity
                        WHERE product_id = :product_id
                    """),
                    {
                        "quantity": quantity,
                        "product_id": product_id
                    }
                )

        return transaction_id

    except (ValueError, InvalidOperation):
        raise
    except Exception as error:
        raise RuntimeError(f"Sale could not be completed: {error}") from error


def get_sales_history():
    query = text("""
        SELECT
            s.sale_id,
            s.transaction_id,
            p.product_name,
            s.quantity,
            s.unit_price,
            s.unit_cost,
            (s.quantity * s.unit_price) AS revenue,
            (s.quantity * (s.unit_price - s.unit_cost)) AS profit,
            s.sale_date
        FROM sales s
        JOIN products p
            ON s.product_id = p.product_id
        ORDER BY s.sale_id DESC
    """)

    with get_connection() as conn:
        result = conn.execute(query)
        return [tuple(row) for row in result.fetchall()]


def get_sales_summary():
    query = text("""
        SELECT
            COALESCE(SUM(quantity * unit_price), 0) AS revenue,
            COALESCE(SUM(quantity * unit_cost), 0) AS cost,
            COALESCE(SUM(quantity), 0) AS units,
            COALESCE(
                SUM(quantity * (unit_price - unit_cost)), 0
            ) AS gross_profit
        FROM sales
    """)

    with get_connection() as conn:
        result = conn.execute(query)
        row = result.fetchone()

        return (
            float(row[0]),
            float(row[1]),
            int(row[2]),
            float(row[3])
        )
