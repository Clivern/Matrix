from dotenv import load_dotenv

from agent import build_graph
from catalog import TOOLS, call_tool, tool_text
from index import search_tools

load_dotenv()


if __name__ == "__main__":
    print(tool_text(TOOLS[0]))
    print(search_tools("what is the weather in Berlin"))
    print(search_tools("air quality in Paris"))
    print(search_tools("any storm warnings for Tokyo"))
    print(call_tool("get_current_weather", {"city": "Berlin"}))
    print(call_tool("get_forecast", {"city": "Berlin", "days": 2}))

    graph = build_graph()
    out = graph.invoke(
        {
            "messages": [
                {
                    "role": "user",
                    "content": "What is the weather in Berlin, and are there any alerts?",
                }
            ]
        }
    )
    for msg in out["messages"]:
        print(f"{msg.type}: {msg.content}")
        if getattr(msg, "tool_calls", None):
            print(" tool_calls:", msg.tool_calls)
