import json

from fastapi.testclient import TestClient

from app.agent import Agent
from app.example_tools import TICKETS, registry
from app.main import app, get_agent


class FakeLLM:
    """Plays back scripted assistant messages, so tests need no API key."""

    def __init__(self, script):
        self.script = list(script)
        self.calls = 0

    def chat(self, messages, tools=None):
        self.calls += 1
        return self.script.pop(0)


def tool_call(name, arguments, call_id="call_1"):
    return {
        "role": "assistant",
        "content": None,
        "tool_calls": [
            {"id": call_id, "type": "function", "function": {"name": name, "arguments": json.dumps(arguments)}}
        ],
    }


def test_agent_calls_tool_then_answers():
    llm = FakeLLM([
        tool_call("get_order_status", {"order_id": "A-1001"}),
        {"role": "assistant", "content": "Order A-1001 has shipped."},
    ])
    result = Agent(llm, registry).run("Where is order A-1001?")
    assert result.reply == "Order A-1001 has shipped."
    assert result.steps[0]["tool"] == "get_order_status"
    assert json.loads(result.steps[0]["result"])["status"] == "shipped"


def test_unknown_tool_returns_error_to_model():
    llm = FakeLLM([tool_call("delete_everything", {}), {"role": "assistant", "content": "Sorry."}])
    result = Agent(llm, registry).run("do something odd")
    assert "unknown tool" in result.steps[0]["result"]
    assert result.reply == "Sorry."


def test_stops_after_max_steps():
    llm = FakeLLM([tool_call("get_order_status", {"order_id": "A-1001"}, f"c{i}") for i in range(3)])
    result = Agent(llm, registry, max_steps=3).run("loop")
    assert llm.calls == 3
    assert "could not finish" in result.reply


def test_ticket_tool_creates_ticket():
    TICKETS.clear()
    llm = FakeLLM([
        tool_call("create_support_ticket", {"subject": "Refund", "details": "Wrong item"}),
        {"role": "assistant", "content": "Ticket T-1 created."},
    ])
    Agent(llm, registry).run("I want a refund")
    assert TICKETS[0]["subject"] == "Refund"


def test_chat_endpoint_with_fake_llm():
    llm = FakeLLM([{"role": "assistant", "content": "Hello!"}])
    app.dependency_overrides[get_agent] = lambda: Agent(llm, registry)
    try:
        client = TestClient(app)
        response = client.post("/chat", json={"message": "hi"})
        assert response.status_code == 200
        assert response.json()["reply"] == "Hello!"
        assert client.get("/health").json() == {"status": "ok"}
    finally:
        app.dependency_overrides.clear()
