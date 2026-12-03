# AI agent starter

A small, tested FastAPI service that runs an LLM agent with tool calling. It is the skeleton we start from when a client wants an assistant that does real work in their systems (look up an order, update a CRM record, open a ticket) instead of only chatting.

Built by [APRD](https://aprd.kg), a senior engineering team in Bishkek. Case studies: https://aprd.kg/cases

## What is inside

- `app/llm.py` talks to any OpenAI-compatible chat completions API (OpenAI, OpenRouter, vLLM, Ollama in OpenAI mode).
- `app/tools.py` is a tiny tool registry. Decorate a function and the agent can call it. Tool errors go back to the model as JSON so it can recover.
- `app/agent.py` is the loop: ask the model, run the requested tools, repeat, stop after `max_steps`.
- `app/example_tools.py` has two example tools (order status, support ticket) on in-memory data. Replace them with your CRM, ERP or database calls.
- `app/main.py` exposes `POST /chat` and `GET /health`.
- `tests/` run without an API key, using a scripted fake model.

## Run it

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env   # then set LLM_API_KEY and export the variables
pytest -q
uvicorn app.main:app --reload
```

```bash
curl -s localhost:8000/chat -H 'content-type: application/json' \
  -d '{"message": "Where is order A-1001?"}'
```

Or with Docker: `docker build -t ai-agent-starter . && docker run -p 8000:8000 --env-file .env ai-agent-starter`

## Before this goes to production

This is a starting point, not a finished product. For a real deployment you will also want authentication on `/chat`, per-user conversation storage, rate limits, logging of tool calls, an allow-list of what each tool may change, and evaluation tests against real conversations. If you want help with that, write to contact@aprd.kg.

## License

MIT
