"""Create the database by running the SQL files in the correct order.

Usage:
    python init_db.py                 # normal setup (employee_management)
    python init_db.py --database employee_management_test
    python init_db.py --no-sample     # schema only

The same splitter is used by the tests. It understands MySQL's
DELIMITER command, which is needed for stored procedures and triggers.
"""
import argparse
import re
from pathlib import Path

import mysql.connector
from mysql.connector import Error

from config import Config

BASE_DIR = Path(__file__).resolve().parent
SQL_FILES = [
    "database/schema.sql",
    "database/sample_data.sql",
    "database/views.sql",
    "database/procedures.sql",
    "database/triggers.sql",
    "database/indexes.sql",
]


def split_statements(sql: str):
    """Split a MySQL script into single statements, honouring DELIMITER."""
    delimiter = ";"
    statements = []
    buffer = []

    for raw_line in sql.splitlines():
        line = raw_line.strip()
        if not line or line.startswith("--") or line.startswith("#"):
            continue
        if line.upper().startswith("DELIMITER "):
            delimiter = line.split(None, 1)[1].strip()
            continue
        buffer.append(raw_line)
        current = "\n".join(buffer).rstrip()
        if current.endswith(delimiter):
            statement = current[: -len(delimiter)].strip()
            if statement:
                statements.append(statement)
            buffer = []
    if buffer:
        rest = "\n".join(buffer).strip()
        if rest:
            statements.append(rest)
    return statements


def load_sql(path: Path, database: str):
    text = path.read_text(encoding="utf-8")
    if database != "employee_management":
        # Only used for an isolated test database.
        text = re.sub(r"\bemployee_management\b", database, text)
    return split_statements(text)


def initialize_database(database: str = None, with_sample: bool = True):
    """Run the scripts as root/admin user. Returns a list of counts."""
    database = database or Config.DB_NAME
    connection = mysql.connector.connect(
        host=Config.DB_HOST,
        port=Config.DB_PORT,
        user=Config.DB_USER,
        password=Config.DB_PASSWORD,
        connection_timeout=Config.DB_CONNECT_TIMEOUT,
        charset="utf8mb4",
        autocommit=True,
    )
    cursor = connection.cursor()
    executed = 0
    try:
        for relative in SQL_FILES:
            if not with_sample and relative.endswith("sample_data.sql"):
                continue
            path = BASE_DIR / relative
            if not path.exists():
                print(f"SKIP (missing): {relative}")
                continue
            statements = load_sql(path, database)
            for statement in statements:
                cursor.execute(statement)
                executed += 1
            print(f"OK  {relative}: {len(statements)} statements")
    finally:
        cursor.close()
        connection.close()

    # Verify the result.
    connection = mysql.connector.connect(
        host=Config.DB_HOST,
        port=Config.DB_PORT,
        user=Config.DB_USER,
        password=Config.DB_PASSWORD,
        database=database,
        charset="utf8mb4",
    )
    cursor = connection.cursor()
    counts = {}
    try:
        for table in ("departments", "employees", "attendance", "salary_history"):
            cursor.execute(f"SELECT COUNT(*) FROM {table}")
            counts[table] = cursor.fetchone()[0]
    finally:
        cursor.close()
        connection.close()
    counts["statements_executed"] = executed
    counts["database"] = database
    return counts


def main():
    parser = argparse.ArgumentParser(description="Create the MySQL database.")
    parser.add_argument("--database", default=Config.DB_NAME)
    parser.add_argument("--no-sample", action="store_true")
    args = parser.parse_args()
    try:
        counts = initialize_database(args.database, not args.no_sample)
    except Error as exc:
        print(f"MySQL error: {exc}")
        print("Check DB_HOST, DB_PORT, DB_USER and DB_PASSWORD in .env.")
        raise SystemExit(1)
    print("\nDatabase ready.")
    for key, value in counts.items():
        print(f"  {key}: {value}")


if __name__ == "__main__":
    main()
