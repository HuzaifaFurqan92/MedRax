"""Immutable domain types and the ``AnalysisSession`` abstract data type.

Course mapping: immutability & defensive copying (W6), ADTs with AF / RI /
``_check_rep`` (W10-11), recursive data types and recursion (W7, W12).

Design notes
------------
* ``ToolFinding`` and ``ReasoningStep`` are *values*: frozen dataclasses whose
  mutable inputs (dicts, lists) are deep-copied and then frozen on construction.
  Callers can never reach the internal state through the arguments they passed.
* ``AnalysisSession`` is a mutable *ADT*. Its representation is private, every
  public method asserts the representation invariant on entry and exit
  (``assert self._check_rep()``; active unless Python runs with ``-O``, like
  Java's ``-ea``), and no method returns a reference to internal state.
"""

from __future__ import annotations

import copy
from collections.abc import Mapping
from dataclasses import dataclass, field
from enum import Enum
from types import MappingProxyType
from typing import Any

__all__ = [
    "FindingStatus",
    "ToolFinding",
    "ReasoningStep",
    "AnalysisSession",
    "deep_freeze",
    "deep_thaw",
    "step_depth",
    "count_findings",
    "flatten_findings",
    "trace_to_dict",
    "trace_from_dict",
]


class FindingStatus(str, Enum):
    """Outcome of one tool invocation."""

    OK = "ok"
    ERROR = "error"
    INVALID_TOOL = "invalid_tool"


# --------------------------------------------------------------------------- #
# Recursive freeze / thaw (structural recursion over nested containers)
# --------------------------------------------------------------------------- #
def deep_freeze(obj: Any) -> Any:
    """Return an immutable deep copy of ``obj``.

    Requires: ``obj`` is built from dict, list, tuple, set, frozenset and
        immutable leaves (str, int, float, bool, None, ...); no cycles.
    Ensures: the result shares no mutable state with ``obj``; dicts become
        read-only mappings, lists/tuples become tuples, sets become frozensets;
        ``deep_thaw(deep_freeze(x)) == x`` for JSON-like ``x`` without tuples.
    Termination: each call recurses only into strict sub-objects of ``obj``;
        a finite acyclic container has finite depth, so recursion bottoms out
        at a leaf (the base case).
    """
    if isinstance(obj, Mapping):
        return MappingProxyType({k: deep_freeze(v) for k, v in obj.items()})
    if isinstance(obj, (list, tuple)):
        return tuple(deep_freeze(v) for v in obj)
    if isinstance(obj, (set, frozenset)):
        return frozenset(deep_freeze(v) for v in obj)
    return copy.deepcopy(obj)  # leaf (base case)


