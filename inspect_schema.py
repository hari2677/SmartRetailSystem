
import sqlite3
from pathlib import Path

db_path = Path("data/retail.db")
connection = sqlite3.connect(db_path)
cursor = connection.cursor()

for table in ("products", "sales"):
    print(f"\n--- {table.upper()} TABLE ---")

    cursor.execute(
        "SELECT sql FROM sqlite_master WHERE type='table' AND name=?",
        (table,)
    )
    result = cursor.fetchone()

    print("\nTable definition:")
    print(result[0] if result else "Not found")

    cursor.execute(f"PRAGMA foreign_key_list({table})")
    foreign_keys = cursor.fetchall()

    print("\nForeign keys:")
    if foreign_keys:
        for fk in foreign_keys:
            print(fk)
    else:
        print("No foreign keys declared.")

    cursor.execute(f"PRAGMA table_info({table})")
    print("\nPrimary keys:")
    for column in cursor.fetchall():
        if column[5] == 1:
            print(column[1])

connection.close()

print("\nSchema inspection completed. No data was changed.")
