
import sqlite3
from pathlib import Path

import sqlglot
from sqlglot import exp
from langchain_openai import ChatOpenAI
from dotenv import load_dotenv

from app.services.sql_service import DB_PATH


BACKEND_DIR = Path(__file__).resolve().parents[2]
load_dotenv(BACKEND_DIR / ".env")


SCHEMA = """
Database: SQLite

Table: customers
- customer_id INTEGER PRIMARY KEY
- name TEXT
- email TEXT
- city TEXT
- country TEXT
- created_at DATE

Table: products
- product_id INTEGER PRIMARY KEY
- name TEXT
- category TEXT
- price REAL
- stock_quantity INTEGER

Table: orders
- order_id INTEGER PRIMARY KEY
- customer_id INTEGER
- order_date DATE
- status TEXT

Table: order_items
- item_id INTEGER PRIMARY KEY
- order_id INTEGER
- product_id INTEGER
- quantity INTEGER
- unit_price REAL

Relationships:
- customers.customer_id = orders.customer_id
- orders.order_id = order_items.order_id
- products.product_id = order_items.product_id

Business rules:
- Valid order statuses: pending, completed, cancelled.
- Completed revenue = SUM(quantity * unit_price).
- Only completed orders count toward completed sales revenue.
- Customer spending includes completed orders only.
"""


def generate_sql(question: str) -> str:
    llm = ChatOpenAI(model="gpt-6.2-sol")

    response = llm.invoke([
        (
            "system",
            f"""
You are an expert SQLite query generator.

Generate exactly one SQL SELECT query to answer the user's question.

Database schema:
{SCHEMA}

Rules:
- Generate SQLite-compatible SQL.
- Use only the four supplied tables.
- Never generate INSERT, UPDATE, DELETE, DROP, ALTER,
  CREATE, REPLACE, PRAGMA, ATTACH, or DETACH.
- Generate exactly one read-only SELECT query.
- Do not use markdown fences.
- Return only SQL or the exact word UNSUPPORTED.
- Use completed orders for completed revenue calculations.
- If the question contains both document-related and database-related questions, generate SQL only for the database-related part.
- Never include policy explanations or invented text as SQL columns.
- Every selected value must come from database columns or database calculations.
- Do not use hardcoded text or string literals as result columns.
- Focus only on information that can be retrieved from the database.
- Before generating SQL, determine whether the question can be answered using the supplied database schema.
- If the question requires information that does not exist in the schema, return exactly: UNSUPPORTED
- Do not generate empty queries, placeholder queries, or queries using WHERE 0 to represent unsupported questions.
- Do not assume that employees, sales targets, or other entities exist unless they appear in the schema.
"""
        ),
        ("human", question),
    ])

    sql = response.content.strip()

    if sql.startswith("```"):
        sql = sql.replace("```sql", "").replace("```", "").strip()

    return sql



def validate_sql(sql: str):
    statements = sqlglot.parse(sql, read="sqlite")

    if len(statements) != 1 or statements[0] is None:
        raise ValueError("Only one SQL statement is allowed.")

    statement = statements[0]

    if not isinstance(statement, exp.Select):
        raise ValueError("Only SELECT queries are allowed.")

    allowed_tables = {
        "customers",
        "products",
        "orders",
        "order_items",
    }

    # Check every table reference, including nested queries.
    for table in statement.find_all(exp.Table):
        if (
            table.name.lower() not in allowed_tables
            or table.db
            or table.catalog
        ):
            raise ValueError(f"Table not allowed: {table.name}")

    # Reject SELECT INTO and other potentially unsafe constructs.
    forbidden_nodes = (
        exp.Into,
        exp.Command,
    )

    for node_type in forbidden_nodes:
        if statement.find(node_type):
            raise ValueError("Unsafe SQL construct detected.")

    # Reject potentially dangerous or unnecessary functions.
    forbidden_functions = {
        "load_extension",
        "readfile",
        "writefile",
    }

    for function in statement.find_all(exp.Func):
        function_name = function.sql_name().lower()

        if function_name in forbidden_functions:
            raise ValueError(f"SQL function not allowed: {function_name}")

    return statement.sql(dialect="sqlite")


def execute_read_only_sql(sql: str):
    validated_sql = validate_sql(sql)

    connection = sqlite3.connect(
        f"file:{DB_PATH}?mode=ro",
        uri=True,
        timeout=5,
    )

    connection.row_factory = sqlite3.Row

    allowed_tables = {
        "customers",
        "products",
        "orders",
        "order_items",
    }

    def authorize(action, arg1, arg2, database_name, trigger_name):
        if action == sqlite3.SQLITE_SELECT:
            return sqlite3.SQLITE_OK

        if action == sqlite3.SQLITE_READ:
            if arg1 in allowed_tables:
                return sqlite3.SQLITE_OK
            return sqlite3.SQLITE_DENY

        if action == sqlite3.SQLITE_FUNCTION:
            function_name = (arg2 or arg1 or "").lower()
            if function_name == "load_extension":
                return sqlite3.SQLITE_DENY
            return sqlite3.SQLITE_OK

        return sqlite3.SQLITE_DENY

    connection.set_authorizer(authorize)


    try:
        connection.set_progress_handler(
            lambda: 1,
            100000,
        )

        cursor = connection.execute(validated_sql)

        rows = cursor.fetchmany(100)

        return [dict(row) for row in rows]

    finally:
        connection.close()



def answer_sql_question(question: str):
    sql = generate_sql(question)

    if sql.strip().upper() == "UNSUPPORTED":
        return {
            "unsupported": True,
            "answer": (
                "The database does not contain the information "
                "needed to answer this question."
            ),
            "generated_sql": None,
            "data": [],
        }

    validated_sql = validate_sql(sql)

    data = execute_read_only_sql(validated_sql)

    return {
        "unsupported": False,
        "answer": None,
        "generated_sql": validated_sql,
        "data": data,
    }
