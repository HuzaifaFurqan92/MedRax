"""Regression tests for bugs found during code review (see docs/BUG_LOG.md)."""
import json

import pytest
from langchain_core.messages import HumanMessage, ToolMessage

import medrax.agent.agent as agent_module
from medrax.agent import Agent
from fakes import FakeModel, FrozenDatetime, make_tool, tool_call_message
from langchain_core.messages import AIMessage


def _agent(tmp_path, script=None, tools=None):
    return Agent(
        FakeModel(script or []), tools=tools or [], log_tools=True, log_dir=str(tmp_path / "logs")
    )


def test_bug1_two_log_writes_in_same_second_do_not_overwrite(tmp_path, monkeypatch):
    """BUG-1: log filename had 1-second resolution, so a 2nd write overwrote the 1st."""
    monkeypatch.setattr(agent_module, "datetime", FrozenDatetime)
    agent = _agent(tmp_path)
    m1 = ToolMessage(tool_call_id="a", name="t", content="first")
    m2 = ToolMessage(tool_call_id="b", name="t", content="second")
    agent._save_tool_calls([m1])
    agent._save_tool_calls([m2])
    files = sorted((tmp_path / "logs").glob("tool_calls_*.json"))
    assert len(files) == 2, "second log silently overwrote the first"
    contents = {json.loads(f.read_text())[0]["content"] for f in files}
    assert contents == {"first", "second"}
