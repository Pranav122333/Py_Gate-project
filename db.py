import os
import sqlite3

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "pygate.db")


def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row   # lets us read columns by name
    return conn


def init_db():
    """Delete the old database and rebuild it from the SQL files."""
    if os.path.exists(DB_PATH):
        os.remove(DB_PATH)
    conn = get_db()
    for filename in ("schema.sql", "seed.sql"):
        with open(os.path.join(BASE_DIR, filename)) as f:
            conn.executescript(f.read())
    conn.commit()
    conn.close()
    print("Database ready")


if __name__ == "__main__":
    init_db()