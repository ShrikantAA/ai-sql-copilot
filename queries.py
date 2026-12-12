import sqlite3
import pandas as pd

DB_PATH = "data/superstore.db"

def run_query(query: str) -> pd.DataFrame:
    """Helper function: runs any SELECT query on SQLite and returns a Pandas DataFrame."""
    conn = sqlite3.connect(DB_PATH)
    df = pd.read_sql_query(query, conn)
    conn.close()
    return df

# QUERY 1: Overall Executive KPIs (Top-level cards for our Streamlit Dashboard)
QUERY_KPIS = """
SELECT
    ROUND(SUM(sales), 2) AS total_sales,
    ROUND(SUM(profit), 2) AS total_profit,
    COUNT(DISTINCT order_id) AS total_orders,
    ROUND((SUM(profit) / SUM(sales)) * 100, 2) AS profit_margin_pct
FROM order_items;
"""

# QUERY 2: Sales, Profit & Margin by Product Category (Tests INNER JOIN + GROUP BY)
QUERY_CATEGORY_PERF = """
SELECT
    p.category,
    ROUND(SUM(oi.sales), 2) AS total_sales,
    ROUND(SUM(oi.profit), 2) AS total_profit,
    ROUND((SUM(oi.profit) / SUM(oi.sales)) * 100, 2) AS profit_margin_pct
FROM order_items oi
INNER JOIN products p ON oi.product_id = p.product_id
GROUP BY p.category
ORDER BY total_profit DESC;
"""

if __name__ == "__main__":
    print("--- QUERY 1: EXECUTIVE KPIs ---")
    print(run_query(QUERY_KPIS))

    print("\n--- QUERY 2: PERFORMANCE BY CATEGORY ---")
    print(run_query(QUERY_CATEGORY_PERF))