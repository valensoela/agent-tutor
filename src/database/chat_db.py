import os
import sqlite3
from dotenv import load_dotenv

# ENV
load_dotenv()


# INITIALIZATION DB SQLITE
def init_db():
    conn = sqlite3.connect(os.getenv("SQLITE_PATH"))
    cursor = conn.cursor()

    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS chat_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id TEXT,
            role TEXT,
            content TEXT,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
        )
        """
    )

    conn.commit()
    conn.close()


# SAVE MESSAGE
def save_message(user_id: str, role: str, content: str):
    conn = sqlite3.connect(os.getenv("SQLITE_PATH"))
    cursor = conn.cursor()

    cursor.execute(
        """
        INSERT INTO chat_history
            (user_id, role, content)
        VALUES
            (?, ?, ?)
        """,
        (user_id, role, content),
    )

    conn.commit()
    conn.close()


# LOAD ALL HISTORY
def load_history(user_id: str, limit: int = 20):
    conn = sqlite3.connect(os.getenv("SQLITE_PATH"))
    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT
            role,
            content
        FROM chat_history
        WHERE user_id = ?
        ORDER BY timestamp ASC LIMIT ?
        """,
        (user_id, limit),
    )

    rows = cursor.fetchall()
    conn.close()

    return [{"role": row[0], "content": row[1]} for row in rows]
