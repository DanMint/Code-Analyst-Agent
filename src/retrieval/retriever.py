from langchain_chroma import Chroma
from langchain_core.documents import Document

class ProjectRetriever:
    def __init__(self, vector_store: Chroma):
        self.vector_store = vector_store

    def retrieve(self, query: str, project_id: str, k: int = 10) -> list[Document]:
        if not project_id.strip():
            raise ValueError("Project ID is requiered")

        if k < 1:
            return ValueError("K must be positive")

        return self.vector_store.similarity_search(
            query=query,
            k=k,
            filter={
                "project_id": project_id
            }
        )