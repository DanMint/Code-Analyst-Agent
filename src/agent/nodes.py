from langchain_core.messages import SystemMessage
from langchain_ollama import ChatOllama

from src.agent.state import AgentState

class AgentNodes:
    def __init__(self, llm: ChatOllama, system_prompt):
        self.llm = llm
        self.system_prompt = system_prompt

    def chatbot(self, state: AgentState):
        messages = [
            SystemMessage(self.system_prompt),
            *state["messages"]
        ]

        response = self.llm.invoke(messages)

        return {"messages": [response]}