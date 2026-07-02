import sqlite3
import os

DB_PATH = "data/chatbot.db"

os.makedirs("data", exist_ok=True)


def get_connection():
    return sqlite3.connect(DB_PATH)


def create_tables():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS chats (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS messages (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        chat_id INTEGER,
        role TEXT,
        content TEXT
    )
    """)

    conn.commit()
    conn.close()


def create_new_chat(title="New Chat"):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        "INSERT INTO chats(title) VALUES(?)",
        (title,)
    )

    conn.commit()
    chat_id = cursor.lastrowid
    conn.close()

    return chat_id


def get_chats():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT id, title FROM chats ORDER BY id DESC")

    data = cursor.fetchall()
    conn.close()

    return data


def get_messages(chat_id):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        "SELECT role, content FROM messages WHERE chat_id=? ORDER BY id",
        (chat_id,)
    )

    data = cursor.fetchall()
    conn.close()

    return data


def save_message(chat_id, role, content):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        "INSERT INTO messages(chat_id, role, content) VALUES(?,?,?)",
        (chat_id, role, content)
    )
def rename_chat(chat_id, new_title):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        "UPDATE chats SET title=? WHERE id=?",
        (new_title, chat_id)
    )

    conn.commit()
    conn.close()


def search_chats(query):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        "SELECT id, title FROM chats WHERE title LIKE ? ORDER BY id DESC",
        (f"%{query}%",)
    )

    data = cursor.fetchall()
    conn.close()

    return data

    conn.commit()
    conn.close()