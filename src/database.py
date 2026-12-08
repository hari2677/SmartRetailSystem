
import os
from pathlib import Path
from contextlib import contextmanager
from functools import lru_cache

from dotenv import load_dotenv
from sqlalchemy import (
    create_engine,
    MetaData,
    Table,
    Column,
    Integer,
    Text,
    Numeric,
    ForeignKey,
    Index,
    event,
)
from sqlalchemy.engine import URL


# --------------------------------------------------
# 1. Load local environment variables
# --------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DB_PATH = PROJECT_ROOT / "data" / "retail.db"

load_dotenv(PROJECT_ROOT / ".env", override=False)


# --------------------------------------------------
# 2. Read configuration from Streamlit or local .env
# --------------------------------------------------

def get_setting(key, default=None):
    """
    Read configuration from Streamlit Cloud Secrets.
    Fall back to local environment variables.
    """

    try:
        import streamlit as st

        value = st.secrets.get(key)

        if value is not None:
            return value

    except Exception:
        # Streamlit secrets may not exist when running locally.
        pass

    return os.getenv(key, default)


# --------------------------------------------------
# 3. Define shared database structure
# --------------------------------------------------

metadata = MetaData()

products_table = Table(
    "products",
    metadata,
    Column("product_id", Integer, primary_key=True, autoincrement=True),
    Column("product_name", Text, nullable=False),
    Column("category", Text, nullable=False),
    Column("purchase_price", Numeric(12, 2), nullable=False),
    Column("selling_price", Numeric(12, 2), nullable=False),
    Column("current_stock", Integer, nullable=False),
    Column("reorder_level", Integer, nullable=False),
)

sales_table = Table(
    "sales",
    metadata,
    Column("sale_id", Integer, primary_key=True, autoincrement=True),
    Column(
        "product_id",
        Integer,
        ForeignKey("products.product_id", ondelete="NO ACTION"),
        nullable=False,
    ),
    Column("quantity", Integer, nullable=False),
    Column("unit_price", Numeric(12, 2), nullable=False),
    Column("sale_date", Text, nullable=False),
    Column("transaction_id", Text, nullable=False, default="LEGACY"),
    Column("unit_cost", Numeric(12, 2), nullable=False, default=0),
)

Index("idx_sales_product_id", sales_table.c.product_id)


# --------------------------------------------------
# 4. Create the database engine
# --------------------------------------------------

@lru_cache(maxsize=1)
def get_engine():

    backend = str(
        get_setting("DATABASE_BACKEND", "sqlite")
    ).lower()

    if backend == "supabase":

        password = get_setting("SUPABASE_DB_PASSWORD")

        if not password:
            raise RuntimeError(
                "SUPABASE_DB_PASSWORD is missing. "
                "Configure it in Streamlit Secrets or your local .env file."
            )

        database_url = URL.create(
            drivername="postgresql+psycopg",
            username="postgres.yuskkceodxgdddheonjj",
            password=password,
            host="aws-1-eu-west-1.pooler.supabase.com",
            port=5432,
            database="postgres",
        )

        engine = create_engine(
            database_url,
            pool_pre_ping=True,
        )

        return engine

    if backend == "sqlite":

        DB_PATH.parent.mkdir(parents=True, exist_ok=True)

        engine = create_engine(
            URL.create(
                drivername="sqlite",
                database=str(DB_PATH),
            ),
            connect_args={"check_same_thread": False},
        )

        @event.listens_for(engine, "connect")
        def enable_sqlite_foreign_keys(
            dbapi_connection,
            connection_record
        ):
            cursor = dbapi_connection.cursor()
            cursor.execute("PRAGMA foreign_keys=ON")
            cursor.close()

        return engine

    raise ValueError(
        "Invalid DATABASE_BACKEND. Choose 'sqlite' or 'supabase'."
    )


# --------------------------------------------------
# 5. Shared connection function
# --------------------------------------------------

@contextmanager
def get_connection():
    """
    Open a database transaction.

    Automatically commits successful operations
    and rolls back if an error occurs.
    """

    engine = get_engine()

    with engine.begin() as connection:
        yield connection


# --------------------------------------------------
# 6. Initialize database tables
# --------------------------------------------------

def initialize_database():
    """
    Create missing tables without deleting or
    overwriting existing records.
    """

    engine = get_engine()
    metadata.create_all(engine)

    print(
        f"Database initialized successfully: "
        f"{engine.dialect.name}"
    )


# --------------------------------------------------
# 7. Get the active database type
# --------------------------------------------------

def get_database_type():
    return get_engine().dialect.name
