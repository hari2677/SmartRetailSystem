
import sqlite3
import os
from pathlib import Path
from decimal import Decimal

import psycopg
from dotenv import load_dotenv

# Load the private database password
load_dotenv(override=True)

password = os.getenv("SUPABASE_DB_PASSWORD")

if not password:
    raise RuntimeError(
        "SUPABASE_DB_PASSWORD was not found in your .env file."
    )

# Database locations and connection details
sqlite_path = Path("data/retail.db")

if not sqlite_path.exists():
    raise FileNotFoundError(f"SQLite database not found: {sqlite_path}")

# Read existing SQLite records
sqlite_conn = sqlite3.connect(sqlite_path)

try:
    sqlite_cursor = sqlite_conn.cursor()

    # Check SQLite foreign-key integrity
    sqlite_cursor.execute("PRAGMA foreign_key_check")
    violations = sqlite_cursor.fetchall()

    if violations:
        raise RuntimeError(
            f"SQLite contains foreign-key violations: {violations}"
        )

    sqlite_cursor.execute("""
        SELECT product_id, product_name, category,
               purchase_price, selling_price,
               current_stock, reorder_level
        FROM products
        ORDER BY product_id
    """)
    products = sqlite_cursor.fetchall()

    sqlite_cursor.execute("""
        SELECT sale_id, product_id, quantity,
               unit_price, sale_date,
               transaction_id, unit_cost
        FROM sales
        ORDER BY sale_id
    """)
    sales = sqlite_cursor.fetchall()

    print("SQLite records loaded:")
    print("Products:", len(products))
    print("Sales:", len(sales))

    # Convert SQLite floating-point prices to Decimal
    products = [
        (
            row[0], row[1], row[2],
            Decimal(str(row[3])),
            Decimal(str(row[4])),
            row[5], row[6]
        )
        for row in products
    ]

    sales = [
        (
            row[0], row[1], row[2],
            Decimal(str(row[3])),
            row[4], row[5],
            Decimal(str(row[6]))
        )
        for row in sales
    ]

    # Check that every sale references an existing product
    product_ids = {row[0] for row in products}

    for sale in sales:
        if sale[1] not in product_ids:
            raise RuntimeError(
                f"Sale {sale[0]} references missing product {sale[1]}"
            )

    print("\nConnecting to Supabase...")

    # Connect to Supabase PostgreSQL
    # The connection context automatically commits on success
    # and rolls back if an error occurs.
    with psycopg.connect(
        host="aws-1-eu-west-1.pooler.supabase.com",
        port=5432,
        dbname="postgres",
        user="postgres.yuskkceodxgdddheonjj",
        password=password,
        sslmode="require",
    ) as pg_conn:

        with pg_conn.cursor() as pg_cursor:

            # Never overwrite or duplicate existing Supabase records
            pg_cursor.execute("""
                SELECT
                    (SELECT COUNT(*) FROM public.products),
                    (SELECT COUNT(*) FROM public.sales)
            """)

            target_products, target_sales = pg_cursor.fetchone()

            if target_products != 0 or target_sales != 0:
                raise RuntimeError(
                    "Migration stopped: Supabase tables are not empty. "
                    "No records were imported."
                )

            print("Supabase tables are empty. Starting migration...")

            # Import products while preserving their original IDs
            if products:
                pg_cursor.executemany("""
                    INSERT INTO public.products (
                        product_id,
                        product_name,
                        category,
                        purchase_price,
                        selling_price,
                        current_stock,
                        reorder_level
                    )
                    VALUES (%s, %s, %s, %s, %s, %s, %s)
                """, products)

            # Import sales while preserving their original IDs
            if sales:
                pg_cursor.executemany("""
                    INSERT INTO public.sales (
                        sale_id,
                        product_id,
                        quantity,
                        unit_price,
                        sale_date,
                        transaction_id,
                        unit_cost
                    )
                    VALUES (%s, %s, %s, %s, %s, %s, %s)
                """, sales)

            # Verify imported record counts
            pg_cursor.execute("""
                SELECT
                    (SELECT COUNT(*) FROM public.products),
                    (SELECT COUNT(*) FROM public.sales)
            """)

            imported_products, imported_sales = pg_cursor.fetchone()

            if imported_products != len(products):
                raise RuntimeError("Product count verification failed.")

            if imported_sales != len(sales):
                raise RuntimeError("Sales count verification failed.")

            # Verify sales-to-products relationships
            pg_cursor.execute("""
                SELECT COUNT(*)
                FROM public.sales s
                LEFT JOIN public.products p
                    ON s.product_id = p.product_id
                WHERE p.product_id IS NULL
            """)

            orphan_sales = pg_cursor.fetchone()[0]

            if orphan_sales != 0:
                raise RuntimeError(
                    "Sales relationship verification failed."
                )

            # Reset identity sequences so future IDs are generated correctly
            pg_cursor.execute("""
                SELECT setval(
                    pg_get_serial_sequence('public.products', 'product_id'),
                    COALESCE(MAX(product_id), 1),
                    COUNT(*) > 0
                )
                FROM public.products
            """)

            pg_cursor.execute("""
                SELECT setval(
                    pg_get_serial_sequence('public.sales', 'sale_id'),
                    COALESCE(MAX(sale_id), 1),
                    COUNT(*) > 0
                )
                FROM public.sales
            """)

    # Reaching here means PostgreSQL committed successfully.
    print("\n" + "=" * 45)
    print("MIGRATION SUCCESSFUL!")
    print("=" * 45)
    print("Products migrated:", imported_products)
    print("Sales migrated:", imported_sales)
    print("Sales relationships: Verified")
    print("Product IDs: Preserved")
    print("Sale IDs: Preserved")
    print("Identity sequences: Updated")
    print("\nOriginal SQLite database was not modified.")
    print("SQLite backup was not modified.")

finally:
    sqlite_conn.close()
