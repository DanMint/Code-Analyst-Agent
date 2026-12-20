import json
import sqlite3

from pathlib import Path
from contextlib import closing
from datetime import datetime, timezone
from typing import Literal

from pydantic import BaseModel, Field


class ProjectMetadata(BaseModel):

    project_id: str
    name: str
    root_path: str

    file_count: int = 0
    chunk_count: int = 0
    skipped_file_count: int = 0

    embedding_model: str

    status: Literal[
        "indexing",
        "ready",
        "failed",
        "deleting"
    ] = "indexing"

    created_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc)
    )

    updated_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc)
    )

    error: str | None = None


class ProjectRegistry:

    def __init__(
        self,
        db_path: str = "data/projects/projects.db"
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
                    CREATE TABLE IF NOT EXISTS projects (
                        project_id TEXT PRIMARY KEY,
                        metadata TEXT NOT NULL,
                        documents TEXT
                    )
                """)

    def save(
        self,
        metadata: ProjectMetadata,
        documents: list[dict] | None = None
    ):

        metadata.updated_at = datetime.now(timezone.utc)

        documents_json = (
            json.dumps(documents)
            if documents is not None
            else None
        )

        with closing(sqlite3.connect(self.db_path)) as conn:

            with conn:

                conn.execute("""
                    INSERT INTO projects (
                        project_id,
                        metadata,
                        documents
                    )
                    VALUES (?, ?, ?)

                    ON CONFLICT(project_id)
                    DO UPDATE SET
                        metadata = excluded.metadata,
                        documents = COALESCE(
                            excluded.documents,
                            projects.documents
                        )
                """, (
                    metadata.project_id,
                    metadata.model_dump_json(),
                    documents_json
                ))

    def get(self, project_id: str) -> ProjectMetadata:

        with closing(sqlite3.connect(self.db_path)) as conn:

            result = conn.execute("""
                SELECT metadata
                FROM projects
                WHERE project_id = ?
            """, (project_id,)).fetchone()

        if result is None:
            raise KeyError("Project not found")

        return ProjectMetadata.model_validate_json(result[0])

    def get_documents(self, project_id: str) -> list[dict]:

        with closing(sqlite3.connect(self.db_path)) as conn:

            result = conn.execute("""
                SELECT documents
                FROM projects
                WHERE project_id = ?
            """, (project_id,)).fetchone()

        if result is None or result[0] is None:
            raise KeyError("Project documents not found")

        return json.loads(result[0])

    def list_projects(self) -> list[ProjectMetadata]:

        with closing(sqlite3.connect(self.db_path)) as conn:

            results = conn.execute("""
                SELECT metadata
                FROM projects
            """).fetchall()

        projects = [
            ProjectMetadata.model_validate_json(row[0])
            for row in results
        ]

        return sorted(
            projects,
            key=lambda project: project.updated_at,
            reverse=True
        )

    def delete(self, project_id: str):

        with closing(sqlite3.connect(self.db_path)) as conn:

            with conn:

                conn.execute("""
                    DELETE FROM projects
                    WHERE project_id = ?
                """, (project_id,))