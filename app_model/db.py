
"""
db.py - Week 10: database connection.
"""

import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).parent.parent / "DATA" / "app.db"


def connect_database(path=DB_PATH):
    """Connect to the database, creating it if necessary."""
    path.parent.mkdir(exist_ok=True)
    return sqlite3.connect(path)
