
import sqlite3
from pathlib import Path
from datetime import datetime


class MemoryManager:

    def __init__(self):
        database_path = Path(__file__).resolve().parent / "jarvis_memory.db"

        self.connection = sqlite3.connect(database_path)

        self.connection.execute("""
            CREATE TABLE IF NOT EXISTS conversations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                role TEXT NOT NULL,
                message TEXT NOT NULL,
                timestamp TEXT NOT NULL
            )
        """)

        self.connection.commit()

    def save_message(self, role, message):

        timestamp = datetime.now().isoformat()

        self.connection.execute(
            """
            INSERT INTO conversations (role, message, timestamp)
            VALUES (?, ?, ?)
            """,
            (role, message, timestamp)
        )

        self.connection.commit()

    def get_recent_messages(self, limit=10):

        cursor = self.connection.execute(
            """
            SELECT role, message
            FROM conversations
            ORDER BY id DESC
            LIMIT ?
            """,
            (limit,)
        )

        messages = cursor.fetchall()

        return list(reversed(messages))

    def clear_memory(self):

        self.connection.execute(
            "DELETE FROM conversations"
        )

        self.connection.commit()

    def close(self):

        self.connection.close()
