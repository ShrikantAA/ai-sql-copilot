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
# QUERY 3: Top 3 Most Profitable Products per Category (Tests CTE + DENSE_RANK)
QUERY_TOP_PRODUCTS = """
WITH product_profits AS (
    SELECT
        p.category,
        p.product_name,
        ROUND(SUM(oi.profit), 2) AS total_profit
    FROM order_items oi
    INNER JOIN products p ON oi.product_id = p.product_id
    GROUP BY p.category, p.product_name
),
ranked_products AS (
    SELECT
        category,
        product_name,
        total_profit,
        DENSE_RANK() OVER (
            PARTITION BY category
            ORDER BY total_profit DESC
        ) AS profit_rank
    FROM product_profits
)
SELECT category, product_name, total_profit, profit_rank
FROM ranked_products
WHERE profit_rank <= 3
ORDER BY category, profit_rank;
"""

# QUERY 4: Monthly Sales & Month-over-Month (MoM) Growth % (Tests CTE + LAG)
QUERY_MONTHLY_GROWTH = """
WITH monthly_sales AS (
    SELECT
        strftime('%Y-%m', o.order_date) AS year_month,
        ROUND(SUM(oi.sales), 2) AS total_sales
    FROM orders o
    INNER JOIN order_items oi ON o.order_id = oi.order_id
    GROUP BY year_month
)
SELECT
    year_month,
    total_sales,
    LAG(total_sales) OVER (ORDER BY year_month) AS prev_month_sales,
    ROUND(
        ((total_sales - LAG(total_sales) OVER (ORDER BY year_month))
        / LAG(total_sales) OVER (ORDER BY year_month)) * 100,
        2
    ) AS mom_growth_pct
FROM monthly_sales
ORDER BY year_month;
"""

# QUERY 5: Discount Impact on Profit (Tests CASE WHEN bucketing)
QUERY_DISCOUNT_IMPACT = """
SELECT
    CASE
        WHEN discount = 0 THEN 'No Discount (0%)'
        WHEN discount <= 0.2 THEN 'Low (1%-20%)'
        WHEN discount <= 0.4 THEN 'Medium (21%-40%)'
        ELSE 'High (>40%)'
    END AS discount_tier,
    COUNT(*) AS total_items_sold,
    ROUND(SUM(sales), 2) AS total_sales,
    ROUND(SUM(profit), 2) AS total_profit,
    ROUND(AVG(profit), 2) AS avg_profit_per_item
FROM order_items
GROUP BY discount_tier
ORDER BY avg_profit_per_item DESC;
"""

# QUERY 6: Regional Performance & Average Order Value (Tests JOIN + AOV + HAVING-ready grouping)
QUERY_REGIONAL_PERF = """
SELECT
    o.region,
    COUNT(DISTINCT o.order_id) AS total_orders,
    ROUND(SUM(oi.sales), 2) AS total_sales,
    ROUND(SUM(oi.profit), 2) AS total_profit,
    ROUND((SUM(oi.profit) / SUM(oi.sales)) * 100, 2) AS profit_margin_pct,
    ROUND(SUM(oi.sales) / COUNT(DISTINCT o.order_id), 2) AS avg_order_value
FROM orders o
INNER JOIN order_items oi ON o.order_id = oi.order_id
GROUP BY o.region
ORDER BY total_sales DESC;
"""

if __name__ == "__main__":
    print("--- QUERY 1: EXECUTIVE KPIs ---")
    print(run_query(QUERY_KPIS))

    print("\n--- QUERY 2: PERFORMANCE BY CATEGORY ---")
    print(run_query(QUERY_CATEGORY_PERF))

    print("\n--- QUERY 3: TOP 3 PRODUCTS PER CATEGORY ---")
    print(run_query(QUERY_TOP_PRODUCTS))

    print("\n--- QUERY 4: MONTHLY SALES & MoM GROWTH (LAST 6 MONTHS) ---")
    print(run_query(QUERY_MONTHLY_GROWTH).tail(6))

    print("\n--- QUERY 5: DISCOUNT IMPACT ON PROFIT ---")
    print(run_query(QUERY_DISCOUNT_IMPACT))

    print("\n--- QUERY 6: REGIONAL PERFORMANCE & AOV ---")
    print(run_query(QUERY_REGIONAL_PERF))