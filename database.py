
import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent / "careernova.db"


def get_connection():
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


def create_tables():
    with get_connection() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS chats (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL DEFAULT 'New Chat',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        conn.execute("""
            CREATE TABLE IF NOT EXISTS messages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                chat_id INTEGER NOT NULL,
                role TEXT NOT NULL,
                content TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (chat_id) REFERENCES chats(id)
                    ON DELETE CASCADE
            )
        """)


def create_chat(title="New Chat"):
    with get_connection() as conn:
        cursor = conn.execute(
            "INSERT INTO chats (title) VALUES (?)",
            (title,)
        )
        return cursor.lastrowid


def get_chats():
    with get_connection() as conn:
        return conn.execute("""
            SELECT id, title, created_at
            FROM chats
            ORDER BY id DESC
        """).fetchall()


def save_message(chat_id, role, content):
    with get_connection() as conn:
        conn.execute("""
            INSERT INTO messages (chat_id, role, content)
            VALUES (?, ?, ?)
        """, (chat_id, role, content))


def get_messages(chat_id):
    with get_connection() as conn:
        return conn.execute("""
            SELECT id, chat_id, role, content, created_at
            FROM messages
            WHERE chat_id = ?
            ORDER BY id ASC
        """, (chat_id,)).fetchall()


def update_chat_title(chat_id, title):
    with get_connection() as conn:
        conn.execute("""
            UPDATE chats
            SET title = ?
            WHERE id = ?
        """, (title, chat_id))


def delete_chat(chat_id):
    with get_connection() as conn:
        conn.execute(
            "DELETE FROM chats WHERE id = ?",
            (chat_id,)
        )
