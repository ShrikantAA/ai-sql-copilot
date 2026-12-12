import pandas as pd

# 1. Extract: Load the raw CSV file
file_path = "data/Sample - Superstore.csv"
df = pd.read_csv(file_path, encoding="ISO-8859-1")

# 2. Inspect: Check size, columns, data types, and quality issues
print("--- DATASET SHAPE (Rows, Columns) ---")
print(df.shape)

print("\n--- COLUMN NAMES & DATA TYPES ---")
print(df.info())

print("\n--- MISSING VALUES PER COLUMN ---")
print(df.isnull().sum())

print("\n--- DUPLICATE ROWS ---")
print(df.duplicated().sum())

print("\n--- FIRST 3 ROWS ---")
print(df.head(3))