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
