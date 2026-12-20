"""Backends for ``run_live``: a scripted stub (tests/demos) and an adapter for the MedRAX agent.

The adapter is written against MedRAX's documented usage (``initialize_agent`` in main.py and
the message layout used by interface.py) but has only been exercised with fakes in this
repository: running it needs model weights and an LLM endpoint.
"""
from __future__ import annotations

import base64
import os
import re
import time
import uuid
from collections.abc import Callable, Mapping
from pathlib import Path
from typing import Any

from .emitter import TOOL_CLASS_MAP
from .planner import ExecutionPlan
from .telemetry import CaseTelemetry

__all__ = ["ScriptedBackend", "MedRAXAgentBackend", "build_medrax_backend", "extract_choice"]

_ANSWER_RE = re.compile(r"\banswer\s*(?:is|:)?\s*\(?([A-F])\)?(?![A-Za-z])", re.IGNORECASE)
_LAST_LINE_RE = re.compile(r"^\s*\(?([A-F])\)?[.):]?\s*$")


def extract_choice(text: str) -> str | None:
    """Pull a multiple-choice letter A-F out of a model reply.

    Requires: ``text`` is a str.
    Ensures: returns the letter after an "answer is/:" phrase if present (last such phrase wins),
        else a lone letter on the final non-empty line, else None. Never raises.
    """
    matches = _ANSWER_RE.findall(text)
    if matches:
        return matches[-1].upper()
    lines = [ln for ln in text.splitlines() if ln.strip()]
    if lines:
        m = _LAST_LINE_RE.match(lines[-1])
        if m:
            return m.group(1).upper()
    return None


class ScriptedBackend:
    """Deterministic stub: answers come from a mapping case_id -> answer.

    Used for tests and for demonstrating the pipeline offline; it says nothing about MedRAX accuracy.
    """

    def __init__(self, answers: Mapping[str, str], delay_s: float = 0.0) -> None:
        self._answers = dict(answers)  # defensive copy
        self._delay_s = delay_s

    def answer(self, case: CaseTelemetry) -> str:
        """Ensures: the scripted answer; raises LookupError for an unknown case id."""
        if self._delay_s:
            time.sleep(self._delay_s)
        try:
            return self._answers[case.case_id]
        except KeyError:
            raise LookupError(f"no scripted answer for {case.case_id}") from None


class MedRAXAgentBackend:
    """Adapter: ask a MedRAX ``Agent`` one case and return the chosen option.

    Message layout mirrors ``interface.py``: an ``image_path:`` message, the image as a base64
    data URL (when the file exists), then the question text. Every call uses a fresh
    ``thread_id`` so cases never share conversation memory.
    """

    def __init__(self, agent: Any) -> None:
        self._agent = agent

    def answer(self, case: CaseTelemetry) -> str:
        """Requires: the agent exposes ``workflow.invoke``. Ensures: the reply's option letter
        (via ``extract_choice``) or, if none is found, the stripped reply text."""
        messages: list[dict[str, Any]] = [{"role": "user", "content": f"image_path: {case.image_path}"}]
        path = Path(case.image_path)
        if path.is_file():
            b64 = base64.b64encode(path.read_bytes()).decode("utf-8")
            messages.append({"role": "user", "content": [
                {"type": "image_url", "image_url": {"url": f"data:image/png;base64,{b64}"}}]})
        messages.append({"role": "user", "content": [{"type": "text", "text": case.question}]})
        config = {"configurable": {"thread_id": f"{case.case_id}-{uuid.uuid4().hex[:8]}"}}
        out = self._agent.workflow.invoke({"messages": messages}, config)
        content = out["messages"][-1].content
        if isinstance(content, list):  # content blocks
            content = " ".join(b.get("text", "") if isinstance(b, dict) else str(b) for b in content)
        text = str(content)
        return extract_choice(text) or text.strip()


def build_medrax_backend(
    plan: ExecutionPlan,
    initialize_agent: Callable[..., Any] | None = None,
    env: Mapping[str, str] | None = None,
) -> MedRAXAgentBackend:
    """Create the real-agent backend from a plan.

    Requires: the repo root is importable (so ``main.initialize_agent`` can be imported) unless
        ``initialize_agent`` is injected (tests).
    Ensures: tool names are mapped with the emitter's TOOL_CLASS_MAP; device, model, temperature
        and weights directory come from the plan; API key / base URL from OPENAI_API_KEY /
        OPENAI_BASE_URL. Note: MedRAX's ``build_tools`` fixes 8-bit loading itself, so a
        ``quantize`` rule cannot be forwarded (documented limitation).
    """
    env = os.environ if env is None else env
    if initialize_agent is None:
        from main import initialize_agent as _init  # heavy import, deliberately lazy
        initialize_agent = _init
    openai_kwargs = {}
    if env.get("OPENAI_API_KEY"):
        openai_kwargs["api_key"] = env["OPENAI_API_KEY"]
    if env.get("OPENAI_BASE_URL"):
        openai_kwargs["base_url"] = env["OPENAI_BASE_URL"]
    agent, _tools = initialize_agent(
        "medrax/docs/system_prompts.txt",
        tools_to_use=[TOOL_CLASS_MAP[t] for t in plan.tools if t in TOOL_CLASS_MAP],
        model_dir=plan.weights, device=plan.device, model=plan.model,
        temperature=plan.temperature, openai_kwargs=openai_kwargs,
    )
    return MedRAXAgentBackend(agent)
