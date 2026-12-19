import json
import sqlite3

from pathlib import Path
from langgraph.checkpoint.sqlite import SqliteSaver

class ConversationMemory:

    def __init__(self,db_path: str = "data/memory/conversations.db"):

        Path(db_path).parent.mkdir(
            parents=True,
            exist_ok=True
        )

        self.connection = sqlite3.connect(
            db_path,
            check_same_thread=False
        )

        self.checkpointer = SqliteSaver(
            self.connection
        )

    def get_checkpointer(self):
        return self.checkpointer

    def get_config(self, project_id: str, thread_id: str) -> dict:

        return {
            "configurable": {
                "thread_id": json.dumps([
                    project_id,
                    thread_id
                ])
            }
        }

    def close(self):
        self.connection.close()