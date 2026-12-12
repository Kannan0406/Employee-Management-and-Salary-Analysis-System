"""Pytest fixtures. The suite uses a separate database, never the demo data."""
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

# The test database name must be set before config.py is imported.
# Host, port, user and password come from the project's .env file.
os.environ["DB_NAME"] = "employee_management_test"

import mysql.connector  # noqa: E402
import pytest  # noqa: E402

from config import Config  # noqa: E402
from init_db import initialize_database  # noqa: E402

TEST_DATABASE = "employee_management_test"


@pytest.fixture(scope="session", autouse=True)
def test_database():
    counts = initialize_database(TEST_DATABASE, with_sample=True)
    assert counts["employees"] == 54
    assert counts["departments"] == 6
    yield counts

    connection = mysql.connector.connect(
        host=Config.DB_HOST,
        port=Config.DB_PORT,
        user=Config.DB_USER,
        password=Config.DB_PASSWORD,
    )
    cursor = connection.cursor()
    cursor.execute(f"DROP DATABASE IF EXISTS {TEST_DATABASE}")
    connection.commit()
    cursor.close()
    connection.close()


@pytest.fixture(scope="session")
def app_module():
    from app import app

    app.config.update(TESTING=True)
    return app


@pytest.fixture()
def client(app_module):
    return app_module.test_client()


@pytest.fixture()
def query():
    """Run SQL inside a short-lived app context (for test checks only)."""
    from app import app
    from db import query_all, query_one

    def _one(sql, params=()):
        with app.app_context():
            return query_one(sql, params)

    def _all(sql, params=()):
        with app.app_context():
            return query_all(sql, params)

    return {"one": _one, "all": _all}
