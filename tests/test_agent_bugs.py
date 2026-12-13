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
    m1 = ToolMessage(tool_call_id="a", name="t", content="first", args={})
    m2 = ToolMessage(tool_call_id="b", name="t", content="second", args={})
    agent._save_tool_calls([m1])
    agent._save_tool_calls([m2])
    files = sorted((tmp_path / "logs").glob("tool_calls_*.json"))
    assert len(files) == 2, "second log silently overwrote the first"
    contents = {json.loads(f.read_text())[0]["content"] for f in files}
    assert contents == {"first", "second"}


def test_bug2_failing_tool_does_not_crash_agent_loop(tmp_path):
    """BUG-2: an exception inside a tool propagated out of the graph and killed the run."""
    def boom(x: str) -> str:
        raise RuntimeError("weights missing")

    script = [
        tool_call_message(("boom", {"x": "img.png"}, "c1")),
        AIMessage(content="final answer"),
    ]
    agent = _agent(tmp_path, script, [make_tool("boom", boom)])
    out = agent.workflow.invoke({"messages": [HumanMessage(content="q")]})
    tool_msgs = [m for m in out["messages"] if isinstance(m, ToolMessage)]
    assert len(tool_msgs) == 1
    assert "weights missing" in tool_msgs[0].content
    assert out["messages"][-1].content == "final answer"


def test_unknown_tool_name_is_reported_not_raised(tmp_path):
    """Characterisation test: documented behaviour that must NOT change."""
    script = [tool_call_message(("nope", {}, "c1")), AIMessage(content="ok")]
    agent = _agent(tmp_path, script, [make_tool("real", lambda x="": "r")])
    out = agent.workflow.invoke({"messages": [HumanMessage(content="q")]})
    tool_msgs = [m for m in out["messages"] if isinstance(m, ToolMessage)]
    assert tool_msgs[0].content == "invalid tool, please retry"


def test_bug3_has_tool_calls_rejects_empty_history_with_clear_error(tmp_path):
    """BUG-3: empty message list raised an opaque IndexError."""
    agent = _agent(tmp_path)
    with pytest.raises(ValueError, match="at least one message"):
        agent.has_tool_calls({"messages": []})
