
import sqlite3
from pathlib import Path


DEFAULT_DB_PATH = (
    Path(__file__).resolve().parent
    / "jarvis_memory.db"
)


class PerformanceStore:

    def __init__(self, db_path=None):

        # db_path lets tests use ":memory:" or a temporary file.
        # With no argument the real J.A.R.V.I.S database is used.
        self.db_path = (
            DEFAULT_DB_PATH
            if db_path is None
            else db_path
        )

        self.connection = sqlite3.connect(self.db_path)

        self.connection.execute("""
            CREATE TABLE IF NOT EXISTS provider_performance (
                provider_name TEXT PRIMARY KEY,
                average_response_time REAL NOT NULL DEFAULT 0,
                success_count INTEGER NOT NULL DEFAULT 0,
                failure_count INTEGER NOT NULL DEFAULT 0,
                consecutive_failures INTEGER NOT NULL DEFAULT 0
            )
        """)

        self.connection.commit()

    def load_stats(self, provider_name):

        cursor = self.connection.execute(
            """
            SELECT
                average_response_time,
                success_count,
                failure_count,
                consecutive_failures
            FROM provider_performance
            WHERE provider_name = ?
            """,
            (provider_name,)
        )

        result = cursor.fetchone()

        if result is None:
            return None

        return {
            "average_response_time": result[0],
            "success_count": result[1],
            "failure_count": result[2],
            "consecutive_failures": result[3]
        }

    def save_stats(self, provider_name, stats):

        self.connection.execute(
            """
            INSERT INTO provider_performance (
                provider_name,
                average_response_time,
                success_count,
                failure_count,
                consecutive_failures
            )
            VALUES (?, ?, ?, ?, ?)

            ON CONFLICT(provider_name)
            DO UPDATE SET
                average_response_time = excluded.average_response_time,
                success_count = excluded.success_count,
                failure_count = excluded.failure_count,
                consecutive_failures = excluded.consecutive_failures
            """,
            (
                provider_name,
                stats["average_response_time"],
                stats["success_count"],
                stats["failure_count"],
                stats["consecutive_failures"]
            )
        )

        self.connection.commit()

    def close(self):

        self.connection.close()
