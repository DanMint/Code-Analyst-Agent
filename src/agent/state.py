from langgraph.graph import MessagesState

class AgentState(MessagesState):
    project_id: str | None