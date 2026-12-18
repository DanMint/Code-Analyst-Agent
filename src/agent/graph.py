from langgraph.graph import StateGraph, START, END

from src.agent.state import AgentState
from src.agent.nodes import AgentNodes

def build_graph(nodes: AgentNodes):
    builder = StateGraph(AgentState)

    # register node
    builder.add_node("chatbot", nodes.chatbot)

    # define edges
    builder.add_edge(START, "chatbot")
    builder.add_edge("chatbot", END)

    return builder.compile()