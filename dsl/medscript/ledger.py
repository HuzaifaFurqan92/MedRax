"""Thread-safe results ledger (the shared-memory side of the execution engine).

Course mapping: ADT with AF/RI/_check_rep (W10-11), thread safety (W15).
"""
from __future__ import annotations

import threading

from .telemetry import CaseResult

__all__ = ["RunLedger"]

_Tally = tuple[int, int, int, int]  # (processed, graded, correct, errors)


class RunLedger:
    """Accumulates per-category results from many worker threads.

    Abstraction function:
        AF(_tally, _seen) = the multiset of case results recorded so far, summarised per
        category as (processed, graded, correct, errors); ``_seen`` is the set of recorded case ids.
    Representation invariant:
        * for every category: 0 <= correct <= graded <= processed and errors <= processed
        * ``len(_seen) == sum(processed)``
        * category keys are non-blank strings
    Thread safety: one ``threading.Lock`` guards every public method for its whole body;
        ``_check_rep`` runs with the lock held and never takes it. No method returns
        internal state: ``metrics`` / ``counts`` build fresh containers.
    """

    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._tally: dict[str, _Tally] = {}
        self._seen: set[str] = set()
        with self._lock:
            assert self._check_rep()

    def _check_rep(self) -> bool:
        assert isinstance(self._tally, dict) and isinstance(self._seen, set)
        total = 0
        for category, (processed, graded, correct, errors) in self._tally.items():
            assert isinstance(category, str) and category.strip()
            assert 0 <= correct <= graded <= processed, (category, self._tally[category])
            assert 0 <= errors <= processed
            total += processed
        assert len(self._seen) == total
        return True

    def record(self, result: CaseResult) -> None:
        """Add one result.

        Requires: ``result`` is a CaseResult whose case_id has not been recorded.
        Ensures: processed count +1; graded/correct updated iff ``result.correct`` is not None
            (an erroring case with a gold answer must arrive with correct=False).
        Raises: TypeError (wrong type), ValueError (duplicate case_id).
        """
        if not isinstance(result, CaseResult):
            raise TypeError("result must be a CaseResult")
        with self._lock:
            assert self._check_rep()
            if result.case_id in self._seen:
                raise ValueError(f"duplicate case_id: {result.case_id}")
            processed, graded, correct, errors = self._tally.get(result.category, (0, 0, 0, 0))
            processed += 1
            errors += 1 if result.error is not None else 0
            if result.correct is not None:
                graded += 1
                correct += 1 if result.correct else 0
            self._tally[result.category] = (processed, graded, correct, errors)
            self._seen.add(result.case_id)
            assert self._check_rep()

    def processed(self) -> int:
        """Ensures: the number of recorded cases."""
        with self._lock:
            assert self._check_rep()
            result = len(self._seen)
            assert self._check_rep()
            return result

    def accuracy(self, category: str) -> float | None:
        """Ensures: correct/graded for ``category`` in [0, 1], or None if nothing graded there."""
        with self._lock:
            assert self._check_rep()
            _, graded, correct, _ = self._tally.get(category, (0, 0, 0, 0))
            result = correct / graded if graded else None
            assert self._check_rep()
            return result

    def overall(self) -> float | None:
        """Ensures: micro-averaged accuracy over all graded cases, or None if none graded."""
        with self._lock:
            assert self._check_rep()
            graded = sum(t[1] for t in self._tally.values())
            correct = sum(t[2] for t in self._tally.values())
            result = correct / graded if graded else None
            assert self._check_rep()
            return result

    def metrics(self) -> dict[str, float]:
        """Ensures: a fresh dict {category: accuracy, ..., "overall": accuracy} containing only
        categories with graded cases; mutating it never affects the ledger."""
        with self._lock:
            assert self._check_rep()
            out = {c: t[2] / t[1] for c, t in self._tally.items() if t[1]}
            graded = sum(t[1] for t in self._tally.values())
            if graded:
                out["overall"] = sum(t[2] for t in self._tally.values()) / graded
            assert self._check_rep()
            return out

    def counts(self) -> dict[str, dict[str, int]]:
        """Ensures: a fresh nested dict {category: {processed, graded, correct, errors}}."""
        with self._lock:
            assert self._check_rep()
            out = {
                c: {"processed": t[0], "graded": t[1], "correct": t[2], "errors": t[3]}
                for c, t in self._tally.items()
            }
            assert self._check_rep()
            return out
