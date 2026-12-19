import sqlite3

from pathlib import Path
from contextlib import closing

class LongTermMemory:
    def __init__(self, db_path: str = "data/memory/long_term.db"):

        self.db_path = db_path

        Path(db_path).parent.mkdir(
            parents=True,
            exist_ok=True
        )

        self.initialize_database()

    def initialize_database(self):

        with closing(
            sqlite3.connect(self.db_path)
        ) as connection:

            with connection:

                connection.execute("""
                    CREATE TABLE IF NOT EXISTS memories (
                        scope TEXT NOT NULL,
                        key TEXT NOT NULL,
                        content TEXT NOT NULL,
                        updated_at TEXT DEFAULT CURRENT_TIMESTAMP,

                        PRIMARY KEY (scope, key)
                    )
                """)

    def save(self, scope: str, key: str, content: str):

        with closing(
            sqlite3.connect(self.db_path)
        ) as connection:

            with connection:

                connection.execute("""
                    INSERT INTO memories (
                        scope,
                        key,
                        content
                    )
                    VALUES (?, ?, ?)

                    ON CONFLICT(scope, key)
                    DO UPDATE SET
                        content = excluded.content,
                        updated_at = CURRENT_TIMESTAMP
                """, (scope, key, content))

    def retrieve(self, scope: str, key: str) -> str | None:

        with closing(
            sqlite3.connect(self.db_path)
        ) as connection:

            result = connection.execute("""
                SELECT content
                FROM memories
                WHERE scope = ? AND key = ?
            """, (scope, key)).fetchone()

        return result[0] if result else None

    def list_memories(self, scope: str, limit: int = 10) -> list[dict]:

        if not 1 <= limit <= 100:
            raise ValueError("Invalid memory limit")

        with closing(
            sqlite3.connect(self.db_path)
        ) as connection:

            connection.row_factory = sqlite3.Row

            results = connection.execute("""
                SELECT key, content, updated_at
                FROM memories
                WHERE scope = ?
                ORDER BY updated_at DESC
                LIMIT ?
            """, (scope, limit)).fetchall()

        return [dict(row) for row in results]

    def delete(self, scope: str, key: str):

        with closing(
            sqlite3.connect(self.db_path)
        ) as connection:

            with connection:
                connection.execute("""
                    DELETE FROM memories
                    WHERE scope = ? AND key = ?
                """, (scope, key))