def deep_thaw(obj: Any) -> Any:
    """Return a plain mutable deep copy (dict/list) of a frozen structure.

    Requires: ``obj`` is a value produced by ``deep_freeze`` or any JSON-like value.
    Ensures: result is JSON-serialisable when the leaves are, and mutating it
        never affects ``obj``.
    Termination: same structural argument as ``deep_freeze``.
    """
    if isinstance(obj, Mapping):
        return {k: deep_thaw(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [deep_thaw(v) for v in obj]
    if isinstance(obj, (set, frozenset)):
        return sorted((deep_thaw(v) for v in obj), key=repr)
    return copy.deepcopy(obj)


# --------------------------------------------------------------------------- #
# Immutable values
# --------------------------------------------------------------------------- #
@dataclass(frozen=True)
class ToolFinding:
    """The recorded result of one tool call. Strictly immutable.

    Requires: ``call_id`` and ``tool_name`` are non-blank strings; ``args`` is a Mapping.
    Ensures: ``args`` is a deep-frozen copy, so neither the caller's dict nor the
        finding's own ``args`` can be used to change the finding afterwards.
    Raises: ValueError for blank identifiers, TypeError for wrongly typed fields.
    """

    call_id: str
    tool_name: str
    args: Mapping[str, Any] = field(hash=False)
    content: str = ""
    status: FindingStatus = FindingStatus.OK

    def __post_init__(self) -> None:
        if not isinstance(self.call_id, str) or not self.call_id.strip():
            raise ValueError("call_id must be a non-blank string")
        if not isinstance(self.tool_name, str) or not self.tool_name.strip():
            raise ValueError("tool_name must be a non-blank string")
        if not isinstance(self.args, Mapping):
            raise TypeError("args must be a Mapping")
        if not isinstance(self.content, str):
            raise TypeError("content must be a str")
        object.__setattr__(self, "args", deep_freeze(self.args))
        object.__setattr__(self, "status", FindingStatus(self.status))

    def to_dict(self) -> dict[str, Any]:
        """Ensures: a fresh JSON-ready dict; mutating it never affects ``self``."""
        return {
            "call_id": self.call_id,
            "tool_name": self.tool_name,
            "args": deep_thaw(self.args),
            "content": self.content,
            "status": self.status.value,
        }

    @staticmethod
    def from_dict(data: Mapping[str, Any]) -> ToolFinding:
        """Requires: ``data`` has call_id, tool_name (and optionally args/content/status).

        Raises: ValueError if a required key is missing or a value is invalid.
        """
        try:
            return ToolFinding(
                call_id=data["call_id"],
                tool_name=data["tool_name"],
                args=data.get("args", {}),
                content=data.get("content", ""),
                status=FindingStatus(data.get("status", "ok")),
            )
        except KeyError as exc:
            raise ValueError(f"missing key in finding dict: {exc}") from exc


@dataclass(frozen=True)
class ReasoningStep:
    """One node of the agent's reasoning trace: a recursive data type.

    ``ReasoningStep = Step(label, findings, children: ReasoningStep*)``

    Requires: ``label`` non-blank; ``findings`` / ``children`` are iterables of
        ``ToolFinding`` / ``ReasoningStep``.
    Ensures: both collections are stored as tuples (defensive copy), so later
        changes to the caller's lists are invisible. The tree is finite and
        acyclic *by construction*: a child must already exist when its parent is
        built and nothing can be mutated afterwards.
    """

    label: str
    findings: tuple[ToolFinding, ...] = ()
    children: tuple[ReasoningStep, ...] = ()

    def __post_init__(self) -> None:
        if not isinstance(self.label, str) or not self.label.strip():
            raise ValueError("label must be a non-blank string")
        findings = tuple(self.findings)
        children = tuple(self.children)
        if not all(isinstance(f, ToolFinding) for f in findings):
            raise TypeError("findings must all be ToolFinding")
        if not all(isinstance(c, ReasoningStep) for c in children):
            raise TypeError("children must all be ReasoningStep")
        object.__setattr__(self, "findings", findings)
        object.__setattr__(self, "children", children)


# --------------------------------------------------------------------------- #
# Recursion over the trace tree
# --------------------------------------------------------------------------- #
def step_depth(step: ReasoningStep) -> int:
    """Number of levels in the tree rooted at ``step`` (a leaf has depth 1).

    Ensures: result >= 1.
    Termination: recursion is on ``step.children``, strictly smaller subtrees of a
        finite acyclic tree; the base case is a step without children.
    """
    if not step.children:
        return 1
    return 1 + max(step_depth(c) for c in step.children)


def count_findings(step: ReasoningStep) -> int:
    """Total findings in the subtree.

    Ensures: result >= 0 and equals ``len(flatten_findings(step))``.
    Termination: as ``step_depth`` (base case: a step with no children).
    """
    return len(step.findings) + sum(count_findings(c) for c in step.children)


def flatten_findings(step: ReasoningStep) -> tuple[ToolFinding, ...]:
    """Pre-order flattening of all findings (own findings first, then children left-to-right).

    Ensures: ``len(result) == count_findings(step)``.
    """
    out: list[ToolFinding] = list(step.findings)
    for child in step.children:
        out.extend(flatten_findings(child))
    return tuple(out)


def trace_to_dict(step: ReasoningStep) -> dict[str, Any]:
    """JSON-ready nested dict for the subtree. Ensures ``trace_from_dict`` inverts it."""
    return {
        "label": step.label,
        "findings": [f.to_dict() for f in step.findings],
        "children": [trace_to_dict(c) for c in step.children],
    }


def trace_from_dict(data: Mapping[str, Any]) -> ReasoningStep:
    """Parse the output of ``trace_to_dict``.

    Requires: ``data`` is a Mapping with a "label" key.
    Raises: ValueError on malformed input (never a bare KeyError/TypeError).
    Termination: recursion follows the finite nesting depth of ``data``.
    """
    if not isinstance(data, Mapping) or "label" not in data:
        raise ValueError("trace node must be a mapping with a 'label'")
    try:
        return ReasoningStep(
            label=data["label"],
            findings=tuple(ToolFinding.from_dict(f) for f in data.get("findings", [])),
            children=tuple(trace_from_dict(c) for c in data.get("children", [])),
        )
    except TypeError as exc:
        raise ValueError(f"malformed trace node: {exc}") from exc


# --------------------------------------------------------------------------- #
# ADT
# --------------------------------------------------------------------------- #
class AnalysisSession:
    """A chest X-ray question and the reasoning the agent produced for it.

    Abstraction function:
        AF(question, image_path, _steps) = the analysis of the image stored at
        ``image_path`` that answers ``question``, whose ordered reasoning is the
        sequence ``_steps[0], _steps[1], ...`` (each a tree of tool findings).

    Representation invariant:
        * ``_question`` and ``_image_path`` are non-blank ``str``
        * ``_steps`` is a ``list`` of ``ReasoningStep``
        * no two findings anywhere in ``_steps`` share a ``call_id``

    Rep-exposure safety: ``str`` and ``ReasoningStep`` are immutable, ``steps()``
        returns a new tuple, and ``to_dict()`` returns a fresh deep copy, so no
        internal mutable object is ever handed out or stored from a caller.
    """

    def __init__(self, question: str, image_path: str) -> None:
        """Requires: both arguments are non-blank strings. Raises ValueError otherwise.

        Ensures: a session with no steps.
        """
        if not isinstance(question, str) or not question.strip():
            raise ValueError("question must be a non-blank string")
        if not isinstance(image_path, str) or not image_path.strip():
            raise ValueError("image_path must be a non-blank string")
        self._question: str = question
        self._image_path: str = image_path
        self._steps: list[ReasoningStep] = []
        assert self._check_rep()

    def _check_rep(self) -> bool:
        """Validate the representation invariant (see class docstring)."""
        assert isinstance(self._question, str) and self._question.strip()
        assert isinstance(self._image_path, str) and self._image_path.strip()
        assert isinstance(self._steps, list)
        assert all(isinstance(s, ReasoningStep) for s in self._steps)
        ids = [f.call_id for s in self._steps for f in flatten_findings(s)]
        assert len(ids) == len(set(ids)), "duplicate call_id in session"
        return True

    @property
    def question(self) -> str:
        """The question asked. Ensures: immutable ``str`` (no rep exposure)."""
        assert self._check_rep()
        value = self._question
        assert self._check_rep()
        return value

    @property
    def image_path(self) -> str:
        """The image analysed. Ensures: immutable ``str`` (no rep exposure)."""
        assert self._check_rep()
        value = self._image_path
        assert self._check_rep()
        return value

    def add_step(self, step: ReasoningStep) -> None:
        """Append ``step`` to the session.

        Requires: ``step`` is a ReasoningStep none of whose findings reuses a
            ``call_id`` already in the session.
        Ensures: ``steps()[-1] == step`` and the length grew by one.
        Raises: TypeError if ``step`` is not a ReasoningStep; ValueError on a duplicate call_id.
        """
        assert self._check_rep()
        if not isinstance(step, ReasoningStep):
            raise TypeError("step must be a ReasoningStep")
        existing = {f.call_id for f in self._all_findings()}
        clash = existing & {f.call_id for f in flatten_findings(step)}
        if clash:
            raise ValueError(f"duplicate call_id(s): {sorted(clash)}")
        self._steps.append(step)
        assert self._check_rep()

    def steps(self) -> tuple[ReasoningStep, ...]:
        """Ensures: a new tuple; changing it (impossible) or the session never affects the other."""
        assert self._check_rep()
        result = tuple(self._steps)
        assert self._check_rep()
        return result

    def findings(self) -> tuple[ToolFinding, ...]:
        """All findings in pre-order across steps. Ensures: unique ``call_id`` values."""
        assert self._check_rep()
        result = self._all_findings()
        assert self._check_rep()
        return result

    def findings_for(self, tool_name: str) -> tuple[ToolFinding, ...]:
        """Findings produced by the tool ``tool_name``.

        Ensures: a (possibly empty) tuple, in session order, all with ``tool_name`` equal to the argument.
        """
        assert self._check_rep()
        result = tuple(f for f in self._all_findings() if f.tool_name == tool_name)
        assert self._check_rep()
        return result

    def depth(self) -> int:
        """Depth of the deepest step tree.

        Ensures: 0 for a session with no steps, otherwise >= 1.
        """
        assert self._check_rep()
        result = max((step_depth(s) for s in self._steps), default=0)
        assert self._check_rep()
        return result

    def to_dict(self) -> dict[str, Any]:
        """Ensures: a fresh JSON-ready deep copy; mutating it never affects the session."""
        assert self._check_rep()
        result = {
            "question": self._question,
            "image_path": self._image_path,
            "steps": [trace_to_dict(s) for s in self._steps],
        }
        assert self._check_rep()
        return result

    @staticmethod
    def from_dict(data: Mapping[str, Any]) -> AnalysisSession:
        """Inverse of ``to_dict``.

        Requires: ``data`` has "question" and "image_path" and valid "steps".
        Ensures: ``from_dict(s.to_dict()).to_dict() == s.to_dict()``.
        Raises: ValueError on malformed input.
        """
        try:
            session = AnalysisSession(data["question"], data["image_path"])
            for raw in data.get("steps", []):
                session.add_step(trace_from_dict(raw))
        except KeyError as exc:
            raise ValueError(f"missing key in session dict: {exc}") from exc
        return session

    # -- private helper (no invariant assertion: used *by* _check_rep callers) --
    def _all_findings(self) -> tuple[ToolFinding, ...]:
        return tuple(f for s in self._steps for f in flatten_findings(s))
