"""Benchmark result loader and expectation evaluator."""
from __future__ import annotations
import json
import pathlib
from dataclasses import dataclass
from .planner import ExecutionPlan


@dataclass(frozen=True)
class EvalOutcome:
    metric: str
    op: str
    threshold: float
    actual: float | None
    status: str  # "PASS" | "FAIL" | "NOT EVALUATED"


def load_results(path: str) -> dict[str, float]:
    """Load JSON dictionary of benchmark metric -> score (ignoring _metadata keys).

    Requires: ``path`` names a JSON object whose non-underscore values are numeric.
    Ensures: a plain dict metric -> float. Raises OSError / ValueError for unreadable or malformed files.
    """
    data = json.loads(pathlib.Path(path).read_text(encoding="utf-8"))
    return {str(k): float(v) for k, v in data.items() if not str(k).startswith("_")}


def _check(actual: float, op: str, threshold: float) -> bool:
    if op == ">=": return actual >= threshold
    if op == "<=": return actual <= threshold
    if op == ">": return actual > threshold
    if op == "<": return actual < threshold
    if op == "==": return actual == threshold
    raise ValueError(f"Unknown operator: {op}")


def evaluate(p: ExecutionPlan, results: dict[str, float] | None) -> list[EvalOutcome]:
    """Evaluate all expect rules in ExecutionPlan against benchmark results.

    Requires: ``results`` is None or a mapping metric -> score.
    Ensures: one outcome per expectation, in order: PASS / FAIL, or NOT EVALUATED when the metric is absent.
    """
    outcomes: list[EvalOutcome] = []
    for ex in p.expectations:
        if results is None or ex.metric not in results:
            outcomes.append(EvalOutcome(ex.metric, ex.op, ex.threshold, None, "NOT EVALUATED"))
        else:
            actual = results[ex.metric]
            passed = _check(actual, ex.op, ex.threshold)
            outcomes.append(EvalOutcome(ex.metric, ex.op, ex.threshold, actual, "PASS" if passed else "FAIL"))
    return outcomes

