
import os
from dotenv import load_dotenv
from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL

load_dotenv(override=True)

password = os.getenv("SUPABASE_DB_PASSWORD")

if not password:
    print("ERROR: Supabase password not found in .env")
    raise SystemExit(1)

# Build the URL safely, including passwords with special characters.
database_url = URL.create(
    drivername="postgresql+psycopg",
    username="postgres.yuskkceodxgdddheonjj",
    password=password,
    host="aws-1-eu-west-1.pooler.supabase.com",
    port=5432,
    database="postgres",
)

try:
    engine = create_engine(database_url, pool_pre_ping=True)

    with engine.connect() as connection:
        result = connection.execute(
            text("SELECT current_database()")
        )
        print("SUCCESS! Connected to Supabase.")
        print("Database:", result.scalar())

    engine.dispose()

except Exception as error:
    print("Connection failed.")
    print("Error:", error)
