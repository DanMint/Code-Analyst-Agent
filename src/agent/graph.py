from langgraph.graph import StateGraph, START, END
from langgraph.prebuilt import ToolNode, tools_condition

from src.agent.state import AgentState
from src.agent.nodes import AgentNodes


def build_graph(nodes: AgentNodes, tools: list, checkpointer):

    builder = StateGraph(AgentState)

    builder.add_node("chatbot", nodes.chatbot)
    builder.add_node("tools", ToolNode(tools, handle_tool_errors=(FileNotFoundError, ValueError)))

    builder.add_edge(START, "chatbot")

    builder.add_conditional_edges(
        "chatbot",
        tools_condition,
        {
            "tools": "tools",
            "__end__": END
        }
    )

    builder.add_edge("tools", "chatbot")

    return builder.compile(checkpointer=checkpointer)