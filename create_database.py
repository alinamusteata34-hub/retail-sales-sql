import sqlite3
import pandas as pd
import random
from datetime import datetime, timedelta

random.seed(42)

conn = sqlite3.connect("retail_sales.db")
cur = conn.cursor()

cur.executescript("""
DROP TABLE IF EXISTS customers;
DROP TABLE IF EXISTS products;
DROP TABLE IF EXISTS orders;
DROP TABLE IF EXISTS order_items;

CREATE TABLE customers (
    customer_id   INTEGER PRIMARY KEY,
    name          TEXT,
    city          TEXT,
    country       TEXT,
    signup_date   TEXT
);

CREATE TABLE products (
    product_id    INTEGER PRIMARY KEY,
    product_name  TEXT,
    category      TEXT,
    unit_price    REAL
);

CREATE TABLE orders (
    order_id      INTEGER PRIMARY KEY,
    customer_id   INTEGER,
    order_date    TEXT,
    status        TEXT,
    FOREIGN KEY (customer_id) REFERENCES customers(customer_id)
);

CREATE TABLE order_items (
    item_id       INTEGER PRIMARY KEY,
    order_id      INTEGER,
    product_id    INTEGER,
    quantity      INTEGER,
    FOREIGN KEY (order_id)   REFERENCES orders(order_id),
    FOREIGN KEY (product_id) REFERENCES products(product_id)
);
""")

# Customers
cities = [("London","UK"),("Manchester","UK"),("Birmingham","UK"),
          ("Paris","France"),("Berlin","Germany"),("Madrid","Spain"),
          ("Rome","Italy"),("Amsterdam","Netherlands")]
names = ["Alice Johnson","Bob Smith","Carol White","David Brown","Emma Davis",
         "Frank Miller","Grace Wilson","Henry Moore","Isla Taylor","Jack Anderson",
         "Karen Thomas","Liam Jackson","Mia Harris","Noah Martin","Olivia Lee",
         "Paul Walker","Quinn Hall","Rachel Allen","Sam Young","Tina King",
         "Uma Scott","Victor Green","Wendy Baker","Xander Adams","Yara Nelson",
         "Zoe Carter","Aaron Mitchell","Bella Perez","Chris Roberts","Diana Turner"]

for i, name in enumerate(names, 1):
    city, country = random.choice(cities)
    signup = (datetime(2021,1,1) + timedelta(days=random.randint(0,365))).strftime("%Y-%m-%d")
    cur.execute("INSERT INTO customers VALUES (?,?,?,?,?)", (i, name, city, country, signup))

# Products
products = [
    (1,"Laptop Pro 15","Electronics",1299.99),
    (2,"Wireless Mouse","Electronics",29.99),
    (3,"USB-C Hub","Electronics",49.99),
    (4,"Mechanical Keyboard","Electronics",89.99),
    (5,"Monitor 27inch","Electronics",349.99),
    (6,"Running Shoes","Clothing",79.99),
    (7,"Winter Jacket","Clothing",129.99),
    (8,"Yoga Mat","Clothing",34.99),
    (9,"Desk Lamp","Home & Office",24.99),
    (10,"Coffee Maker","Home & Office",59.99),
    (11,"Notebook Set","Stationery",12.99),
    (12,"Pen Pack","Stationery",8.99),
    (13,"Water Bottle","Sports",19.99),
    (14,"Resistance Bands","Sports",14.99),
    (15,"Protein Powder","Health",39.99),
]
cur.executemany("INSERT INTO products VALUES (?,?,?,?)", products)

# Orders & items
statuses = ["completed","completed","completed","completed","returned","pending"]
order_id = 1
item_id = 1
for cust_id in range(1, 31):
    n_orders = random.randint(1, 6)
    for _ in range(n_orders):
        order_date = (datetime(2022,1,1) + timedelta(days=random.randint(0,729))).strftime("%Y-%m-%d")
        status = random.choice(statuses)
        cur.execute("INSERT INTO orders VALUES (?,?,?,?)", (order_id, cust_id, order_date, status))
        n_items = random.randint(1, 4)
        chosen = random.sample(range(1,16), n_items)
        for pid in chosen:
            qty = random.randint(1, 3)
            cur.execute("INSERT INTO order_items VALUES (?,?,?,?)", (item_id, order_id, pid, qty))
            item_id += 1
        order_id += 1

conn.commit()
conn.close()
print(f"Database created: {order_id-1} orders, {item_id-1} items, 30 customers, 15 products")
