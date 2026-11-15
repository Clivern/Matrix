import json
import os

from langchain_core.messages import SystemMessage
from langchain_core.tools import tool
from langchain_openai import ChatOpenAI
from langgraph.graph import START, MessagesState, StateGraph
from langgraph.prebuilt import ToolNode, tools_condition

from catalog import TOOLS, call_tool
from index import search_tools

SYSTEM_PROMPT = """You are a weather assistant.

You have two tools:
- search_tools: find catalog tools by describing the task in plain words, such as "current weather in Berlin" or "air quality".
- call_tool: run a catalog tool by name with its arguments.

Search first when you need a capability. Then call the best match with the arguments from its schema.
Catalog tools return fake demo data. Use that output in your final answer.
Do not invent tool names.
"""


@tool("search_tools")
def search_catalog(query: str) -> str:
    """Search the tool catalog for a tool. Describe the task in plain words."""
    hits = search_tools(query, k=3)
    results = []
    for doc, score in hits:
        defn = next(t for t in TOOLS if t["name"] == doc.metadata["name"])
        results.append(
            {
                "name": defn["name"],
                "description": defn["description"],
                "input_schema": defn["input_schema"],
                "score": score,
            }
        )
    return json.dumps(results)


@tool("call_tool")
def invoke_catalog_tool(tool_name: str, arguments: dict) -> str:
    """Call a catalog tool by name with its arguments."""
    return json.dumps(call_tool(tool_name, arguments))


def build_graph():
    tools = [search_catalog, invoke_catalog_tool]

    llm = ChatOpenAI(
        model="anthropic/claude-haiku-5.5",
        base_url="https://openrouter.ai/api/v1",
        api_key=os.environ["OPENROUTER_API_KEY"],
    ).bind_tools(tools)

    def assistant(state: MessagesState):
        messages = [SystemMessage(content=SYSTEM_PROMPT), *state["messages"]]
        return {"messages": [llm.invoke(messages)]}

    builder = StateGraph(MessagesState)
    builder.add_node("assistant", assistant)
    builder.add_node("tools", ToolNode(tools))
    builder.add_edge(START, "assistant")
    builder.add_conditional_edges("assistant", tools_condition)
    builder.add_edge("tools", "assistant")
    return builder.compile()
