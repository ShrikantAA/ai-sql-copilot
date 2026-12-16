# git add etl.py data/superstore.db
# git commit -m "Complete Pandas ETL and load 4 normalized tables into SQLite"

import sqlite3
import pandas as pd

# 1. EXTRACT: Load the raw CSV
file_path = "data/Sample - Superstore.csv"
df = pd.read_csv(file_path, encoding="ISO-8859-1")

# 2. TRANSFORM: Clean and standardize
df.columns = (
    df.columns.str.strip()
    .str.lower()
    .str.replace(" ", "_")
    .str.replace("-", "_")
)
df["order_date"] = pd.to_datetime(df["order_date"]).dt.strftime("%Y-%m-%d")
df["ship_date"] = pd.to_datetime(df["ship_date"]).dt.strftime("%Y-%m-%d")
df["postal_code"] = df["postal_code"].astype(str).str.zfill(5)
df = df.drop_duplicates()

# 3. NORMALIZE: Split into 4 clean DataFrames
customers_df = df[["customer_id", "customer_name", "segment"]].drop_duplicates(subset=["customer_id"])

products_df = df[["product_id", "category", "sub_category", "product_name"]].drop_duplicates(subset=["product_id"])

orders_df = df[
    ["order_id", "order_date", "ship_date", "ship_mode", "customer_id", "country", "city", "state", "postal_code", "region"]
].drop_duplicates(subset=["order_id"])

order_items_df = df[["row_id", "order_id", "product_id", "sales", "quantity", "discount", "profit"]]

# 4. LOAD: Create SQLite database with Primary & Foreign Keys
db_path = "data/superstore.db"
conn = sqlite3.connect(db_path)
cursor = conn.cursor()

# Reset tables if we re-run etl.py
cursor.executescript("""
    DROP TABLE IF EXISTS order_items;
    DROP TABLE IF EXISTS orders;
    DROP TABLE IF EXISTS products;
    DROP TABLE IF EXISTS customers;

    CREATE TABLE customers (
        customer_id TEXT PRIMARY KEY,
        customer_name TEXT,
        segment TEXT
    );

    CREATE TABLE products (
        product_id TEXT PRIMARY KEY,
        category TEXT,
        sub_category TEXT,
        product_name TEXT
    );

    CREATE TABLE orders (
        order_id TEXT PRIMARY KEY,
        order_date TEXT,
        ship_date TEXT,
        ship_mode TEXT,
        customer_id TEXT,
        country TEXT,
        city TEXT,
        state TEXT,
        postal_code TEXT,
        region TEXT,
        FOREIGN KEY (customer_id) REFERENCES customers(customer_id)
    );

    CREATE TABLE order_items (
        row_id INTEGER PRIMARY KEY,
        order_id TEXT,
        product_id TEXT,
        sales REAL,
        quantity INTEGER,
        discount REAL,
        profit REAL,
        FOREIGN KEY (order_id) REFERENCES orders(order_id),
        FOREIGN KEY (product_id) REFERENCES products(product_id)
    );
""")

# Insert each DataFrame into its matching SQL table
customers_df.to_sql("customers", conn, if_exists="append", index=False)
products_df.to_sql("products", conn, if_exists="append", index=False)
orders_df.to_sql("orders", conn, if_exists="append", index=False)
order_items_df.to_sql("order_items", conn, if_exists="append", index=False)

# 5. VERIFY: Print row counts directly from SQLite
print("--- DATABASE LOAD COMPLETE ---")
for table in ["customers", "products", "orders", "order_items"]:
    count = cursor.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
    print(f"{table}: {count} rows")

conn.close()