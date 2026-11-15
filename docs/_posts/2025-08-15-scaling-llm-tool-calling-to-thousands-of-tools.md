---
title: Scaling LLM Tool Calling to Thousands of Tools
date: 2025-08-15 00:00:00
featured_image: https://images.unsplash.com/photo-1508528000085-57406ae6b7bd?q=90&fm=jpg&w=1000&fit=max
excerpt: Sending every tool definition with each prompt works for a handful of tools but fails at a thousand. Here's how to load only the tools the model needs by searching a tool catalog with embeddings.
keywords: llm, tool-use, function-calling, embeddings, rag, langchain, langgraph, chroma, python, agents
---

![](https://images.unsplash.com/photo-1508528000085-57406ae6b7bd?q=90&fm=jpg&w=1000&fit=max)

A model can only call tools it knows about. The simplest approach is to send every tool definition with every request. That works for a few tools. At a few hundred, it becomes slow and expensive. At a few thousand, the model starts choosing the wrong tool, or the prompt stops fitting in the context window.

The fix is to treat tools like documents. Keep the full catalog outside the prompt, search it for tools that match the request, and send only those.

### Why loading everything fails

Every tool definition costs tokens: a name, a description, and a JSON schema for its arguments. Large toolsets can add tens of thousands of tokens to every request before the user has typed anything. Many of their tools also look alike, so the model has more near-duplicates to distinguish as the list grows.

The goal is a small prompt and a focused choice. For each request, the model should see only the handful of tools that could reasonably help.

### The idea

There are three steps:

1. **Index.** Turn each tool's name, description, and argument descriptions into an embedding once, when you build the catalog. Store the vectors in Chroma or another vector database.
2. **Search.** Give the model one small tool, `search_tools`. When it needs a capability, it calls that tool with a plain-language description of the task. Your code embeds the query and returns the closest matches.
3. **Call.** Give the model a second tool, `call_tool`. It names a catalog tool and passes arguments. Your code looks up the tool and runs it.

The model never sees the 2,000 tools that didn't match. It sees `search_tools` and `call_tool`, plus the few definitions that search returned.

### Setup

Install the dependencies with [uv](https://docs.astral.sh/uv/):

```zsh
$ uv sync
$ cp .env.example .env   # set OPENROUTER_API_KEY
```

The sample uses a local embedding model, so indexing needs no API key. The agent loop calls a chat model through OpenRouter.

### The catalog

Each tool is a standard tool definition with a `function` that does the work. In this demo, the functions return fake weather data, so you can run the loop without calling a real API.

```python
# catalog.py
def get_current_weather(args):
    city = args["city"]
    return {
        "ok": True,
        "tool": "get_current_weather",
        "city": city,
        "temperature_c": 18,
        "condition": "partly cloudy",
        "humidity": 62,
    }


def get_forecast(args):
    city = args["city"]
    days = args.get("days", 3)
    return {
        "ok": True,
        "tool": "get_forecast",
        "city": city,
        "days": [
            {"day": i + 1, "high_c": 20 - i, "low_c": 11 - i, "condition": "sunny"}
            for i in range(days)
        ],
    }


def get_air_quality(args):
    city = args["city"]
    return {
        "ok": True,
        "tool": "get_air_quality",
        "city": city,
        "aqi": 42,
        "category": "good",
    }


def get_weather_alerts(args):
    city = args["city"]
    return {
        "ok": True,
        "tool": "get_weather_alerts",
        "city": city,
        "alerts": [],
        "summary": f"No active weather alerts for {city}.",
    }


TOOLS = [
    {
        "name": "get_current_weather",
        "description": "Get the current weather for a city.",
        "input_schema": {
            "type": "object",
            "properties": {
                "city": {"type": "string", "description": "City name, such as Berlin"},
            },
            "required": ["city"],
        },
        "function": get_current_weather,
    },
    {
        "name": "get_forecast",
        "description": "Get a multi-day weather forecast for a city.",
        "input_schema": {
            "type": "object",
            "properties": {
                "city": {"type": "string", "description": "City name, such as Berlin"},
                "days": {"type": "integer", "description": "Number of days to forecast"},
            },
            "required": ["city"],
        },
        "function": get_forecast,
    },
    {
        "name": "get_air_quality",
        "description": "Get the air quality index for a city.",
        "input_schema": {
            "type": "object",
            "properties": {
                "city": {"type": "string", "description": "City name, such as Berlin"},
            },
            "required": ["city"],
        },
        "function": get_air_quality,
    },
    {
        "name": "get_weather_alerts",
        "description": "Get active weather alerts and warnings for a city.",
        "input_schema": {
            "type": "object",
            "properties": {
                "city": {"type": "string", "description": "City name, such as Berlin"},
            },
            "required": ["city"],
        },
        "function": get_weather_alerts,
    },
    # ...hundreds or thousands more
]


def tool_text(tool):
    props = tool["input_schema"].get("properties", {})
    args = "; ".join(f"{k}: {v.get('description', '')}" for k, v in props.items())
    return f"{tool['name']}: {tool['description']} Arguments: {args}"


def call_tool(tool_name, input_data):
    tool = next((t for t in TOOLS if t["name"] == tool_name), None)
    if not tool:
        raise ValueError(f"Tool {tool_name} not found")
    return tool["function"](input_data)
```

In a real system, this list comes from your services or MCP servers. The code works the same way for 10 tools or 10,000.

### The index

We embed each tool's name, description, and argument descriptions, because those are the words users and the model will match against. LangChain wraps a small local transformer model, and Chroma stores the vectors.

```python
# index.py
import shutil

from langchain_chroma import Chroma
from langchain_core.embeddings import Embeddings
from sentence_transformers import SentenceTransformer

from catalog import TOOLS, tool_text


class TransformerEmbeddings(Embeddings):
    def __init__(self, model_name):
        self.model = SentenceTransformer(model_name)

    def embed_documents(self, texts):
        return self.model.encode(texts, normalize_embeddings=True).tolist()

    def embed_query(self, text):
        return self.model.encode(text, normalize_embeddings=True).tolist()


embeddings = TransformerEmbeddings("sentence-transformers/all-MiniLM-L6-v2")

store = Chroma(
    collection_name="tools",
    embedding_function=embeddings,
    persist_directory="./chroma_tools",
    collection_metadata={"hnsw:space": "cosine"},
)

store.add_texts(
    texts=[tool_text(t) for t in TOOLS],
    metadatas=[{"name": t["name"]} for t in TOOLS],
    ids=[t["name"] for t in TOOLS],
)


def search_tools(query, k=5):
    hits = store.similarity_search_with_score(query, k=k)
    return hits
```

`TransformerEmbeddings` is the adapter LangChain needs. Chroma asks it for vectors, and sentence-transformers produces them. Each hit is a document plus a cosine distance, where a lower number means a closer match.

Indexing the catalog is a one-time cost. Each query needs one short embedding and a nearest-neighbor lookup, which stays cheap even with ten thousand tools.

### The search and call tools

The model gets two tools. `search_tools` finds catalog entries, and `call_tool` runs one of them.

```python
# agent.py
import json

from langchain_core.tools import tool

from catalog import TOOLS, call_tool
from index import search_tools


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
```

Search returns each match's name, description, and schema, so the model can fill in arguments on its next turn. `call_tool` runs the catalog tool. In this demo, that means the fake weather functions.

### The agent loop

A LangGraph loop ties everything together. The system prompt tells the model to search first, then call.

```python
import os

from langchain_core.messages import SystemMessage
from langchain_openai import ChatOpenAI
from langgraph.graph import START, MessagesState, StateGraph
from langgraph.prebuilt import ToolNode, tools_condition

SYSTEM_PROMPT = """You are a weather assistant.

You have two tools:
- search_tools: find catalog tools by describing the task in plain words, such as "current weather in Berlin" or "air quality".
- call_tool: run a catalog tool by name with its arguments.

Search first when you need a capability. Then call the best match with the arguments from its schema.
Catalog tools return fake demo data. Use that output in your final answer.
Do not invent tool names.
"""

llm = ChatOpenAI(
    model="anthropic/claude-haiku-5.5",
    base_url="https://openrouter.ai/api/v1",
    api_key=os.environ["OPENROUTER_API_KEY"],
).bind_tools([search_catalog, invoke_catalog_tool])


def assistant(state: MessagesState):
    messages = [SystemMessage(content=SYSTEM_PROMPT), *state["messages"]]
    return {"messages": [llm.invoke(messages)]}


builder = StateGraph(MessagesState)
builder.add_node("assistant", assistant)
builder.add_node("tools", ToolNode([search_catalog, invoke_catalog_tool]))
builder.add_edge(START, "assistant")
builder.add_conditional_edges("assistant", tools_condition)
builder.add_edge("tools", "assistant")
graph = builder.compile()
```

`tools_condition` sends the run to `tools` when the model asks for a tool, and ends it when the model answers. After each tool call, the loop returns to `assistant`.

Ask it, "What is the weather in Berlin, and are there any alerts?" It should search, call the matching tools, and then answer.

```zsh
$ uv run python main.py
```

### Summary

Loading every tool into the prompt is risky at scale. Index the catalog once, let the model ask for what it needs through a search tool, and run only the matches. The prompt stays small, and the model picks from a short, relevant list no matter how large the catalog gets.

[Full source code on GitHub](https://github.com/Clivern/Matrix/tree/main/docs/_code/scaling-llm-tool-calling-to-thousands-of-tools).
