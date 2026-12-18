import hashlib

from langchain_core.documents import Document
from langchain_chroma import Chroma


def index_chunks(chunks: list[dict], vector_store: Chroma, project_id: str) -> list[str]:

    if not project_id.strip():
        raise ValueError("Project ID is required")

    documents = []
    ids = []

    for chunk in chunks:

        document = Document(
            page_content=chunk["content"],
            metadata={
                "project_id": project_id,
                "file_path": chunk["file_path"],
                "start_line": chunk["start_line"],
                "end_line": chunk["end_line"]
            }
        )

        chunk_identifier = (
            f"{project_id}:"
            f"{chunk['file_path']}:"
            f"{chunk['start_line']}:"
            f"{chunk['end_line']}"
        )

        chunk_id = hashlib.sha256(
            chunk_identifier.encode()
        ).hexdigest()

        documents.append(document)
        ids.append(chunk_id)

    if not documents:
        return []

    return vector_store.add_documents(
        documents=documents,
        ids=ids
    )