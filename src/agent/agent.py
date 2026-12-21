from langchain_core.messages import HumanMessage
from langgraph.errors import GraphRecursionError

from src.llm.model import create_basic_model
from src.agent.nodes import AgentNodes
from src.agent.graph import build_graph

from src.tools import create_tools
from src.tools.project_context import ProjectContext

from src.retrieval.retriever import ProjectRetriever

from src.memory.conversation import ConversationMemory


class CodeAnalystAgent:

    def __init__(self, model: str, system_prompt: str, project_context: ProjectContext, retriever: ProjectRetriever, temperature: float = 0.0):

        self.project_context = project_context
        self.project_id = project_context.project_id

        self.llm = create_basic_model(
            model=model,
            temperature=temperature
        )

        self.tools = create_tools(
            context=project_context,
            retriever=retriever
        )

        self.llm_with_tools = self.llm.bind_tools(
            self.tools
        )

        self.nodes = AgentNodes(
            llm=self.llm_with_tools,
            system_prompt=system_prompt,
            tools=self.tools
        )

        self.conversation_memory = ConversationMemory()

        self.graph = build_graph(
            nodes=self.nodes,
            tools=self.tools,
            checkpointer=self.conversation_memory.get_checkpointer()
        )

    def communicate(self, message: str, thread_id: str = "default") -> str:

        config = self.conversation_memory.get_config(
            project_id=self.project_id,
            thread_id=thread_id
        )

        config["recursion_limit"] = 20

        try:
            result = self.graph.invoke(
                {
                    "messages": [
                        HumanMessage(content=message)
                    ],
                    "project_id": self.project_id
                },
                config=config
            )
        except GraphRecursionError:
            return "I hit the tool-call limit before finishing. Try a narrower question."

        content = result["messages"][-1].content

        return content if isinstance(content, str) else str(content)

    def close(self):
        self.conversation_memory.close()