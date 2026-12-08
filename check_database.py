
import sqlite3

connection = sqlite3.connect("data/retail.db")

cursor = connection.cursor()

cursor.execute("SELECT * FROM products")

products = cursor.fetchall()

print("PRODUCT INVENTORY")
print("-----------------")

for product in products:
    print(product)

connection.close()
