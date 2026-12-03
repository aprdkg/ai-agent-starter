"""Minimal client for any OpenAI-compatible chat completions API."""
import os

import httpx


class LLMClient:
    """Talks to /chat/completions. Works with OpenAI, Azure OpenAI proxies,
    OpenRouter, vLLM, Ollama (OpenAI mode) and similar servers."""

    def __init__(self, base_url=None, api_key=None, model=None, timeout=30.0):
        self.base_url = (base_url or os.getenv("LLM_BASE_URL", "https://api.openai.com/v1")).rstrip("/")
        self.api_key = api_key or os.getenv("LLM_API_KEY", "")
        self.model = model or os.getenv("LLM_MODEL", "gpt-4o-mini")
        self.timeout = timeout

    def chat(self, messages, tools=None):
        """Send the conversation and return the assistant message (a dict)."""
        payload = {"model": self.model, "messages": messages}
        if tools:
            payload["tools"] = tools
        response = httpx.post(
            f"{self.base_url}/chat/completions",
            json=payload,
            headers={"Authorization": f"Bearer {self.api_key}"},
            timeout=self.timeout,
        )
        response.raise_for_status()
        return response.json()["choices"][0]["message"]
