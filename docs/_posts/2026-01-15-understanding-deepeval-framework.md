---
title: Understanding DeepEval Framework
date: 2026-01-15 00:00:00
featured_image: https://images.unsplash.com/photo-1670931814981-9a848d5df3d4?q=90&fm=jpg&w=1000&fit=max
excerpt: A normal test compares a result with what you expect. An AI agent gives a different answer every time, so you need a judge that can read it. This is how DeepEval keeps the shape of a test for agents.
keywords: deepeval, evals, llm, langgraph, openrouter, python, agents, testing
---

![](https://images.unsplash.com/photo-1670931814981-9a848d5df3d4?q=90&fm=jpg&w=1000&fit=max)

A normal test is simple. You call a function, you compare the result with what you expect, and it passes or fails. Run it a thousand times and you get the same answer a thousand times. That is what makes it a test.

An AI agent breaks that rule. Ask it the same question twice and you get two different answers. Both can be right. The wording changes, the order of the sentences changes, and sometimes it picks a different tool to get there. `assert answer == "It is 24°C and sunny in Berlin."` fails the moment a good answer is worded differently.

### Why the old tests don't fit

Code is deterministic. The same input gives the same output, so you can write the output down and check for it.

An agent is not. The model samples its answer, so the text you get is one of many good answers. What you want to know is no longer "is this the exact string?" but questions like these:

- Did it call the right tools?
- Did it answer what was asked?
- Did it make anything up?
- Does it read well?

You can't check those with `==`. You need something that understands the answer, and that is another model. `DeepEval` gives you that, and it keeps the shape of a test you already know: a test case, a few metrics, a threshold, and pass or fail. It runs on `pytest`, so your evals look like your tests.

### The agent

A small `LangGraph` agent shows the whole flow. It talks to a model through OpenRouter and has two tools. The tools are dummies that return fixed text, since the point is how the agent uses them:

```python
# agent.py
import os

from langchain_core.tools import tool
from langchain_openai import ChatOpenAI
from langgraph.graph import START, MessagesState, StateGraph
from langgraph.prebuilt import ToolNode, tools_condition


@tool
def get_weather(city: str) -> str:
    """Return the current weather for a city."""
    return f"It is 24°C and sunny in {city}."


@tool
def get_time(city: str) -> str:
    """Return the local time in a city."""
    return f"It is 14:30 in {city}."


tools = [get_weather, get_time]

llm = ChatOpenAI(
    model="anthropic/claude-haiku-5.5",
    base_url="https://openrouter.ai/api/v1",
    api_key=os.environ["OPENROUTER_API_KEY"],
).bind_tools(tools)


def assistant(state: MessagesState):
    return {"messages": [llm.invoke(state["messages"])]}


builder = StateGraph(MessagesState)
builder.add_node("assistant", assistant)
builder.add_node("tools", ToolNode(tools))
builder.add_edge(START, "assistant")
builder.add_conditional_edges("assistant", tools_condition)
builder.add_edge("tools", "assistant")

graph = builder.compile()
```

OpenRouter speaks the OpenAI API, so `ChatOpenAI` with OpenRouter's `base_url` is all it takes. `tools_condition` sends the run to the `tools` node when the model asks for a tool, and ends it when the model answers. The loop goes back to `assistant` after each tool call, so the model can call one tool, read the result, and call the next.

Ask it "What is the weather in Berlin, and what time is it there?" and it should call both tools, then answer with both facts.

### The eval

The eval runs the agent, collects the tools it called, and hands everything to two metrics:

```python
# test_agent.py
from deepeval import assert_test
from deepeval.metrics import GEval, ToolCorrectnessMetric
from deepeval.models import OpenRouterModel
from deepeval.test_case import LLMTestCase, SingleTurnParams, ToolCall

from agent import graph

judge = OpenRouterModel(model="anthropic/claude-sonnet-5.5")


def run(question: str) -> LLMTestCase:
    messages = graph.invoke({"messages": [("user", question)]})["messages"]
    outputs = {
        message.tool_call_id: message.content
        for message in messages
        if message.type == "tool"
    }
    tools_called = [
        ToolCall(
            name=call["name"],
            input_parameters=call["args"],
            output=outputs.get(call["id"]),
        )
        for message in messages
        for call in getattr(message, "tool_calls", [])
    ]
    return LLMTestCase(
        input=question,
        actual_output=messages[-1].content,
        tools_called=tools_called,
        expected_tools=[ToolCall(name="get_weather"), ToolCall(name="get_time")],
    )


def test_weather_and_time():
    test_case = run("What is the weather in Berlin, and what time is it there?")

    tool_correctness = ToolCorrectnessMetric(model=judge, threshold=1.0)
    answer = GEval(
        name="Answers both parts",
        criteria=(
            "The answer gives the weather and the local time in Berlin, "
            "and does not invent facts the tools did not return."
        ),
        evaluation_params=[
            SingleTurnParams.INPUT,
            SingleTurnParams.ACTUAL_OUTPUT,
            SingleTurnParams.TOOLS_CALLED,
        ],
        model=judge,
        threshold=0.7,
    )
    assert_test(test_case, [tool_correctness, answer])
```

The `LLMTestCase` is the record of one run: the question, the final answer, the tools the agent called and the tools you expected. The metrics read it and each gives a score from 0 to 1:

- `ToolCorrectnessMetric` compares `tools_called` with `expected_tools`. A threshold of `1.0` means both tools must be called. This part is close to a normal test, since tool names don't drift the way text does.
- `GEval` is the judge. You write the criteria in plain words, and a model scores the answer against them. A threshold of `0.7` lets a good answer pass however it is worded.

`assert_test` fails the test if any metric scores below its threshold, and prints each score with the judge's reason. The test file is a normal `pytest` file, so you can run it either way:

```
$ export OPENROUTER_API_KEY=...

# with plain pytest
$ pytest test_agent.py

# or with the DeepEval runner
$ deepeval test run test_agent.py
```

`pytest` is enough on its own, and it fits into the test setup you already have. `deepeval test run` wraps `pytest` and adds a summary table of every score and reason at the end of the run, plus options to run test cases in parallel and cache results.

The judge should be a stronger model than the agent. A model tends to miss its own mistakes.

### What changes in practice

A few habits follow from all this:

- Check the hard things first, without a judge. If the agent wrote nothing, or went over a length limit, fail with a plain `assert` before paying a model to grade it.
- Keep cases in a dataset, not in the test. A list of questions and settings grows as you find new ways the agent fails.
- Expect some noise. A score of `0.68` on one run and `0.74` on the next is normal. Set thresholds a little below the score of a good answer, and look at the judge's reason when a test fails.
- Run evals on their own. They call real models, so they are slow and cost money. Keep them out of the unit test run and start them on purpose.

The rule is the same as for any test: decide what a good result looks like, then check for it. With an agent, a good result is a description, not a string, so you need a judge that can read it.
