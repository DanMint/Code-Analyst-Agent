from pathlib import Path
from uuid import uuid4

from langchain_chroma import Chroma

from src.projects.project_metadata import (
    ProjectMetadata,
    ProjectRegistry
)

from src.folder_ingestion.folder_loader import load_folder
from src.folder_ingestion.file_parser import parse_file
from src.folder_ingestion.chunker import chunk_file

from src.retrieval.indexer import index_chunks
from src.retrieval.retriever import ProjectRetriever

from src.tools.project_context import ProjectContext


class ProjectManager:

    MAX_PROJECT_FILES = 2000
    MAX_PROJECT_SIZE = 32 * 1024 * 1024
    INDEX_BATCH_SIZE = 128

    def __init__(
        self,
        vector_store: Chroma,
        embedding_model: str = "nomic-embed-text",
        db_path: str = "data/projects/projects.db"
    ):

        self.vector_store = vector_store
        self.embedding_model = embedding_model

        self.registry = ProjectRegistry(db_path)

        self.retriever = ProjectRetriever(
            vector_store=vector_store
        )

    def _ingest(self, root: Path):

        files = load_folder(str(root))

        if len(files) > self.MAX_PROJECT_FILES:
            raise ValueError("Project exceeds file limit")

        documents = []
        chunks = []
        skipped_files = []
        total_size = 0

        for file_path in files:

            try:

                resolved = file_path.resolve(strict=True)

                if (
                    not resolved.is_relative_to(root)
                    or file_path.is_symlink()
                    or resolved != file_path
                ):
                    skipped_files.append(str(file_path))
                    continue

                file_size = file_path.stat().st_size

                if total_size + file_size > self.MAX_PROJECT_SIZE:
                    raise ValueError("Project exceeds size limit")

                document = parse_file(
                    path=file_path,
                    root=root
                )

                documents.append(document)

                chunks.extend(
                    chunk_file(document)
                )

                total_size += document["size"]

            except (OSError, UnicodeError):

                skipped_files.append(str(file_path))

        if not documents:
            raise ValueError("No supported documents found")

        if not chunks:
            raise ValueError("No indexable content found")

        return documents, chunks, skipped_files

    def _delete_project_index(self, project_id: str):

        results = self.vector_store.get(
            where={
                "project_id": project_id
            },
            include=[]
        )

        ids = results["ids"]

        for start in range(0, len(ids), self.INDEX_BATCH_SIZE):

            batch = ids[
                start:start + self.INDEX_BATCH_SIZE
            ]

            self.vector_store.delete(ids=batch)

    def _build_project(
        self,
        metadata: ProjectMetadata
    ) -> ProjectMetadata:

        metadata.status = "indexing"
        metadata.error = None

        self.registry.save(metadata)

        try:

            root = Path(metadata.root_path)

            documents, chunks, skipped = self._ingest(root)

            # Remove old indexed document chunks
            self._delete_project_index(metadata.project_id)

            # Index in batches
            for start in range(
                0,
                len(chunks),
                self.INDEX_BATCH_SIZE
            ):

                batch = chunks[
                    start:start + self.INDEX_BATCH_SIZE
                ]

                index_chunks(
                    chunks=batch,
                    vector_store=self.vector_store,
                    project_id=metadata.project_id
                )

            # Update project metadata
            metadata.file_count = len(documents)
            metadata.chunk_count = len(chunks)
            metadata.skipped_file_count = len(skipped)
            metadata.status = "ready"

            # Persist metadata and imported documents
            self.registry.save(
                metadata=metadata,
                documents=documents
            )

            return metadata

        except Exception as error:

            metadata.status = "failed"
            metadata.error = str(error)[:500]

            self.registry.save(metadata)

            raise

    def import_project(
        self,
        folder_path: str,
        name: str | None = None
    ) -> ProjectMetadata:

        root = Path(folder_path).resolve(strict=True)

        if not root.is_dir():
            raise ValueError("Invalid project directory")

        if root == Path(root.anchor):
            raise ValueError("Select a specific project directory")

        metadata = ProjectMetadata(
            project_id=str(uuid4()),
            name=name or root.name,
            root_path=str(root),
            embedding_model=self.embedding_model
        )

        return self._build_project(metadata)

    def load_project(
        self,
        project_id: str
    ) -> ProjectContext:

        metadata = self.registry.get(project_id)

        if metadata.status != "ready":
            raise RuntimeError("Project is not ready")

        if metadata.embedding_model != self.embedding_model:
            raise RuntimeError("Embedding model mismatch")

        documents = self.registry.get_documents(
            project_id
        )

        return ProjectContext(
            project_id=metadata.project_id,
            name=metadata.name,
            documents=documents
        )

    def list_projects(self) -> list[ProjectMetadata]:

        return self.registry.list_projects()

    def refresh_project(
        self,
        project_id: str
    ) -> ProjectMetadata:

        metadata = self.registry.get(project_id)

        root = Path(metadata.root_path)

        if root.resolve(strict=True) != root:
            raise ValueError("Project directory has changed")

        if metadata.embedding_model != self.embedding_model:
            raise RuntimeError("Embedding model mismatch")

        return self._build_project(metadata)

    def delete_project(self, project_id: str):

        metadata = self.registry.get(project_id)

        metadata.status = "deleting"

        self.registry.save(metadata)

        try:

            self._delete_project_index(project_id)

            self.registry.delete(project_id)

        except Exception as error:

            metadata.status = "failed"
            metadata.error = str(error)[:500]

            self.registry.save(metadata)

            raise