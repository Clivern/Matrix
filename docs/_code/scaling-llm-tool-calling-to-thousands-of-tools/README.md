# Scaling LLM Tool Calling to Thousands of Tools

Index a tool catalog in Chroma, search it with embeddings, and let a LangGraph agent call only the tools it finds. Catalog tools return fake weather data.

```zsh
uv sync
cp .env.example .env   # set OPENROUTER_API_KEY
uv run python main.py
```
