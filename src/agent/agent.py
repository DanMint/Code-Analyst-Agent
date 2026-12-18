from langgraph.graph import StateGraph, MessagesState, START, END
from langchain_core.messages import HumanMessage, SystemMessage
from langchain_ollama import ChatOllama

class CodeAnalystAgent:
    def __init__(self, model: str, system_prompt: str, tempreture: float):
        self.llm = ChatOllama(
            model = model,
            tempreture = tempreture,
        )

        self.system_prompt = system_prompt
        self.graph = self.build_graph()


    def chatbot(self, state: MessagesState):
        messages = [
            SystemMessage(self.system_prompt),
            *state["messages"]
        ]
        response = self.llm.invoke(messages)
        return {"messages": [response]}

    def build_graph(self):
        builder = StateGraph(MessagesState)

        builder.add_node("chatbot", self.chatbot)

        builder.add_edge(START, "chatbot")
        builder.add_edge("chatbot", END)

        return builder.compile()

    def communicate(self, message: str) -> str:
        result = self.graph.invoke({
            "messages": [
                HumanMessage(content=message)
            ]
        })

        return result["messages"][-1].content

def main():
    CAA = CodeAnalystAgent(model="llama3.1:8b", tempreture=0, system_prompt="Answer the question young buck and USE OFFENSIVE LENGUAGE")

    print(CAA.communicate("What hood you from?"))

if __name__ == "__main__":
    main()

