# 🛒 Retail Sales SQL Analysis

## Project Overview

This project analyses a retail sales database using SQL (SQLite) and Python.

The goal was to answer 10 real business questions — ranging from basic aggregations to advanced window functions — to demonstrate practical SQL skills relevant to a data analyst role.

## Dataset

A synthetic retail database (`retail_sales.db`) with 4 tables:

| Table | Description | Rows |
|---|---|---|
| `customers` | Customer profiles with city and country | 30 |
| `products` | Product catalogue with category and price | 15 |
| `orders` | Order records with date and status | 96 |
| `order_items` | Line items linking orders to products | 224 |

## Tools & Libraries

- SQL (SQLite)
- Python
- pandas
- sqlite3

## Project Structure

```
retail-sales-sql/
│
├── retail_sales.db        # SQLite database
├── create_database.py     # Script to generate the database
├── analysis.py            # 10 SQL queries with printed results
├── output/                # Query results exported as CSV files
├── requirements.txt
└── README.md
```

## SQL Queries & Business Questions

| # | Query | Concept |
|---|---|---|
| 01 | Total revenue by product category | GROUP BY, JOIN, SUM |
| 02 | Top 5 best-selling products | ORDER BY, LIMIT |
| 03 | Monthly revenue trend | STRFTIME, GROUP BY |
| 04 | Top 10 customers by spend | Multi-table JOIN |
| 05 | Revenue by country | GROUP BY, COUNT DISTINCT |
| 06 | Return rate by category | CASE WHEN, percentage |
| 07 | Average order value by country | Subquery, AVG |
| 08 | Customers with no completed orders | LEFT JOIN, IS NULL |
| 09 | Cumulative revenue over time | CTE, Window function (SUM OVER) |
| 10 | Customer ranking by country | Window function (RANK OVER PARTITION BY) |

## Key Findings

- **Electronics** dominates revenue with **$37,158** — 79% of total sales
- **Mechanical Keyboard** is the best-selling product with 38 units sold
- **Germany** has the highest average order value at **$1,350 per order**
- **Electronics** also has the highest return rate at **12.8%**
- Total cumulative revenue across 2022–2023: **$47,186**
- 2 customers signed up but never completed a purchase — a re-engagement opportunity

## How to Run

**1. Clone the repository**
```bash
git clone https://github.com/alinamusteata34-hub/retail-sales-sql.git
cd retail-sales-sql
```

**2. Install dependencies**
```bash
pip install -r requirements.txt
```

**3. Create the database**
```bash
python create_database.py
```

**4. Run the analysis**
```bash
python analysis.py
```

Results will print to the console and CSV files will be saved to the `output/` folder.
