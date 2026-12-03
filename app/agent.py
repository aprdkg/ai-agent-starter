"""The agent loop: ask the model, run any tools it requests, repeat."""
import json
from dataclasses import dataclass, field

DEFAULT_SYSTEM_PROMPT = (
    "You are a concise support assistant. Use the tools to look up facts. "
    "If you cannot resolve a request, create a support ticket. Never invent order data."
)


@dataclass
class AgentResult:
    reply: str
    steps: list = field(default_factory=list)  # [{"tool": ..., "arguments": ..., "result": ...}]
    messages: list = field(default_factory=list)


class Agent:
    def __init__(self, llm, registry, system_prompt=DEFAULT_SYSTEM_PROMPT, max_steps=5):
        self.llm = llm
        self.registry = registry
        self.system_prompt = system_prompt
        self.max_steps = max_steps

    def run(self, user_message, history=None):
        messages = [{"role": "system", "content": self.system_prompt}]
        messages += list(history or [])
        messages.append({"role": "user", "content": user_message})
        steps = []

        for _ in range(self.max_steps):
            reply = self.llm.chat(messages, tools=self.registry.schemas())
            messages.append(reply)
            tool_calls = reply.get("tool_calls") or []
            if not tool_calls:
                return AgentResult(reply.get("content") or "", steps, messages)

            for call in tool_calls:
                name = call["function"]["name"]
                try:
                    arguments = json.loads(call["function"].get("arguments") or "{}")
                except json.JSONDecodeError:
                    arguments = {}
                result = self.registry.call(name, arguments)
                steps.append({"tool": name, "arguments": arguments, "result": result})
                messages.append({"role": "tool", "tool_call_id": call["id"], "content": result})

        return AgentResult("I could not finish this request. A human will follow up.", steps, messages)
