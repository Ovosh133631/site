import sqlite3
import os
from datetime import datetime

DB_PATH = os.path.join(os.path.dirname(__file__), "hwid.db")


def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_connection()
    c = conn.cursor()
    c.execute("""
        CREATE TABLE IF NOT EXISTS admins (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            access_key TEXT UNIQUE NOT NULL
        )
    """)
    c.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            hwid TEXT UNIQUE NOT NULL,
            subscription_active INTEGER DEFAULT 0,
            banned INTEGER DEFAULT 0,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
    """)
    if c.execute("SELECT COUNT(*) FROM admins").fetchone()[0] == 0:
        c.execute("INSERT INTO admins (access_key) VALUES (?)", ("ADMIN_KEY_2026",))
    conn.commit()
    conn.close()


def check_access_key(key):
    conn = get_connection()
    row = conn.execute("SELECT id FROM admins WHERE access_key = ?", (key,)).fetchone()
    conn.close()
    return row is not None


def get_all_users():
    conn = get_connection()
    rows = conn.execute("SELECT * FROM users ORDER BY created_at DESC").fetchall()
    conn.close()
    return [dict(r) for r in rows]


def check_user(hwid):
    conn = get_connection()
    row = conn.execute("SELECT * FROM users WHERE hwid = ?", (hwid,)).fetchone()
    conn.close()
    return dict(row) if row else None


def grant_subscription(hwid):
    conn = get_connection()
    conn.execute(
        "INSERT INTO users (hwid, subscription_active, banned) VALUES (?, 1, 0) "
        "ON CONFLICT(hwid) DO UPDATE SET subscription_active = 1",
        (hwid,),
    )
    conn.commit()
    conn.close()


def revoke_subscription(hwid):
    conn = get_connection()
    conn.execute("UPDATE users SET subscription_active = 0 WHERE hwid = ?", (hwid,))
    conn.commit()
    conn.close()


def ban_user(hwid):
    conn = get_connection()
    conn.execute(
        "INSERT INTO users (hwid, subscription_active, banned) VALUES (?, 0, 1) "
        "ON CONFLICT(hwid) DO UPDATE SET banned = 1",
        (hwid,),
    )
    conn.commit()
    conn.close()


def unban_user(hwid):
    conn = get_connection()
    conn.execute("UPDATE users SET banned = 0 WHERE hwid = ?", (hwid,))
    conn.commit()
    conn.close()


def delete_user(hwid):
    conn = get_connection()
    conn.execute("DELETE FROM users WHERE hwid = ?", (hwid,))
    conn.commit()
    conn.close()
