
from sqlalchemy import text
from src.database import get_connection


def add_product(name, category, purchase_price, selling_price, stock, reorder_level):
    query = text("""
        INSERT INTO products (
            product_name, category, purchase_price,
            selling_price, current_stock, reorder_level
        )
        VALUES (
            :name, :category, :purchase_price,
            :selling_price, :stock, :reorder_level
        )
    """)

    with get_connection() as conn:
        conn.execute(query, {
            "name": name,
            "category": category,
            "purchase_price": purchase_price,
            "selling_price": selling_price,
            "stock": stock,
            "reorder_level": reorder_level
        })


def get_all_products():
    query = text("""
        SELECT product_id, product_name, category,
               purchase_price, selling_price,
               current_stock, reorder_level
        FROM products
        ORDER BY product_id
    """)

    with get_connection() as conn:
        result = conn.execute(query)
        return [tuple(row) for row in result.fetchall()]


def update_product(
    product_id, name, category,
    purchase_price, selling_price,
    stock, reorder_level
):
    query = text("""
        UPDATE products
        SET product_name = :name,
            category = :category,
            purchase_price = :purchase_price,
            selling_price = :selling_price,
            current_stock = :stock,
            reorder_level = :reorder_level
        WHERE product_id = :product_id
    """)

    with get_connection() as conn:
        result = conn.execute(query, {
            "name": name,
            "category": category,
            "purchase_price": purchase_price,
            "selling_price": selling_price,
            "stock": stock,
            "reorder_level": reorder_level,
            "product_id": product_id
        })

        return result.rowcount


def delete_product(product_id):
    with get_connection() as conn:

        sales_result = conn.execute(
            text("SELECT COUNT(*) FROM sales WHERE product_id = :id"),
            {"id": product_id}
        )

        sales_count = sales_result.scalar_one()

        if sales_count > 0:
            raise ValueError(
                "This product cannot be deleted because it has sales history."
            )

        result = conn.execute(
            text("DELETE FROM products WHERE product_id = :id"),
            {"id": product_id}
        )

        return result.rowcount


def search_products(keyword):
    query = text("""
        SELECT product_id, product_name, category,
               purchase_price, selling_price,
               current_stock, reorder_level
        FROM products
        WHERE product_name ILIKE :keyword
           OR category ILIKE :keyword
        ORDER BY product_id
    """)

    with get_connection() as conn:
        result = conn.execute(query, {
            "keyword": f"%{keyword}%"
        })

        return [tuple(row) for row in result.fetchall()]
