"""Test doubles: no GPU, weights, network or API key needed."""
from __future__ import annotations

from datetime import datetime
from typing import Any, List

from langchain_core.messages import AIMessage
from langchain_core.tools import StructuredTool


class FakeModel:
    """Scripted chat model: returns the queued AIMessages in order."""

    def __init__(self, script: List[AIMessage]):
        self._script = list(script)
        self.calls = 0

    def bind_tools(self, tools: Any) -> "FakeModel":
        return self

    def invoke(self, messages: Any) -> AIMessage:
        msg = self._script[self.calls]
        self.calls += 1
        return msg


def tool_call_message(*calls: tuple) -> AIMessage:
    """Build an AIMessage requesting tool calls: (name, args, id)."""
    return AIMessage(
        content="", tool_calls=[{"name": n, "args": a, "id": i} for n, a, i in calls]
    )


def make_tool(name: str, func):
    return StructuredTool.from_function(func=func, name=name, description=f"fake {name}")


class FrozenDatetime(datetime):
    """datetime whose now() never advances (simulates two events in one second)."""

    @classmethod
    def now(cls, tz=None):  # type: ignore[override]
        return datetime(2026, 1, 1, 12, 0, 0, 0)
