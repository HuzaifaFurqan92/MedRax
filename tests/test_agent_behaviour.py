"""Characterisation tests: pin observable Agent behaviour BEFORE refactoring (Week 8 discipline:
refactoring commits must not change behaviour), plus tests for the new opt-in parallel mode."""
import json
import threading

import pytest
from langchain_core.messages import AIMessage, HumanMessage, ToolMessage

from medrax.agent import Agent
from fakes import FakeModel, make_tool, tool_call_message


def run(tmp_path, script, tools, **kw):
    agent = Agent(FakeModel(script), tools=tools, log_dir=str(tmp_path / "logs"), **kw)
    return agent, agent.workflow.invoke({"messages": [HumanMessage(content="q")]})


def test_log_file_schema_is_preserved(tmp_path):
    script = [tool_call_message(("echo", {"x": "hi"}, "c1")), AIMessage(content="done")]
    agent, _ = run(tmp_path, script, [make_tool("echo", lambda x="": f"echo:{x}")])
    files = list((tmp_path / "logs").glob("tool_calls_*.json"))
    assert len(files) == 1
    entry = json.loads(files[0].read_text())[0]
    assert set(entry) == {"tool_call_id", "name", "args", "content", "timestamp"}
    assert entry["args"] == {"x": "hi"} and entry["content"] == "echo:hi" and entry["name"] == "echo"


def test_message_flow_and_tool_message_fields(tmp_path):
    script = [tool_call_message(("echo", {"x": "a"}, "c1")), AIMessage(content="final")]
    _, out = run(tmp_path, script, [make_tool("echo", lambda x="": x * 2)])
    kinds = [type(m).__name__ for m in out["messages"]]
    assert kinds == ["HumanMessage", "AIMessage", "ToolMessage", "AIMessage"]
    tm = out["messages"][2]
    assert tm.tool_call_id == "c1" and tm.name == "echo" and tm.content == "aa"


def test_multiple_calls_in_one_turn_keep_order(tmp_path):
    script = [tool_call_message(("a", {}, "1"), ("b", {}, "2")), AIMessage(content="ok")]
    tools = [make_tool("a", lambda x="": "A"), make_tool("b", lambda x="": "B")]
    _, out = run(tmp_path, script, tools)
    assert [m.content for m in out["messages"] if isinstance(m, ToolMessage)] == ["A", "B"]


def test_logging_disabled_writes_nothing(tmp_path):
    script = [tool_call_message(("a", {}, "1")), AIMessage(content="ok")]
    agent = Agent(FakeModel(script), tools=[make_tool("a", lambda x="": "A")],
                  log_tools=False, log_dir=str(tmp_path / "logs"))
    agent.workflow.invoke({"messages": [HumanMessage(content="q")]})
    assert not (tmp_path / "logs").exists()


# ---- new opt-in feature: parallel tool execution ----------------------------------------
def test_parallel_tools_flag_runs_calls_concurrently_and_keeps_order(tmp_path):
    barrier = threading.Barrier(2, timeout=2.0)

    def meet(x: str = "") -> str:
        barrier.wait()
        return "met"

    script = [tool_call_message(("a", {}, "1"), ("b", {}, "2")), AIMessage(content="ok")]
    tools = [make_tool("a", meet), make_tool("b", meet)]
    _, out = run(tmp_path, script, tools, parallel_tools=True)
    assert [m.content for m in out["messages"] if isinstance(m, ToolMessage)] == ["met", "met"]


def test_default_is_sequential_for_backward_compatibility(tmp_path):
    assert Agent(FakeModel([]), tools=[], log_dir=str(tmp_path)).parallel_tools is False


@pytest.mark.parametrize("bad", [0, -3])
def test_invalid_max_workers_rejected_at_construction(tmp_path, bad):
    with pytest.raises(ValueError):
        Agent(FakeModel([]), tools=[], log_dir=str(tmp_path), max_workers=bad)


def test_has_tool_calls_is_false_for_a_non_ai_last_message(tmp_path):
    agent = Agent(FakeModel([]), tools=[], log_dir=str(tmp_path))
    assert agent.has_tool_calls({"messages": [HumanMessage(content="hi")]}) is False
    assert agent.has_tool_calls({"messages": [AIMessage(content="no tools")]}) is False


def test_execute_tools_rejects_non_ai_last_message(tmp_path):
    agent = Agent(FakeModel([]), tools=[], log_dir=str(tmp_path))
    with pytest.raises(ValueError):
        agent.execute_tools({"messages": [HumanMessage(content="hi")]})
