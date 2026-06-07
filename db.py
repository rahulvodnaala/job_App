"""
db.py — Shared database helper.
All pages import get_conn() from here so the DB path is always consistent.
"""
import sqlite3, os

DB_PATH = os.path.join(os.path.dirname(__file__), "jobs.db")

def get_conn():
    """Return a SQLite connection with row-dict access."""
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn
