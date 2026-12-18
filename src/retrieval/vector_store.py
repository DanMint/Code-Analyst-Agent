from langchain_chroma import Chroma
from langchain_core.embeddings import Embeddings

def create_vector_store(embeddings: Embeddings, persist_directory: str = "data/vector_store", collection_name: str = "project_documents") -> Chroma:
    return Chroma(
        collection_name=collection_name,
        embedding_function=embeddings,
        persist_directory=persist_directory
    )