from functools import lru_cache

from fastapi import Depends, FastAPI
from pydantic import BaseModel, Field

from .agent import Agent
from .example_tools import registry
from .llm import LLMClient

app = FastAPI(title="AI agent starter")


@lru_cache
def get_agent() -> Agent:
    return Agent(LLMClient(), registry)


class ChatRequest(BaseModel):
    message: str
    history: list[dict] = Field(default_factory=list)


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/chat")
def chat(request: ChatRequest, agent: Agent = Depends(get_agent)):
    result = agent.run(request.message, request.history)
    return {"reply": result.reply, "steps": result.steps}
