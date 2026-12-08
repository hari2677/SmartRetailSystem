
import sqlite3
from pathlib import Path

db_path = Path("data/retail.db")

if not db_path.exists():
    print("ERROR: SQLite database not found:", db_path.resolve())
    raise SystemExit(1)

connection = sqlite3.connect(db_path)
cursor = connection.cursor()

print("SQLITE DATABASE INSPECTION")
print("=" * 40)

for table in ("products", "sales"):
    cursor.execute(f"SELECT COUNT(*) FROM {table}")
    count = cursor.fetchone()[0]

    cursor.execute(f"PRAGMA table_info({table})")
    columns = [row[1] for row in cursor.fetchall()]

    print(f"\nTable: {table}")
    print("Records:", count)
    print("Columns:", ", ".join(columns))

connection.close()

print("\nInspection completed. No data was changed.")
