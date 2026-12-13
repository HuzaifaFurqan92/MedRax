"""LangGraph agent that lets a chat model call tools until it can answer.

Specification summary (see each method for its own Requires / Ensures):
    The graph alternates ``process`` (ask the model) and ``execute`` (run the tool
    calls the model requested) until the model answers without tool calls.
"""

import json
import logging
import operator
import uuid
from datetime import datetime
from pathlib import Path
from typing import Annotated, Any, TypedDict

from dotenv import load_dotenv
from langchain_core.language_models import BaseChatModel
from langchain_core.messages import AIMessage, AnyMessage, SystemMessage, ToolMessage
from langchain_core.tools import BaseTool
from langgraph.graph import END, StateGraph

from medrax.concurrency import ToolCall, run_tool_calls
from medrax.domain import deep_thaw

_ = load_dotenv()
logger = logging.getLogger(__name__)


class ToolCallLog(TypedDict):
    """One entry of the JSON tool-call log written by ``Agent._save_tool_calls``.

    Attributes:
        timestamp (str): ISO time the entry was written.
        tool_call_id (str): Id of the model's tool call.
        name (str): Name of the tool that was called.
        args (Any): Arguments passed to the tool.
        content (str): Text returned by the tool (or the error text).
    """

    timestamp: str
    tool_call_id: str
    name: str
    args: Any
    content: str


class AgentState(TypedDict):
    """State carried through the graph.

    Attributes:
        messages: Conversation so far; ``operator.add`` makes LangGraph append new messages.
    """

    messages: Annotated[list[AnyMessage], operator.add]


class Agent:
    """Runs a model-and-tools loop.

    Attributes:
        model: Chat model with the tools bound.
        tools (Dict[str, BaseTool]): Available tools by name.
        checkpointer (Any): LangGraph state persistence (None = stateless).
        system_prompt (str): Instructions prepended to every model call.
        workflow: Compiled LangGraph workflow.
        log_tools (bool): Whether tool calls are written to ``log_path``.
        log_path (Path): Directory for JSON tool-call logs (only if ``log_tools``).
        parallel_tools (bool): Run the tool calls of one model turn concurrently.
        max_workers (Optional[int]): Thread cap for parallel mode (None = automatic).
    """

    def __init__(
        self,
        model: BaseChatModel,
        tools: list[BaseTool],
        checkpointer: Any = None,
        system_prompt: str = "",
        log_tools: bool = True,
        log_dir: str | None = "logs",
        parallel_tools: bool = False,
        max_workers: int | None = None,
    ):
        """Build the agent.

        Requires:
            ``max_workers`` is None or >= 1; tool names are unique.
        Ensures:
            ``self.workflow`` is compiled; when ``log_tools`` the log directory exists;
            with the defaults, behaviour equals the original sequential agent.
        Raises:
            ValueError: if ``max_workers`` < 1.
        """
        if max_workers is not None and max_workers < 1:
            raise ValueError("max_workers must be >= 1")
        self.system_prompt = system_prompt
        self.log_tools = log_tools
        self.parallel_tools = parallel_tools
        self.max_workers = max_workers

        if self.log_tools:
            self.log_path = Path(log_dir or "logs")
            self.log_path.mkdir(parents=True, exist_ok=True)

        workflow = StateGraph(AgentState)
        workflow.add_node("process", self.process_request)
        workflow.add_node("execute", self.execute_tools)
        workflow.add_conditional_edges(
            "process", self.has_tool_calls, {True: "execute", False: END}
        )
        workflow.add_edge("execute", "process")
        workflow.set_entry_point("process")

        self.workflow = workflow.compile(checkpointer=checkpointer)
        self.tools = {t.name: t for t in tools}
        self.model = model.bind_tools(tools)

    def process_request(self, state: AgentState) -> dict[str, list[AnyMessage]]:
        """Ask the model for its next message.

        Requires: ``state["messages"]`` is a list of messages (may be empty only if the model accepts it).
        Ensures: returns exactly one new model message under ``"messages"``; ``state`` is not modified.
        """
        messages = state["messages"]
        if self.system_prompt:
            messages = [SystemMessage(content=self.system_prompt)] + messages
        response = self.model.invoke(messages)
        return {"messages": [response]}

    def has_tool_calls(self, state: AgentState) -> bool:
        """Does the latest message request tools?

        Requires: ``state["messages"]`` is non-empty.
        Ensures: True iff the last message is an AI message containing at least one tool call
            (a non-AI last message cannot request tools, so the answer is False).
        Raises: ValueError if the history is empty.
        """
        if not state["messages"]:
            raise ValueError("state must contain at least one message")
        response = state["messages"][-1]
        return isinstance(response, AIMessage) and len(response.tool_calls) > 0

    def execute_tools(self, state: AgentState) -> dict[str, list[ToolMessage]]:
        """Run the tool calls requested by the last message.

        Requires: the last message is an AI message with ``tool_calls`` with unique, non-blank ids.
        Ensures: one ``ToolMessage`` per call, in call order. An unknown tool yields
            "invalid tool, please retry"; a tool that raises yields a "tool error (...)"
            message instead of aborting the run. With ``log_tools`` a JSON log is written.
        """
        last = state["messages"][-1]
        if not isinstance(last, AIMessage):
            raise ValueError("execute_tools requires the last message to be an AIMessage")
        calls = [
            ToolCall(call_id=c["id"] or "", name=c["name"], args=c["args"]) for c in last.tool_calls
        ]
        for call in calls:
            logger.info("Executing tool: %s %s", call.name, dict(call.args))

        findings = run_tool_calls(
            self.tools, calls, parallel=self.parallel_tools, max_workers=self.max_workers
        )

        results = []
        for finding in findings:
            if finding.status.value != "ok":
                logger.warning(
                    "tool %s -> %s: %s", finding.tool_name, finding.status.value, finding.content
                )
            results.append(
                ToolMessage(
                    tool_call_id=finding.call_id,
                    name=finding.tool_name,
                    content=finding.content,
                    additional_kwargs={"args": deep_thaw(finding.args)},
                )
            )

        self._save_tool_calls(results)
        logger.info("Returning to model processing")
        return {"messages": results}

    def _save_tool_calls(self, tool_calls: list[ToolMessage]) -> None:
        """Write ``tool_calls`` to a new JSON file.

        Requires: each item is a ToolMessage (its ``additional_kwargs["args"]`` holds the call args).
        Ensures: when logging is on, exactly one **new** file ``tool_calls_<time>_<id>.json``
            is created and no existing file is overwritten; when off, nothing is written.
        """
        if not self.log_tools:
            return

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
        filename = self.log_path / f"tool_calls_{timestamp}_{uuid.uuid4().hex[:8]}.json"

        logs: list[ToolCallLog] = []
        for call in tool_calls:
            logs.append(
                ToolCallLog(
                    tool_call_id=call.tool_call_id,
                    name=call.name or "",
                    args=call.additional_kwargs.get("args"),
                    content=str(call.content),
                    timestamp=datetime.now().isoformat(),
                )
            )

        with open(filename, "w") as f:
            json.dump(logs, f, indent=4)
