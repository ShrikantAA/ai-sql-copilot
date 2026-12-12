import pandas as pd

# 1. EXTRACT: Load the raw CSV
file_path = "data/Sample - Superstore.csv"
df = pd.read_csv(file_path, encoding="ISO-8859-1")

# 2. TRANSFORM: Clean and standardize the data
# (a) Convert column names to lowercase snake_case (e.g., "Order Date" -> "order_date")
df.columns = (
    df.columns.str.strip()
    .str.lower()
    .str.replace(" ", "_")
    .str.replace("-", "_")
)

# (b) Convert text dates ("11/8/2016") to standard ISO format ("2016-11-08")
df["order_date"] = pd.to_datetime(df["order_date"]).dt.strftime("%Y-%m-%d")
df["ship_date"] = pd.to_datetime(df["ship_date"]).dt.strftime("%Y-%m-%d")

# (c) Convert postal_code from integer to 5-digit text (keeps leading zeros like "05401")
df["postal_code"] = df["postal_code"].astype(str).str.zfill(5)

# (d) Drop exact duplicates just in case future CSV uploads have them
df = df.drop_duplicates()

# 3. VERIFY: Check our cleaned columns and sample values
print("--- CLEANED COLUMNS ---")
print(list(df.columns))

print("\n--- SAMPLE CLEANED DATA ---")
print(df[["order_id", "order_date", "ship_date", "postal_code", "sales", "profit"]].head(5))