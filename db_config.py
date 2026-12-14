import os
import sqlite3
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = Path(os.getenv("DB_PATH", BASE_DIR / "study_notes.db"))
DB_TIMEOUT = float(os.getenv("DB_TIMEOUT", "10.0"))
CHECK_SAME_THREAD = os.getenv("DB_CHECK_SAME_THREAD", "false").lower() == "true"

# অনুমোদিত ডেটা টাইপ ও শর্তের কনফিগারেশন (Python স্তরে রেফারেন্স ও ভ্যালিডেশনের জন্য)
ALLOWED_STATUSES = ("draft", "published", "archived")
MIN_TITLE_LENGTH = 3
MAX_TITLE_LENGTH = 120

# SQLite ডেটা টাইপ ও শর্ত (Constraints) সহ টেবিল স্কিমা
SCHEMA_SQL = """
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT NOT NULL UNIQUE CHECK (length(trim(username)) >= 3),
    email TEXT NOT NULL UNIQUE CHECK (instr(email, '@') > 1),
    is_active INTEGER NOT NULL DEFAULT 1 CHECK (is_active IN (0, 1)),
    created_at TEXT NOT NULL DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS notes (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    title TEXT NOT NULL CHECK (length(trim(title)) BETWEEN 3 AND 120),
    content TEXT NOT NULL DEFAULT '',
    priority INTEGER NOT NULL DEFAULT 2 CHECK (priority BETWEEN 1 AND 5),
    status TEXT NOT NULL DEFAULT 'draft' CHECK (status IN ('draft', 'published', 'archived')),
    updated_at TEXT NOT NULL DEFAULT (datetime('now')),
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);
"""


def get_connection() -> sqlite3.Connection:
    """কনফিগার করা SQLite Connection রিটার্ন করে।"""
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(
        DB_PATH,
        timeout=DB_TIMEOUT,
        check_same_thread=CHECK_SAME_THREAD,
    )
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    conn.execute("PRAGMA journal_mode =  WAL;")
    return conn


def init_db() -> None:
    """সংজ্ঞায়িত ডেটা টাইপ ও শর্ত অনুযায়ী টেবিল তৈরি করে।"""
    conn = get_connection()
    try:
        conn.executescript(SCHEMA_SQL)
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


if __name__ == "__main__":
    init_db()
    print(f"Database initialized at: {DB_PATH}")