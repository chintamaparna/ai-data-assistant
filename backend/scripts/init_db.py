import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).resolve().parents[1] / "data" / "business.db"
DB_PATH.parent.mkdir(parents=True, exist_ok=True)


def initialize_database():
    connection = sqlite3.connect(DB_PATH)
    cursor = connection.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS customers (
            customer_id INTEGER PRIMARY KEY,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            city TEXT NOT NULL,
            country TEXT NOT NULL,
            created_at DATE NOT NULL
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS products (
            product_id INTEGER PRIMARY KEY,
            name TEXT NOT NULL,
            category TEXT NOT NULL,
            price REAL NOT NULL,
            stock_quantity INTEGER NOT NULL
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS orders (
            order_id INTEGER PRIMARY KEY,
            customer_id INTEGER NOT NULL,
            order_date DATE NOT NULL,
            status TEXT NOT NULL,
            FOREIGN KEY (customer_id) REFERENCES customers(customer_id)
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS order_items (
            item_id INTEGER PRIMARY KEY,
            order_id INTEGER NOT NULL,
            product_id INTEGER NOT NULL,
            quantity INTEGER NOT NULL,
            unit_price REAL NOT NULL,
            FOREIGN KEY (order_id) REFERENCES orders(order_id),
            FOREIGN KEY (product_id) REFERENCES products(product_id)
        )
    """)

    if cursor.execute("SELECT COUNT(*) FROM customers").fetchone()[0] == 0:
        cursor.executemany("""
            INSERT INTO customers
            VALUES (?, ?, ?, ?, ?, ?)
        """, [
            (1, "Alice Smith", "alice@example.com", "Berlin", "Germany", "2025-01-10"),
            (2, "Bob Johnson", "bob@example.com", "Munich", "Germany", "2025-02-15"),
            (3, "Charlie Brown", "charlie@example.com", "Hamburg", "Germany", "2025-03-20"),
            (4, "Diana Miller", "diana@example.com", "Stuttgart", "Germany", "2025-04-05"),
            (5, "Ethan Wilson", "ethan@example.com", "Frankfurt", "Germany", "2025-05-12"),
        ])

    if cursor.execute("SELECT COUNT(*) FROM products").fetchone()[0] == 0:
        cursor.executemany("""
            INSERT INTO products
            VALUES (?, ?, ?, ?, ?)
        """, [
            (1, "Laptop Pro", "Electronics", 1200.00, 25),
            (2, "Wireless Mouse", "Accessories", 25.00, 150),
            (3, "Mechanical Keyboard", "Accessories", 85.00, 70),
            (4, "Monitor 27 inch", "Electronics", 300.00, 40),
            (5, "USB-C Hub", "Accessories", 45.00, 100),
        ])

    if cursor.execute("SELECT COUNT(*) FROM orders").fetchone()[0] == 0:
        cursor.executemany("""
            INSERT INTO orders
            VALUES (?, ?, ?, ?)
        """, [
            (101, 1, "2025-10-05", "completed"),
            (102, 2, "2025-10-12", "completed"),
            (103, 1, "2025-11-02", "pending"),
            (104, 3, "2025-11-15", "completed"),
            (105, 4, "2025-12-01", "completed"),
            (106, 5, "2025-12-10", "cancelled"),
            (107, 2, "2025-12-12", "completed"),
            (108, 4, "2025-12-14", "pending"),
        ])

    if cursor.execute("SELECT COUNT(*) FROM order_items").fetchone()[0] == 0:
        cursor.executemany("""
            INSERT INTO order_items
            (item_id, order_id, product_id, quantity, unit_price)
            VALUES (?, ?, ?, ?, ?)
        """, [
            (1, 101, 1, 1, 1200.00),
            (2, 101, 2, 2, 25.00),
            (3, 102, 4, 2, 300.00),
            (4, 103, 3, 1, 85.00),
            (5, 104, 2, 3, 25.00),
            (6, 105, 1, 1, 1200.00),
            (7, 105, 5, 2, 45.00),
            (8, 106, 3, 2, 85.00),
            (9, 107, 4, 1, 300.00),
            (10, 107, 5, 1, 45.00),
            (11, 108, 1, 1, 1200.00),
        ])

    connection.commit()
    connection.close()

    print(f"Database initialized successfully: {DB_PATH}")


if __name__ == "__main__":
    initialize_database()