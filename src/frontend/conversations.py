import sqlite3

from pathlib import Path
from uuid import uuid4
from contextlib import closing


class ConversationRegistry:

    def __init__(
        self,
        db_path: str = "data/frontend/conversations.db"
    ):

        self.db_path = db_path

        Path(db_path).parent.mkdir(
            parents=True,
            exist_ok=True
        )

        self.initialize_database()

    def initialize_database(self):

        with closing(sqlite3.connect(self.db_path)) as conn:

            with conn:

                conn.execute("""
                    CREATE TABLE IF NOT EXISTS conversations (
                        project_id TEXT NOT NULL,
                        thread_id TEXT NOT NULL,
                        name TEXT NOT NULL,
                        created_at TEXT DEFAULT CURRENT_TIMESTAMP,

                        PRIMARY KEY (project_id, thread_id)
                    )
                """)

    def list_conversations(
        self,
        project_id: str
    ) -> dict[str, str]:

        with closing(sqlite3.connect(self.db_path)) as conn:

            with conn:

                conn.execute("""
                    INSERT OR IGNORE INTO conversations (
                        project_id,
                        thread_id,
                        name
                    )
                    VALUES (?, ?, ?)
                """, (
                    project_id,
                    "default",
                    "Main conversation"
                ))

            results = conn.execute("""
                SELECT thread_id, name
                FROM conversations
                WHERE project_id = ?
                ORDER BY created_at, rowid
            """, (project_id,)).fetchall()

        return dict(results)

    def create_conversation(
        self,
        project_id: str
    ) -> str:

        conversations = self.list_conversations(
            project_id
        )

        thread_id = uuid4().hex

        name = f"Conversation {len(conversations) + 1}"

        with closing(sqlite3.connect(self.db_path)) as conn:

            with conn:

                conn.execute("""
                    INSERT INTO conversations (
                        project_id,
                        thread_id,
                        name
                    )
                    VALUES (?, ?, ?)
                """, (
                    project_id,
                    thread_id,
                    name
                ))

        return thread_id