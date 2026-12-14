import sqlite3
from typing import Any

from db_config import get_connection, init_db


# ==================== USER OPERATIONS ====================

def create_user(username: str, email: str, is_active: int = 1) -> int:
    """নতুন ইউজার তৈরি করে এবং নতুন ইউজারের ID রিটার্ন করে।"""
    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute(
            """
            INSERT INTO users (username, email, is_active)
            VALUES (?, ?, ?)
            """,
            (username.strip(), email.strip().lower(), is_active),
        )
        conn.commit()
        return int(cursor.lastrowid)
    except sqlite3.IntegrityError as exc:
        conn.rollback()
        raise ValueError(f"User creation failed (duplicate or invalid data): {exc}") from exc
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def get_user_by_id(user_id: int) -> dict[str, Any] | None:
    """ID দিয়ে একটি ইউজারের তথ্য রিটার্ন করে; না পেলে None দেয়।"""
    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM users WHERE id = ?", (user_id,))
        row = cursor.fetchone()
        return dict(row) if row else None
    finally:
        conn.close()


def list_users() -> list[dict[str, Any]]:
    """সব ইউজারের তালিকা রিটার্ন করে।"""
    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM users ORDER BY id ASC")
        rows = cursor.fetchall()
        return [dict(row) for row in rows]
    finally:
        conn.close()


# ==================== NOTE OPERATIONS ====================

def create_note(
    user_id: int,
    title: str,
    content: str = "",
    priority: int = 2,
    status: str = "draft",
) -> int:
    """নতুন নোট তৈরি করে এবং নতুন নোটের ID রিটার্ন করে।"""
    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute(
            """
            INSERT INTO notes (user_id, title, content, priority, status)
            VALUES (?, ?, ?, ?, ?)
            """,
            (user_id, title.strip(), content, priority, status),
        )
        conn.commit()
        return int(cursor.lastrowid)
    except sqlite3.IntegrityError as exc:
        conn.rollback()
        raise ValueError(f"Note creation failed (invalid user_id or constraint): {exc}") from exc
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def get_note_by_id(note_id: int) -> dict[str, Any] | None:
    """ID দিয়ে একটি নোট রিটার্ন করে; না পেলে None দেয়।"""
    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM notes WHERE id = ?", (note_id,))
        row = cursor.fetchone()
        return dict(row) if row else None
    finally:
        conn.close()


def list_notes(
    user_id: int | None = None,
    status: str | None = None,
) -> list[dict[str, Any]]:
    """ফিল্টার অনুযায়ী নোটগুলোর তালিকা রিটার্ন করে।"""
    query = "SELECT * FROM notes WHERE 1=1"
    params: list[Any] = []

    if user_id is not None:
        query += " AND user_id = ?"
        params.append(user_id)

    if status is not None:
        query += " AND status = ?"
        params.append(status)

    query += " ORDER BY updated_at DESC, id DESC"

    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute(query, params)
        rows = cursor.fetchall()
        return [dict(row) for row in rows]
    finally:
        conn.close()


def update_note(
    note_id: int,
    title: str | None = None,
    content: str | None = None,
    priority: int | None = None,
    status: str | None = None,
) -> bool:
    """নোটের নির্দিষ্ট ফিল্ড আপডেট করে এবং আপডেট হলে True রিটার্ন করে।"""
    updates: list[str] = []
    params: list[Any] = []

    if title is not None:
        updates.append("title = ?")
        params.append(title.strip())

    if content is not None:
        updates.append("content = ?")
        params.append(content)

    if priority is not None:
        updates.append("priority = ?")
        params.append(priority)

    if status is not None:
        updates.append("status = ?")
        params.append(status)

    if not updates:
        return False

    updates.append("updated_at = datetime('now')")
    params.append(note_id)

    query = f"UPDATE notes SET {', '.join(updates)} WHERE id = ?"

    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute(query, params)
        conn.commit()
        return cursor.rowcount > 0
    except sqlite3.IntegrityError as exc:
        conn.rollback()
        raise ValueError(f"Note update failed (constraint violation): {exc}") from exc
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def delete_note(note_id: int) -> bool:
    """ID অনুযায়ী নোট ডিলিট করে এবং ডিলিট হলে True রিটার্ন করে।"""
    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute("DELETE FROM notes WHERE id = ?", (note_id,))
        conn.commit()
        return cursor.rowcount > 0
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


if __name__ == "__main__":
    init_db()
    uid = create_user("siyam_dev", "siyam@example.com")
    nid = create_note(uid, "SQLite Operations", "Testing CRUD in Python", priority=3, status="published")
    print("Created Note:", get_note_by_id(nid))
    update_note(nid, status="archived")
    print("Updated Note:", get_note_by_id(nid))
    delete_note(nid)
    print("Notes after delete:", list_notes(user_id=uid))