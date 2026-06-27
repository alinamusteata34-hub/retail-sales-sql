"""
Retail Sales SQL Analysis
=========================
Ten business questions answered using SQL queries on a SQLite retail database.
Results are printed to the console and saved to the output/ folder as CSV files.
"""

import sqlite3
import pandas as pd
import os

OUTPUT_DIR = "output"
os.makedirs(OUTPUT_DIR, exist_ok=True)

conn = sqlite3.connect("retail_sales.db")

queries = {

    # ── 1. Total revenue by category ─────────────────────────────────────────
    "01_revenue_by_category": {
        "title": "Total Revenue by Product Category",
        "description": "Which product category generates the most revenue?",
        "sql": """
            SELECT
                p.category,
                COUNT(DISTINCT oi.order_id)          AS total_orders,
                SUM(oi.quantity)                     AS units_sold,
                ROUND(SUM(oi.quantity * p.unit_price), 2) AS total_revenue
            FROM order_items oi
            JOIN products p ON oi.product_id = p.product_id
            JOIN orders o   ON oi.order_id   = o.order_id
            WHERE o.status = 'completed'
            GROUP BY p.category
            ORDER BY total_revenue DESC;
        """
    },

    # ── 2. Top 5 best-selling products ───────────────────────────────────────
    "02_top5_products": {
        "title": "Top 5 Best-Selling Products",
        "description": "Which individual products sell the most units?",
        "sql": """
            SELECT
                p.product_name,
                p.category,
                p.unit_price,
                SUM(oi.quantity)                          AS units_sold,
                ROUND(SUM(oi.quantity * p.unit_price), 2) AS revenue
            FROM order_items oi
            JOIN products p ON oi.product_id = p.product_id
            JOIN orders o   ON oi.order_id   = o.order_id
            WHERE o.status = 'completed'
            GROUP BY p.product_id
            ORDER BY units_sold DESC
            LIMIT 5;
        """
    },

    # ── 3. Monthly revenue trend ──────────────────────────────────────────────
    "03_monthly_revenue": {
        "title": "Monthly Revenue Trend (2022–2023)",
        "description": "How does revenue change month by month?",
        "sql": """
            SELECT
                STRFTIME('%Y-%m', o.order_date)           AS month,
                COUNT(DISTINCT o.order_id)                AS orders,
                ROUND(SUM(oi.quantity * p.unit_price), 2) AS revenue
            FROM orders o
            JOIN order_items oi ON o.order_id   = oi.order_id
            JOIN products p     ON oi.product_id = p.product_id
            WHERE o.status = 'completed'
            GROUP BY month
            ORDER BY month;
        """
    },

    # ── 4. Top 10 customers by spend ─────────────────────────────────────────
    "04_top_customers": {
        "title": "Top 10 Customers by Total Spend",
        "description": "Who are the highest-value customers?",
        "sql": """
            SELECT
                c.name,
                c.city,
                c.country,
                COUNT(DISTINCT o.order_id)                AS orders_placed,
                ROUND(SUM(oi.quantity * p.unit_price), 2) AS total_spent
            FROM customers c
            JOIN orders     o  ON c.customer_id  = o.customer_id
            JOIN order_items oi ON o.order_id    = oi.order_id
            JOIN products p    ON oi.product_id  = p.product_id
            WHERE o.status = 'completed'
            GROUP BY c.customer_id
            ORDER BY total_spent DESC
            LIMIT 10;
        """
    },

    # ── 5. Revenue by country ─────────────────────────────────────────────────
    "05_revenue_by_country": {
        "title": "Revenue by Country",
        "description": "Which countries generate the most sales?",
        "sql": """
            SELECT
                c.country,
                COUNT(DISTINCT c.customer_id)             AS customers,
                COUNT(DISTINCT o.order_id)                AS orders,
                ROUND(SUM(oi.quantity * p.unit_price), 2) AS revenue
            FROM customers c
            JOIN orders      o  ON c.customer_id = o.customer_id
            JOIN order_items oi ON o.order_id    = oi.order_id
            JOIN products p     ON oi.product_id = p.product_id
            WHERE o.status = 'completed'
            GROUP BY c.country
            ORDER BY revenue DESC;
        """
    },

    # ── 6. Return rate by category ────────────────────────────────────────────
    "06_return_rate": {
        "title": "Return Rate by Product Category",
        "description": "Which categories have the highest return rates?",
        "sql": """
            SELECT
                p.category,
                COUNT(DISTINCT CASE WHEN o.status = 'completed' THEN o.order_id END) AS completed,
                COUNT(DISTINCT CASE WHEN o.status = 'returned'  THEN o.order_id END) AS returned,
                ROUND(
                    100.0 * COUNT(DISTINCT CASE WHEN o.status = 'returned' THEN o.order_id END)
                    / COUNT(DISTINCT o.order_id), 1
                ) AS return_rate_pct
            FROM orders o
            JOIN order_items oi ON o.order_id   = oi.order_id
            JOIN products p     ON oi.product_id = p.product_id
            GROUP BY p.category
            ORDER BY return_rate_pct DESC;
        """
    },

    # ── 7. Average order value ────────────────────────────────────────────────
    "07_avg_order_value": {
        "title": "Average Order Value by Country",
        "description": "How much do customers spend per order on average?",
        "sql": """
            SELECT
                c.country,
                ROUND(AVG(order_total), 2) AS avg_order_value
            FROM (
                SELECT
                    o.order_id,
                    o.customer_id,
                    SUM(oi.quantity * p.unit_price) AS order_total
                FROM orders o
                JOIN order_items oi ON o.order_id    = oi.order_id
                JOIN products p     ON oi.product_id = p.product_id
                WHERE o.status = 'completed'
                GROUP BY o.order_id
            ) sub
            JOIN customers c ON sub.customer_id = c.customer_id
            GROUP BY c.country
            ORDER BY avg_order_value DESC;
        """
    },

    # ── 8. Customers with no completed orders (LEFT JOIN) ─────────────────────
    "08_inactive_customers": {
        "title": "Customers with No Completed Orders",
        "description": "Which customers signed up but never completed a purchase?",
        "sql": """
            SELECT
                c.customer_id,
                c.name,
                c.city,
                c.country,
                c.signup_date
            FROM customers c
            LEFT JOIN orders o
                ON c.customer_id = o.customer_id
               AND o.status = 'completed'
            WHERE o.order_id IS NULL
            ORDER BY c.signup_date;
        """
    },

    # ── 9. Running total revenue (window function) ────────────────────────────
    "09_running_total": {
        "title": "Cumulative Revenue Over Time",
        "description": "Running total of revenue month by month using a window function.",
        "sql": """
            WITH monthly AS (
                SELECT
                    STRFTIME('%Y-%m', o.order_date)           AS month,
                    ROUND(SUM(oi.quantity * p.unit_price), 2) AS revenue
                FROM orders o
                JOIN order_items oi ON o.order_id    = oi.order_id
                JOIN products p     ON oi.product_id = p.product_id
                WHERE o.status = 'completed'
                GROUP BY month
            )
            SELECT
                month,
                revenue,
                ROUND(SUM(revenue) OVER (ORDER BY month), 2) AS cumulative_revenue
            FROM monthly
            ORDER BY month;
        """
    },

    # ── 10. Customer ranking by spend (window function) ───────────────────────
    "10_customer_ranking": {
        "title": "Customer Spend Ranking by Country",
        "description": "Rank customers within each country by total spend using RANK().",
        "sql": """
            WITH customer_spend AS (
                SELECT
                    c.customer_id,
                    c.name,
                    c.country,
                    ROUND(SUM(oi.quantity * p.unit_price), 2) AS total_spent
                FROM customers c
                JOIN orders      o  ON c.customer_id = o.customer_id
                JOIN order_items oi ON o.order_id    = oi.order_id
                JOIN products p     ON oi.product_id = p.product_id
                WHERE o.status = 'completed'
                GROUP BY c.customer_id
            )
            SELECT
                country,
                name,
                total_spent,
                RANK() OVER (PARTITION BY country ORDER BY total_spent DESC) AS country_rank
            FROM customer_spend
            ORDER BY country, country_rank;
        """
    },
}

# ── Run all queries ────────────────────────────────────────────────────────────
print("=" * 60)
print("  RETAIL SALES SQL ANALYSIS — KEY RESULTS")
print("=" * 60)

for filename, q in queries.items():
    df = pd.read_sql_query(q["sql"], conn)
    df.to_csv(f"{OUTPUT_DIR}/{filename}.csv", index=False)

    print(f"\n{'─'*60}")
    print(f"  {q['title']}")
    print(f"  {q['description']}")
    print(f"{'─'*60}")
    print(df.to_string(index=False))

conn.close()
print(f"\n✅ All results saved to /{OUTPUT_DIR}/")
