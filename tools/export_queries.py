"""Generate database/queries.sql from sql_library.py.

Run from the project root:
    python tools/export_queries.py
"""
from pathlib import Path

from sql_library import QUERIES

out = [
    "-- ============================================================",
    "-- Employee Management and Salary Analysis System",
    "-- File: database/queries.sql",
    "-- Purpose: 51 practical SQL queries with comments.",
    "-- Run after database/schema.sql, sample_data.sql, views.sql,",
    "-- procedures.sql and triggers.sql.",
    "-- Note: the last five entries are write/DDL examples. Do not",
    "-- run them casually on the demo database.",
    "-- ============================================================",
    "",
    "USE employee_management;",
    "",
]

for query in QUERIES:
    out.extend([
        "-- ============================================================",
        f"-- Query {query['id']:02d}: {query['title']}",
        f"-- Concept: {query['concept']}",
        f"-- Problem: {query['problem']}",
        f"-- Explanation: {query['explanation']}",
        f"-- Expected output: {query['expected']}",
        "-- ============================================================",
    ])
    if query["runnable"]:
        out.append(query["sql"].rstrip() + ";")
    else:
        out.append("-- Write/DDL example only. It is commented out so this file")
        out.append("-- can be executed without changing the demo data.")
        for line in query["sql"].rstrip().splitlines():
            out.append(f"-- {line}" if line else "--")
    out.append("")

Path("database/queries.sql").write_text("\n".join(out), encoding="utf-8")
print(f"Wrote {len(QUERIES)} queries to database/queries.sql")
