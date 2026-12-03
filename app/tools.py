"""A tiny tool registry: decorate a function and the agent can call it."""
import json
from dataclasses import dataclass
from typing import Callable


@dataclass
class Tool:
    name: str
    description: str
    parameters: dict
    func: Callable


class ToolRegistry:
    def __init__(self):
        self._tools = {}

    def register(self, name, description, parameters):
        def decorator(func):
            self._tools[name] = Tool(name, description, parameters, func)
            return func

        return decorator

    def schemas(self):
        """Tool definitions in the OpenAI function-calling format."""
        return [
            {
                "type": "function",
                "function": {"name": t.name, "description": t.description, "parameters": t.parameters},
            }
            for t in self._tools.values()
        ]

    def call(self, name, arguments):
        """Run a tool and always return a JSON string, even on failure,
        so the model can read the error and recover."""
        tool = self._tools.get(name)
        if tool is None:
            return json.dumps({"error": f"unknown tool: {name}"})
        try:
            return json.dumps(tool.func(**arguments), default=str)
        except Exception as exc:  # noqa: BLE001 - report any tool failure to the model
            return json.dumps({"error": f"{type(exc).__name__}: {exc}"})
