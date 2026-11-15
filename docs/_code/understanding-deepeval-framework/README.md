# Understanding DeepEval Framework

A small LangGraph agent with two tools, and a DeepEval test that grades it with a judge model through OpenRouter.

```zsh
uv sync
cp .env.example .env   # set OPENROUTER_API_KEY

# with plain pytest
uv run pytest test_agent.py

# or with the DeepEval runner
uv run deepeval test run test_agent.py
```
