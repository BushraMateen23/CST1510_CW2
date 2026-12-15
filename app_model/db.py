import sqlite3
from pathlib import Path


def connect_database(path="DATA/app.db"):
    """Open (or create) the database file. The only file that knows its location."""
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    return sqlite3.connect(path)
