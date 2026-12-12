"""Check every runnable library query against the live MySQL database.

Uses the connection settings from .env (DB_HOST, DB_PORT, DB_USER,
DB_PASSWORD, DB_NAME).
"""
import sys

import mysql.connector
from config import Config
from sql_library import QUERIES

conn = mysql.connector.connect(
    host=Config.DB_HOST, port=Config.DB_PORT, user=Config.DB_USER,
    password=Config.DB_PASSWORD, database=Config.DB_NAME,
)
failures = 0
for q in QUERIES:
    if not q["runnable"]:
        continue
    cur = conn.cursor()
    try:
        cur.execute(q["sql"])
        rows = cur.fetchall()
        cols = [c[0] for c in cur.description] if cur.description else []
        # A CALL can leave extra result sets; read them all.
        while cur.nextset():
            cur.fetchall()
        print(f"OK   {q['id']:02d} rows={len(rows)} cols={len(cols)}  {q['title']}")
    except Exception as exc:
        failures += 1
        print(f"FAIL {q['id']:02d} {q['title']}: {exc}")
    finally:
        cur.close()

# Trigger test with rollback so demo data is unchanged.
# Commit the read-only checks first so no transaction is open.
conn.commit()
cur = conn.cursor()
cur.execute("SELECT salary FROM employees WHERE employee_id = 1")
old = cur.fetchone()[0]
cur.execute("SELECT COUNT(*) FROM salary_history WHERE employee_id = 1")
before = cur.fetchone()[0]
cur.execute("UPDATE employees SET salary = %s WHERE employee_id = 1", (old + 1000,))
cur.execute("SELECT COUNT(*) FROM salary_history WHERE employee_id = 1")
after = cur.fetchone()[0]
conn.rollback()
cur.execute("SELECT COUNT(*) FROM salary_history WHERE employee_id = 1")
restored = cur.fetchone()[0]
print(f"TRIGGER history {before} -> {after}, after rollback {restored}; change={after - before}")
cur.close()
conn.close()
sys.exit(1 if failures else 0)
