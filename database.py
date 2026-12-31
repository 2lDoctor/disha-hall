"""SQLite connection helper and queries for the disha-hall booking app.

All database access goes through :func:`get_db`. :func:`init_db` creates the
schema from ``schema.sql`` and seeds the six default courts. :func:`seed_courts`
inserts Court 1..Court 6 when the courts table is empty.
"""

import os
import sqlite3

SCHEMA_PATH = os.path.join(os.path.dirname(__file__), "schema.sql")

COURT_NAMES = [f"Court {i}" for i in range(1, 7)]


def get_db(path):
    """Open a SQLite connection to *path*.

    Rows are returned as :class:`sqlite3.Row` so they can be accessed by
    column name or index. The connection is *not* initialized here; call
    :func:`init_db` first to create the schema and seed data.
    """
    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row
    return conn


def init_db(path):
    """Create the tables from ``schema.sql`` and seed the six courts.

    Idempotent: safe to run on every startup. Existing data is preserved.
    """
    conn = get_db(path)
    try:
        with open(SCHEMA_PATH, "r", encoding="utf-8") as f:
            conn.executescript(f.read())
        seed_courts(conn)
        conn.commit()
    finally:
        conn.close()


def seed_courts(conn):
    """Insert Court 1..Court 6 if the courts table is empty."""
    existing = conn.execute("SELECT COUNT(*) AS c FROM courts").fetchone()[0]
    if existing:
        return
    conn.executemany(
        "INSERT INTO courts (name, is_active) VALUES (?, 1)",
        [(name,) for name in COURT_NAMES],
    )
    conn.commit()
