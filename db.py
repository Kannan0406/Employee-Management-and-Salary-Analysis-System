"""Small MySQL helper layer.

Every SQL statement uses placeholders (%s) and parameters, never string
formatting, so user input cannot change the SQL structure.
"""
import time as time_module
from contextlib import contextmanager
from datetime import date, datetime, time
from decimal import Decimal

import mysql.connector
from flask import g
from mysql.connector import Error

from config import Config


class DatabaseError(Exception):
    """A readable database error that the routes can show to the user."""

    def __init__(self, message, errno=None):
        super().__init__(message)
        self.errno = errno


def _connect(with_database: bool = True):
    params = {
        "host": Config.DB_HOST,
        "port": Config.DB_PORT,
        "user": Config.DB_USER,
        "password": Config.DB_PASSWORD,
        "charset": "utf8mb4",
        "autocommit": False,
        "connection_timeout": Config.DB_CONNECT_TIMEOUT,
    }
    if with_database:
        params["database"] = Config.DB_NAME
    try:
        return mysql.connector.connect(**params)
    except Error as exc:
        raise DatabaseError(
            f"Cannot connect to MySQL at {Config.DB_HOST}:{Config.DB_PORT}. "
            f"Check .env and the server. Details: {exc.msg}"
        ) from exc


def get_db():
    """One connection per request, stored on Flask's g object."""
    if "db" not in g:
        g.db = _connect()
        return g.db
    try:
        if not g.db.is_connected():
            g.db.reconnect(attempts=1, delay=0)
    except Error as exc:
        raise DatabaseError(f"MySQL connection was lost: {exc.msg}") from exc
    return g.db


def close_db(_exception=None):
    connection = g.pop("db", None)
    if connection is not None and connection.is_connected():
        connection.close()


def query_all(sql: str, params=()):
    """Run a SELECT and return a list of dictionaries."""
    cursor = get_db().cursor(dictionary=True)
    try:
        cursor.execute(sql, params)
        return cursor.fetchall()
    except Error as exc:
        raise DatabaseError(exc.msg, exc.errno) from exc
    finally:
        cursor.close()


def query_one(sql: str, params=()):
    """Run a SELECT and return one dictionary, or None."""
    cursor = get_db().cursor(dictionary=True)
    try:
        cursor.execute(sql, params)
        return cursor.fetchone()
    except Error as exc:
        raise DatabaseError(exc.msg, exc.errno) from exc
    finally:
        cursor.close()


def execute(sql: str, params=()):
    """Run INSERT/UPDATE/DELETE, commit, and return the new row id."""
    connection = get_db()
    cursor = connection.cursor()
    try:
        cursor.execute(sql, params)
        connection.commit()
        return cursor.lastrowid
    except Error as exc:
        connection.rollback()
        raise DatabaseError(exc.msg, exc.errno) from exc
    finally:
        cursor.close()


@contextmanager
def transaction():
    """Group several statements. Commit on success, rollback on error."""
    connection = get_db()
    cursor = connection.cursor(dictionary=True)
    try:
        yield cursor
        connection.commit()
    except Exception:
        connection.rollback()
        raise
    finally:
        cursor.close()


def run_read_query(sql: str):
    """Run one whitelisted read-only statement and return columns, rows, ms.

    Extra result sets from a stored procedure are consumed so the
    connection stays usable.
    """
    cursor = get_db().cursor(dictionary=True)
    started = time_module.perf_counter()
    try:
        cursor.execute(sql)
        rows = cursor.fetchall() if cursor.description else []
        columns = [item[0] for item in cursor.description] if cursor.description else []
        while cursor.nextset():
            if cursor.description:
                cursor.fetchall()
        elapsed = round((time_module.perf_counter() - started) * 1000, 2)
        return columns, rows, elapsed
    except Error as exc:
        raise DatabaseError(exc.msg, exc.errno) from exc
    finally:
        cursor.close()


def json_value(value):
    """Convert MySQL values to JSON-friendly values for the query runner."""
    if isinstance(value, Decimal):
        return float(value)
    if isinstance(value, (datetime, date, time)):
        return str(value)
    return value
