import json
import re
import uuid

from langchain_core.messages import AIMessage, SystemMessage, trim_messages
from langchain_core.messages.utils import count_tokens_approximately
from langchain_ollama import ChatOllama

from src.agent.state import AgentState


# qwen3-coder writes tool calls as XML-like text:
#   <tool_call><function=read_file><parameter=file_path>src/a.py</parameter></function></tool_call>
# Ollama sometimes fails to parse this (e.g. when the opening <tool_call> is missing)
# and returns it as plain text. These patterns recover the calls from the text.
_FUNCTION_RE = re.compile(r"<function=([^>\s]+)>(.*?)(?:</function>|\Z)", re.DOTALL)
_PARAMETER_RE = re.compile(r"<parameter=([^>\s]+)>(.*?)(?:</parameter>|(?=<parameter=)|\Z)", re.DOTALL)


class AgentNodes:
    def __init__(self, llm: ChatOllama, system_prompt, tools: list | None = None):
        self.llm = llm
        self.system_prompt = system_prompt

        # name -> argument schema, used to recover tool calls written as text
        self.tool_schemas = {
            tool.name: tool.args
            for tool in (tools or [])
        }

    def _convert_value(self, value: str, schema: dict):
        value = value.strip()

        if schema.get("type") in ("integer", "number", "boolean", "array", "object"):
            try:
                return json.loads(value)
            except json.JSONDecodeError:
                return value

        return value

    def _recover_text_tool_calls(self, response: AIMessage) -> AIMessage:
        content = response.content

        if (
            response.tool_calls
            or not isinstance(content, str)
            or "<function=" not in content
        ):
            return response

        tool_calls = []

        for name, body in _FUNCTION_RE.findall(content):

            if name not in self.tool_schemas:
                continue

            schema = self.tool_schemas[name]
            args = {}

            for key, value in _PARAMETER_RE.findall(body):
                args[key] = self._convert_value(value, schema.get(key, {}))

            tool_calls.append({
                "name": name,
                "args": args,
                "id": f"call_{uuid.uuid4().hex[:12]}",
                "type": "tool_call"
            })

        if not tool_calls:
            return response

        # Keep only the prose the model wrote before the tool call
        text = content[:content.find("<function=")]
        text = text.replace("<tool_call>", "").strip()

        return AIMessage(
            content=text,
            tool_calls=tool_calls,
            id=response.id,
            response_metadata=response.response_metadata
        )

    def chatbot(self, state: AgentState):
        history = trim_messages(
            state["messages"],
            strategy="last",
            token_counter=count_tokens_approximately,
            max_tokens=20000,
            start_on="human",
        )

        messages = [
            SystemMessage(self.system_prompt),
            *history
        ]

        response = self.llm.invoke(messages)

        response = self._recover_text_tool_calls(response)

        return {"messages": [response]}