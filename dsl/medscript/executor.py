"""DSL execution engine: run an ExecutionPlan against a live stream of cases.

Concurrency design (both course models):
    * message passing: one producer thread pushes ``CaseTelemetry`` into a bounded
      ``queue.Queue``; N ``CaseWorker`` threads consume it (back-pressure via ``maxsize``);
    * shared memory: workers record into one ``RunLedger`` guarded by a lock.
Deadlock-freedom argument: workers only ever block on ``queue.get``; a worker never exits
before it receives its sentinel, and *any* failure inside a worker (even a BaseException) is caught per item, so the
queue is always drained and the producer's ``put`` always completes; the producer sends
exactly ``workers`` sentinels in a ``finally`` block, so every worker terminates.
"""
from __future__ import annotations

import queue
import threading
import time
from collections.abc import Callable, Iterable, Mapping
from dataclasses import dataclass
from types import MappingProxyType
from typing import Protocol

from .ledger import RunLedger
from .planner import ExecutionPlan
from .telemetry import CaseResult, CaseTelemetry

__all__ = ["Backend", "LiveRunReport", "run_live", "normalize_answer"]

_STOP = object()


class Backend(Protocol):
    """Anything that can answer one case (a MedRAX agent, a scripted stub, ...)."""

    def answer(self, case: CaseTelemetry) -> str:
        """Requires: ``case`` is a CaseTelemetry. Ensures: returns the predicted answer text; may raise on failure."""
        ...


@dataclass(frozen=True)
class LiveRunReport:
    """Immutable summary of a live run."""

    metrics: Mapping[str, float]
    counts: Mapping[str, Mapping[str, int]]
    submitted: int
    skipped_category: int
    skipped_duplicate: int
    workers: int


def normalize_answer(text: str) -> str:
    """Normalise an answer for comparison: strip, upper-case, drop a trailing '.' or ')'.

    Ensures: idempotent; ``normalize_answer(" b. ") == "B"``.
    """
    return text.strip().upper().rstrip(".)").lstrip("(").strip()


def _process(case: CaseTelemetry, backend: Backend, plan: ExecutionPlan,
             clock: Callable[[], float]) -> CaseResult:
    """Run one case with the plan's retry/timeout policy; never raises for backend problems.

    Ensures: a CaseResult; after ``plan.retries + 1`` failed attempts the result carries the
        last error and, if a gold answer exists, ``correct=False`` (errors count as wrong).
    """
    attempts_allowed = plan.retries + 1
    last_error = "unknown error"
    started = clock()
    for attempt in range(1, attempts_allowed + 1):
        t0 = clock()
        try:
            answer = backend.answer(case)
        except Exception as exc:  # noqa: BLE001 - boundary: a failing case must not kill a worker
            last_error = f"{type(exc).__name__}: {exc}"
            continue
        elapsed = clock() - t0
        if not isinstance(answer, str):
            last_error = f"backend returned {type(answer).__name__}, expected str"
            continue
        if elapsed > plan.timeout_sec:  # post-hoc: Python threads cannot be pre-empted safely
            last_error = f"timeout: {elapsed:.1f}s > {plan.timeout_sec}s"
            continue
        predicted = answer.strip()
        correct = None if case.gold_answer is None else (
            normalize_answer(predicted) == normalize_answer(case.gold_answer))
        return CaseResult(case.case_id, case.category, predicted, correct,
                          clock() - started, attempt, None)
    correct = None if case.gold_answer is None else False
    return CaseResult(case.case_id, case.category, None, correct, clock() - started,
                      attempts_allowed, last_error)


def run_live(
    plan: ExecutionPlan,
    cases: Iterable[CaseTelemetry],
    backend: Backend,
    *,
    workers: int = 1,
    clock: Callable[[], float] = time.monotonic,
) -> tuple[RunLedger, LiveRunReport]:
    """Execute ``plan`` over a stream of cases with ``workers`` concurrent CaseWorkers.

    Requires: ``workers >= 1``; ``backend`` implements ``answer``.
    Ensures: only cases whose category is declared by the plan (all if none declared) are
        run; at most ``plan.cases`` cases are run when ``plan.cases > 0``; duplicate case ids
        are skipped; every submitted case ends up in the ledger exactly once; the call
        returns only after all workers have terminated.
    Raises: ValueError for ``workers < 1``; any exception raised by the ``cases`` iterator
        is re-raised here after the workers have been shut down cleanly.
    """
    if workers < 1:
        raise ValueError("workers must be >= 1")
    ledger = RunLedger()
    jobs: queue.Queue = queue.Queue(maxsize=max(1, workers * 2))
    allowed = set(plan.categories)
    limit = plan.cases if plan.cases > 0 else None
    stats = {"submitted": 0, "skipped_category": 0, "skipped_duplicate": 0}
    failures: list[BaseException] = []
    failures_lock = threading.Lock()

    def producer() -> None:
        seen: set[str] = set()
        try:
            for case in cases:
                if limit is not None and stats["submitted"] >= limit:
                    break
                if allowed and case.category not in allowed:
                    stats["skipped_category"] += 1
                    continue
                if case.case_id in seen:
                    stats["skipped_duplicate"] += 1
                    continue
                seen.add(case.case_id)
                stats["submitted"] += 1
                jobs.put(case)
        except BaseException as exc:  # noqa: BLE001 - re-raised in the caller after shutdown
            with failures_lock:
                failures.append(exc)
        finally:
            for _ in range(workers):
                jobs.put(_STOP)

    def case_worker() -> None:
        while True:
            item = jobs.get()
            if item is _STOP:
                return
            try:
                ledger.record(_process(item, backend, plan, clock))
            except BaseException as exc:  # noqa: BLE001 - keep draining so the producer never blocks
                with failures_lock:
                    failures.append(exc)

    threads = [threading.Thread(target=case_worker, name=f"CaseWorker-{i}") for i in range(workers)]
    prod = threading.Thread(target=producer, name="CaseProducer")
    for t in threads:
        t.start()
    prod.start()
    prod.join()
    for t in threads:
        t.join()
    if failures:
        raise failures[0]

    report = LiveRunReport(
        metrics=MappingProxyType(ledger.metrics()),
        counts=MappingProxyType({k: MappingProxyType(v) for k, v in ledger.counts().items()}),
        submitted=stats["submitted"], skipped_category=stats["skipped_category"],
        skipped_duplicate=stats["skipped_duplicate"], workers=workers,
    )
    return ledger, report
