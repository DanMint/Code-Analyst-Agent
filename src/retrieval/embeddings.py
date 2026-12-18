from langchain_ollama import OllamaEmbeddings

def create_embeddings(model: str = "nomic-embed-text") -> OllamaEmbeddings:
    return OllamaEmbeddings(model=model)

def main():
    embeddings = create_embeddings()

    vector = embeddings.embed_query(
        "Hello how are you?"
    )

    print(vector)

if __name__ == "__main__":
    main()