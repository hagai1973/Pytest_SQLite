import sqlite3
import pytest

DB_PATH = r"C:\Users\hagai\Downloads\w3schools_sample_full.db"


@pytest.fixture(scope="session")
def db():
    """Session-scoped SQLite connection."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row  # allows column access by name
    yield conn
    conn.close()
