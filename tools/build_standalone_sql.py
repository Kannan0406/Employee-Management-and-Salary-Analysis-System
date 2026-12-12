"""Build Employee_Management_SQL_Project.sql from the database files.

Run from the project root:
    python tools/build_standalone_sql.py
"""
from pathlib import Path

ORDER = [
    ("database/schema.sql", "1. DATABASE AND TABLES"),
    ("database/sample_data.sql", "2. SAMPLE DATA"),
    ("database/views.sql", "3. VIEWS"),
    ("database/procedures.sql", "4. STORED PROCEDURES"),
    ("database/triggers.sql", "5. TRIGGERS"),
    ("database/indexes.sql", "6. INDEXES"),
    ("database/queries.sql", "7. PRACTICAL QUERIES"),
]

header = """-- ================================================================
-- Employee Management and Salary Analysis System
-- Complete standalone MySQL 8.0 script
-- ================================================================
-- How to run:
--   1. Open MySQL Workbench and connect to your local server.
--   2. Open this file.
--   3. Run the whole script (the lightning icon).
--   4. Refresh the SCHEMAS panel and open employee_management.
--
-- This script creates the database, tables, sample data, views,
-- stored procedures, triggers, indexes and 51 commented queries.
-- Write examples at the end of section 7 are commented out, so the
-- script can be run repeatedly without changing the demo data.
--
-- Execution order: schema -> sample data -> views -> procedures
-- -> triggers -> indexes -> queries.
-- ================================================================

"""

parts = [header]
for relative, title in ORDER:
    path = Path(relative)
    content = path.read_text(encoding="utf-8").strip()
    parts.append(
        "\n-- ================================================================\n"
        f"-- SECTION {title}\n"
        "-- ================================================================\n\n"
        f"{content}\n"
    )

output = Path("Employee_Management_SQL_Project.sql")
output.write_text("".join(parts), encoding="utf-8")
print(f"Wrote {output} ({output.stat().st_size} bytes)")
