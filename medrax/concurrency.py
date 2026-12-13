"""Concurrent execution of independent tool calls, with thread-safe shared state.

Course mapping: shared-memory model, thread safety, race conditions (W15);
specifications / contracts (W4); ADT invariants (W11).

Thread-safety argument
----------------------
* ``run_tool_calls`` shares **no mutable state** between worker threads: each
  worker gets its own deep-thawed copy of the (frozen) call arguments and returns
  an immutable ``ToolFinding``; results are gathered in input order by
  ``ThreadPoolExecutor.map``. Nothing needs a lock.
* ``ThreadSafeFindingStore`` and ``AtomicCounter`` do share state. Each guards
  *all* reads and writes of it with one private ``threading.Lock`` that is never
  held while calling foreign code, so every public method is one critical
  section (linearisable) and no lock-ordering deadlock is possible.
"""

from __future__ import annotations

import threading
from collections.abc import Mapping, Sequence
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, field
from typing import Any

from medrax.domain import FindingStatus, ToolFinding, deep_freeze, deep_thaw

__all__ = [
    "ToolCall",
    "invoke_tool_call",
    "run_tool_calls",
    "ThreadSafeFindingStore",
    "AtomicCounter",
]

INVALID_TOOL_MESSAGE = "invalid tool, please retry"  # same text the original agent returned


@dataclass(frozen=True)
class ToolCall:
    """A request to run tool ``name`` with ``args``. Immutable.

    Requires: ``call_id`` and ``name`` non-blank strings; ``args`` a Mapping.
    Ensures: ``args`` is a deep-frozen copy of the caller's mapping.
    """

    call_id: str
    name: str
    args: Mapping[str, Any] = field(hash=False)

    def __post_init__(self) -> None:
        if not isinstance(self.call_id, str) or not self.call_id.strip():
            raise ValueError("call_id must be a non-blank string")
        if not isinstance(self.name, str) or not self.name.strip():
            raise ValueError("name must be a non-blank string")
        if not isinstance(self.args, Mapping):
            raise TypeError("args must be a Mapping")
        object.__setattr__(self, "args", deep_freeze(self.args))


def invoke_tool_call(tools: Mapping[str, Any], call: ToolCall) -> ToolFinding:
    """Run one tool call and always return a finding (never raise for tool problems).

    Requires: ``tools`` maps names to objects with ``.invoke(args: dict)``.
    Ensures: unknown tool -> status INVALID_TOOL; exception inside the tool ->
        status ERROR with the exception text; otherwise status OK and
        ``content == str(result)``. The tool receives its own mutable copy of the args.
    """
    tool = tools.get(call.name)
    if tool is None:
        return ToolFinding(
            call.call_id, call.name, call.args, INVALID_TOOL_MESSAGE, FindingStatus.INVALID_TOOL
        )
    try:
        result = tool.invoke(deep_thaw(call.args))
    except Exception as exc:  # noqa: BLE001 - boundary: a failing tool must not end the run
        return ToolFinding(
            call.call_id,
            call.name,
            call.args,
            f"tool error ({type(exc).__name__}): {exc}",
            FindingStatus.ERROR,
        )
    return ToolFinding(call.call_id, call.name, call.args, str(result), FindingStatus.OK)


def run_tool_calls(
    tools: Mapping[str, Any],
    calls: Sequence[ToolCall],
    *,
    parallel: bool = False,
    max_workers: int | None = None,
) -> tuple[ToolFinding, ...]:
    """Execute ``calls`` and return one finding per call, **in input order**.

    Requires: call ids are unique; ``max_workers`` is None or >= 1.
    Ensures: ``len(result) == len(calls)`` and ``result[i].call_id == calls[i].call_id``;
        ``parallel=True`` and ``parallel=False`` give equal results for pure tools.
    Raises: ValueError on duplicate call ids or ``max_workers < 1``.
    """
    if max_workers is not None and max_workers < 1:
        raise ValueError("max_workers must be >= 1")
    ids = [c.call_id for c in calls]
    if len(ids) != len(set(ids)):
        raise ValueError("call ids must be unique")
    if not calls:
        return ()
    if not parallel or len(calls) == 1:
        return tuple(invoke_tool_call(tools, c) for c in calls)
    workers = max_workers or min(len(calls), 8)
    with ThreadPoolExecutor(max_workers=workers) as pool:
        return tuple(pool.map(lambda c: invoke_tool_call(tools, c), calls))


class ThreadSafeFindingStore:
    """Thread-safe collector of findings keyed by call id.

    Abstraction function:
        AF(_by_id) = the set of findings recorded so far, ordered by insertion.
    Representation invariant:
        every key equals ``finding.call_id`` of its value, and values are ``ToolFinding``.
    Thread safety: every public method holds ``_lock`` for its whole body.
    ``_check_rep`` is called *with the lock held* and must not take it again.
    """

    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._by_id: dict[str, ToolFinding] = {}
        with self._lock:
            assert self._check_rep()

    def _check_rep(self) -> bool:
        assert isinstance(self._by_id, dict)
        for key, value in self._by_id.items():
            assert isinstance(value, ToolFinding) and key == value.call_id
        return True

    def put(self, finding: ToolFinding) -> None:
        """Requires: ``finding`` is a ToolFinding whose call_id is not stored yet.

        Raises: TypeError / ValueError (duplicate). Ensures: ``get(finding.call_id) == finding``.
        """
        if not isinstance(finding, ToolFinding):
            raise TypeError("finding must be a ToolFinding")
        with self._lock:
            assert self._check_rep()
            if finding.call_id in self._by_id:
                raise ValueError(f"duplicate call_id: {finding.call_id}")
            self._by_id[finding.call_id] = finding
            assert self._check_rep()

    def get(self, call_id: str) -> ToolFinding | None:
        """Look up a finding.

        Ensures: the stored finding for ``call_id``, or None if absent.
        """
        with self._lock:
            assert self._check_rep()
            result = self._by_id.get(call_id)
            assert self._check_rep()
            return result

    def snapshot(self) -> tuple[ToolFinding, ...]:
        """Ensures: an immutable consistent copy, in insertion order."""
        with self._lock:
            assert self._check_rep()
            result = tuple(self._by_id.values())
            assert self._check_rep()
            return result

    def __len__(self) -> int:
        with self._lock:
            assert self._check_rep()
            result = len(self._by_id)
            assert self._check_rep()
            return result


class AtomicCounter:
    """Counter whose increments are never lost.

    AF(_value) = the number of ``increment`` calls that have completed.
    RI: ``_value`` is an int >= 0.
    """

    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._value = 0
        with self._lock:
            assert self._check_rep()

    def _check_rep(self) -> bool:
        assert isinstance(self._value, int) and self._value >= 0
        return True

    def increment(self) -> int:
        """Atomically add one. Ensures: returns the new value; no lost updates."""
        with self._lock:
            assert self._check_rep()
            self._value += 1
            result = self._value
            assert self._check_rep()
            return result

    @property
    def value(self) -> int:
        """Current count.

        Ensures: equals the number of completed ``increment`` calls.
        """
        with self._lock:
            assert self._check_rep()
            result = self._value
            assert self._check_rep()
            return result
