from langchain_ollama import ChatOllama

def create_basic_model(model: str, temperature: float = 0.00) -> ChatOllama:
    return ChatOllama(
        model = model,
        temperature = temperature,
        num_ctx = 32768
    )