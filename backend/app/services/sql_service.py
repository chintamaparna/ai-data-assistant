import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).resolve().parents[2] / "data" / "business.db"


def get_top_customers(limit: int = 5):
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row

    try:
        query = """
            SELECT
                c.customer_id,
                c.name,
                c.city,
                ROUND(SUM(oi.quantity * oi.unit_price), 2) AS total_spent
            FROM customers c
            JOIN orders o
                ON c.customer_id = o.customer_id
            JOIN order_items oi
                ON o.order_id = oi.order_id
            WHERE o.status = 'completed'
            GROUP BY c.customer_id, c.name, c.city
            ORDER BY total_spent DESC
            LIMIT ?
        """

        rows = connection.execute(query, (limit,)).fetchall()

        return [dict(row) for row in rows]

    finally:
        connection.close()


def get_pending_order_count():
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row

    try:
        query = """
            SELECT COUNT(*) AS pending_order_count
            FROM orders
            WHERE status = 'pending'
        """

        row = connection.execute(query).fetchone()
        return dict(row)

    finally:
        connection.close()

def get_order_count_by_status(status: str):
    allowed_statuses = {"pending", "completed", "cancelled"}

    if status not in allowed_statuses:
        raise ValueError(f"Unsupported order status: {status}")

    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row

    try:
        query = """
            SELECT COUNT(*) AS order_count
            FROM orders
            WHERE status = ?
        """

        row = connection.execute(query, (status,)).fetchone()

        return {
            "status": status,
            "order_count": row["order_count"],
        }

    finally:
        connection.close()


def get_total_completed_revenue():
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row

    try:
        query = """
            SELECT
                ROUND(COALESCE(SUM(oi.quantity * oi.unit_price), 0), 2)
                AS total_revenue
            FROM orders o
            JOIN order_items oi
                ON o.order_id = oi.order_id
            WHERE o.status = 'completed'
        """

        row = connection.execute(query).fetchone()
        return dict(row)

    finally:
        connection.close()


def get_revenue_by_customer():
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row

    try:
        query = """
            SELECT
                c.customer_id,
                c.name,
                c.city,
                ROUND(
                    SUM(oi.quantity * oi.unit_price), 2
                ) AS total_revenue
            FROM customers c
            JOIN orders o
                ON c.customer_id = o.customer_id
            JOIN order_items oi
                ON o.order_id = oi.order_id
            WHERE o.status = 'completed'
            GROUP BY c.customer_id, c.name, c.city
            ORDER BY total_revenue DESC
        """

        rows = connection.execute(query).fetchall()
        return [dict(row) for row in rows]

    finally:
        connection.close()
