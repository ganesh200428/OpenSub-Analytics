import logging

import psycopg2
from psycopg2.extras import RealDictCursor

from backend import config

logger = logging.getLogger(__name__)


def get_connection():
    """Create a new database connection."""
    try:
        conn = psycopg2.connect(
            host=config.DB_HOST,
            port=config.DB_PORT,
            dbname=config.DB_NAME,
            user=config.DB_USER,
            password=config.DB_PASSWORD,
        )
        return conn
    except psycopg2.Error:
        logger.exception("Database connection failed")
        raise


def fetch_all(query, params=None):
    """Run a query and return all rows as dictionaries."""
    conn = get_connection()
    try:
        with conn.cursor(cursor_factory=RealDictCursor) as cur:
            cur.execute(query, params)
            rows = cur.fetchall()
        return rows
    except Exception:
        logger.exception("Query failed")
        raise
    finally:
        conn.close()


def fetch_one(query, params=None):
    """Run a query and return a single row as a dictionary."""
    conn = get_connection()
    try:
        with conn.cursor(cursor_factory=RealDictCursor) as cur:
            cur.execute(query, params)
            row = cur.fetchone()
        return row
    except Exception:
        logger.exception("Query failed")
        raise
    finally:
        conn.close()


def execute_query(query, params=None):
    """Run a query that modifies data."""
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(query, params)
        conn.commit()
    except Exception:
        conn.rollback()
        logger.exception("Execution failed")
        raise
    finally:
        conn.close()
