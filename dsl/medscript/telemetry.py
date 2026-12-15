"""Immutable telemetry records for the live execution engine (the 'incoming stream').

Course mapping: immutable DTOs + defensive copying (W6), specifications (W4).
"""
from __future__ import annotations

import json
from collections.abc import Iterator, Mapping
from dataclasses import dataclass, field
from typing import Any

from medrax.domain import deep_freeze

__all__ = ["CaseTelemetry", "CaseResult", "load_cases_jsonl"]


def _non_blank(name: str, value: object) -> None:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{name} must be a non-blank string")


@dataclass(frozen=True)
class CaseTelemetry:
    """One benchmark case arriving on the stream. Strictly immutable.

    Requires: case_id, category, question, image_path are non-blank strings;
        gold_answer is None or a string; metadata is a Mapping.
    Ensures: ``metadata`` is a deep-frozen copy (the caller's dict cannot alias it).
    Raises: ValueError / TypeError on violations.
    """

    case_id: str
    category: str
    question: str
    image_path: str
    gold_answer: str | None = None
    metadata: Mapping[str, Any] = field(default_factory=dict, hash=False)

    def __post_init__(self) -> None:
        for name in ("case_id", "category", "question", "image_path"):
            _non_blank(name, getattr(self, name))
        if self.gold_answer is not None and not isinstance(self.gold_answer, str):
            raise TypeError("gold_answer must be a str or None")
        if not isinstance(self.metadata, Mapping):
            raise TypeError("metadata must be a Mapping")
        object.__setattr__(self, "metadata", deep_freeze(self.metadata))

    @staticmethod
    def from_dict(data: Mapping[str, Any]) -> CaseTelemetry:
        """Requires: ``data`` has case_id, category, question, image_path.

        Ensures: a validated case. Raises ValueError if a required key is missing.
        """
        try:
            return CaseTelemetry(
                case_id=data["case_id"], category=data["category"], question=data["question"],
                image_path=data["image_path"], gold_answer=data.get("gold_answer"),
                metadata=data.get("metadata", {}),
            )
        except KeyError as exc:
            raise ValueError(f"missing key {exc} in case record") from exc


@dataclass(frozen=True)
class CaseResult:
    """Outcome of one case. ``correct`` is None when the case has no gold answer.

    Requires: case_id/category non-blank; latency_s >= 0; attempts >= 1.
    """

    case_id: str
    category: str
    predicted: str | None
    correct: bool | None
    latency_s: float
    attempts: int = 1
    error: str | None = None

    def __post_init__(self) -> None:
        _non_blank("case_id", self.case_id)
        _non_blank("category", self.category)
        if self.latency_s < 0:
            raise ValueError("latency_s must be >= 0")
        if self.attempts < 1:
            raise ValueError("attempts must be >= 1")


def load_cases_jsonl(path: str) -> Iterator[CaseTelemetry]:
    """Stream cases from a JSON-lines file, one per non-blank line.

    Requires: ``path`` is readable. Ensures: lazily yields validated cases in file order.
    Raises: ValueError naming the line number for malformed JSON or an invalid record.
    """
    with open(path, encoding="utf-8") as fh:
        for lineno, line in enumerate(fh, start=1):
            if not line.strip():
                continue
            try:
                yield CaseTelemetry.from_dict(json.loads(line))
            except (json.JSONDecodeError, ValueError, TypeError) as exc:
                raise ValueError(f"{path}:{lineno}: {exc}") from exc
