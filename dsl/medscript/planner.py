"""Hardware-aware execution planner for MedScript."""
from __future__ import annotations
from collections.abc import Mapping
from dataclasses import dataclass, field
from types import MappingProxyType
from . import ast as A


@dataclass(frozen=True)
class Environment:
    vram_gb: float | None = None
    ram_gb: float | None = None


@dataclass(frozen=True)
class ExecutionPlan:
    experiment_name: str
    model: str
    temperature: float
    device: str
    weights: str
    tools: tuple[str, ...]
    quant_map: Mapping[str, str]
    benchmark: str | None
    cases: int
    categories: tuple[str, ...]
    expectations: tuple[A.ExpectRule, ...]
    asks: tuple[A.AskRule, ...]
    retries: int
    timeout_sec: int
    report_path: str | None
    log_prefix: str
    notes: tuple[str, ...] = field(default_factory=tuple)

    def __post_init__(self) -> None:
        """Freeze ``quant_map``: store a read-only copy so the plan is truly immutable (BUG-5)."""
        object.__setattr__(self, "quant_map", MappingProxyType(dict(self.quant_map)))

    def quantization(self) -> dict[str, str]:
        """Return a fresh mutable copy of the quantization map (callers cannot alter the plan)."""
        return dict(self.quant_map)


def _eval_cmp(lhs: float, op: str, rhs: float) -> bool:
    if op == "<": return lhs < rhs
    if op == "<=": return lhs <= rhs
    if op == ">": return lhs > rhs
    if op == ">=": return lhs >= rhs
    if op == "==": return lhs == rhs
    raise ValueError(f"Unknown operator: {op}")


def plan(exp: A.Experiment, env: Environment | None = None) -> ExecutionPlan:
    env = env or Environment()
    model = "chatgpt-4o-latest"
    temperature = 0.7
    device = "cuda"
    weights = "/model-weights"
    tools: list[str] = []
    quant_map: dict[str, str] = {}
    benchmark: str | None = None
    cases = 0
    categories: list[str] = []
    expectations: list[A.ExpectRule] = []
    asks: list[A.AskRule] = []
    retries = 3
    timeout_sec = 120
    report_path: str | None = None
    log_prefix = "medscript_run"
    notes: list[str] = []

    for stmt in exp.statements:
        if isinstance(stmt, A.ModelRule):
            model = stmt.name
            if stmt.temperature is not None:
                temperature = stmt.temperature
        elif isinstance(stmt, A.DeviceRule):
            device = stmt.device
        elif isinstance(stmt, A.WeightsRule):
            weights = stmt.path
        elif isinstance(stmt, A.UseRule):
            if stmt.tool not in tools:
                tools.append(stmt.tool)
            if stmt.quantize is not None:
                quant_map[stmt.tool] = stmt.quantize
        elif isinstance(stmt, A.SkipRule):
            if stmt.tool in tools:
                tools.remove(stmt.tool)
            quant_map.pop(stmt.tool, None)
        elif isinstance(stmt, A.BenchmarkRule):
            benchmark = stmt.dataset
            cases = stmt.cases
        elif isinstance(stmt, A.CategoriesRule):
            categories.extend(stmt.categories)
        elif isinstance(stmt, A.ExpectRule):
            expectations.append(stmt)
        elif isinstance(stmt, A.AskRule):
            asks.append(stmt)
        elif isinstance(stmt, A.RetriesRule):
            retries = stmt.count
        elif isinstance(stmt, A.TimeoutRule):
            timeout_sec = stmt.seconds
        elif isinstance(stmt, A.ReportRule):
            report_path = stmt.path
        elif isinstance(stmt, A.LogPrefixRule):
            log_prefix = stmt.prefix
        elif isinstance(stmt, A.WhenRule):
            unknown = False
            matched = True
            for cond in stmt.conditions:
                val = env.vram_gb if cond.field == "vram" else env.ram_gb
                if val is None:
                    unknown = True
                    break
                if not _eval_cmp(val, cond.op, cond.value):
                    matched = False
            if unknown:
                notes.append(f"Line {stmt.line}: when rule not evaluated (resource unknown).")
            elif matched:
                if isinstance(stmt.action, A.SkipAction):
                    if stmt.action.tool in tools:
                        tools.remove(stmt.action.tool)
                    quant_map.pop(stmt.action.tool, None)
                elif isinstance(stmt.action, A.QuantizeAction):
                    if stmt.action.tool in tools:
                        quant_map[stmt.action.tool] = stmt.action.level

    return ExecutionPlan(
        experiment_name=exp.name,
        model=model,
        temperature=temperature,
        device=device,
        weights=weights,
        tools=tuple(tools),
        quant_map=quant_map,
        benchmark=benchmark,
        cases=cases,
        categories=tuple(categories),
        expectations=tuple(expectations),
        asks=tuple(asks),
        retries=retries,
        timeout_sec=timeout_sec,
        report_path=report_path,
        log_prefix=log_prefix,
        notes=tuple(notes),
    )
