from langchain_ollama import ChatOllama
from langchain_core.messages import HumanMessage

from src.agent.nodes import AgentNodes
from src.agent.graph import build_graph
from src.llm.model import create_basic_model

class CodeAnalystAgent:
    def __init__(self, model: str, system_prompt: str, temperature: float):
        self.llm = create_basic_model(
            model = model,
            temperature = temperature,
        )

        # initialize node functions
        self.nodes = AgentNodes(
            llm = self.llm,
            system_prompt = system_prompt
        )

        # construct graph
        self.graph = build_graph(self.nodes)

    def communicate(self, message: str, project_id: str | None = None) -> str:
        result = self.graph.invoke({
            "messages": [
                HumanMessage(content=message)
            ],
            "project_id": project_id
        })

        return result["messages"][-1].content

def main():
    CAA = CodeAnalystAgent(model="llama3.1:8b", temperature=0, system_prompt="You are a helpful assistant")

    print(CAA.communicate("How are you?"))

if __name__ == "__main__":
    main()

