"""Immutable Abstract Syntax Tree (AST) nodes for MedScript."""
from __future__ import annotations
from dataclasses import dataclass
from typing import Union


@dataclass(frozen=True)
class ModelRule:
    line: int
    name: str
    temperature: float | None = None


@dataclass(frozen=True)
class UseRule:
    line: int
    tool: str
    quantize: str | None = None


@dataclass(frozen=True)
class SkipRule:
    line: int
    tool: str


@dataclass(frozen=True)
class DeviceRule:
    line: int
    device: str


@dataclass(frozen=True)
class WeightsRule:
    line: int
    path: str


@dataclass(frozen=True)
class BenchmarkRule:
    line: int
    dataset: str
    cases: int


@dataclass(frozen=True)
class CategoriesRule:
    line: int
    categories: tuple[str, ...]


@dataclass(frozen=True)
class ExpectRule:
    line: int
    metric: str
    op: str
    threshold: float


@dataclass(frozen=True)
class AskRule:
    line: int
    prompt: str
    image_path: str


@dataclass(frozen=True)
class RetriesRule:
    line: int
    count: int


@dataclass(frozen=True)
class TimeoutRule:
    line: int
    seconds: int


@dataclass(frozen=True)
class ReportRule:
    line: int
    path: str


@dataclass(frozen=True)
class LogPrefixRule:
    line: int
    prefix: str


@dataclass(frozen=True)
class Comparison:
    field: str
    op: str
    value: float


@dataclass(frozen=True)
class SkipAction:
    tool: str


@dataclass(frozen=True)
class QuantizeAction:
    tool: str
    level: str


Action = Union[SkipAction, QuantizeAction]


@dataclass(frozen=True)
class WhenRule:
    line: int
    conditions: tuple[Comparison, ...]
    action: Action


Statement = Union[
    ModelRule, UseRule, SkipRule, DeviceRule, WeightsRule,
    BenchmarkRule, CategoriesRule, ExpectRule, AskRule,
    RetriesRule, TimeoutRule, ReportRule, LogPrefixRule, WhenRule,
]


@dataclass(frozen=True)
class Experiment:
    name: str
    statements: tuple[Statement, ...]
