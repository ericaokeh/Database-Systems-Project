"""
db.py — Database connection and initialization for the Grade Book.
"""
import sqlite3
import os

_DIR = os.path.dirname(os.path.abspath(__file__))
SCHEMA_PATH = os.path.join(_DIR, "schema.sql")
SAMPLE_DATA_PATH = os.path.join(_DIR, "sample_data.sql")


def get_connection(db_path: str = ":memory:") -> sqlite3.Connection:
    """Return a SQLite connection with FK enforcement and named-column rows."""
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def initialize_db(conn: sqlite3.Connection, load_sample_data: bool = True) -> None:
    """Create schema and optionally load sample data."""
    with open(SCHEMA_PATH, "r") as f:
        conn.executescript(f.read())
    if load_sample_data:
        with open(SAMPLE_DATA_PATH, "r") as f:
            conn.executescript(f.read())
    conn.commit()
