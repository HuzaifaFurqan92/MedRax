# Project overview: reproduce, review and refactor MedRAX + MedScript execution engine

**Paper:** MedRAX - Medical Reasoning Agent for Chest X-ray (ICML 2025, arXiv:2502.02673), repo `bowang-lab/MedRAX`.
**Task:** reproduce the paper's results, review the code, refactor it against the software-construction syllabus, and integrate the
MedScript DSL from Assignment 2 as the configuration/execution layer (semester-project brief: telemetry in, DSL rules, invariants, concurrent execution).

## What is in this repository
```
medrax/domain.py            immutable values + AnalysisSession ADT + recursive trace functions
medrax/concurrency.py       ToolCall, run_tool_calls (sequential | parallel), ThreadSafeFindingStore, AtomicCounter
medrax/utils/validation.py  fail-fast input/output contracts for tools
medrax/agent/agent.py       refactored agent (same behaviour by default; opt-in parallel_tools)
medrax/tools/{classification,segmentation,grounding}.py   validation wired in / BUG-6 fix (not runnable without torch)
dsl/                        MedScript (Assignment 2) + telemetry.py, ledger.py, executor.py, backends.py, `live` command
tests/ dsl/tests/           189 tests (150 new)  |  tests/test_ace_medrax.py = upstream tests, untouched
docs/                       01 findings | 02 bug log | 03 UML | 04 test plan | 05 concept map | 06 metrics | 07 reproduction | 08 git/peer review
docs/reports/               raw evidence: ruff/mypy/coverage output, failing-test outputs on v0-original
scripts/                    collect_metrics.sh, replay_as_prs.sh      .github/  CI + PR template
```

## Run it
```bash
pip install pytest pytest-cov ruff mypy langgraph langchain-core pydantic python-dotenv antlr4-python3-runtime==4.13.2
PYTHONPATH=.:dsl pytest tests dsl/tests --ignore=tests/test_ace_medrax.py -q          # 189 passed
cd dsl && PYTHONPATH=..:. python -m medscript live examples/live_demo.med \
      --cases examples/demo_cases.jsonl --answers examples/demo_answers.json --workers 3   # exit code 3 = an expect rule FAILED (intended in the demo)
```

## What was verified, and what was not
| Verified here (offline) | Not done / not verified |
|---|---|
| All 189 tests pass; stable over repeated runs of the concurrency tests | **No ChestAgentBench run, no LLM call, no model weights**: no accuracy numbers exist in this repo |
| Failing-test-first evidence for BUG-1..6 on a clean `v0-original` worktree | `classification.py`, `segmentation.py`, `grounding.py` edits are compiled and statically tested, **not executed** (need torch) |
| ruff/mypy clean on the new and refactored modules (pinned config) | `main.py`, `quickstart.py`, `interface.py`, most tools: reviewed, mostly unchanged |
| Behaviour of the agent loop preserved (characterisation tests written before the refactor) | `MedRAXAgentBackend` / `build_medrax_backend` tested only with fakes; real agent untested; tool thread-safety unknown |
| | The Java-oriented syllabus was translated to Python equivalents; confirm acceptability with the instructor |
| | Peer-reviewed PRs: must be produced by the team (doc 08) |

## Viva notes - decisions you should be able to defend
1. **Immutability is deep.** `frozen=True` only blocks re-assigning an attribute; a `dict` inside stays mutable (that is exactly BUG-5). `deep_freeze` recurses
   (dict -> read-only mapping, list -> tuple, set -> frozenset) so neither the caller's object nor a nested value can alias the internals.
2. **AF / RI / `_check_rep`.** Each ADT documents the abstraction function (what the concrete fields mean) and the rep invariant; `assert self._check_rep()` on entry and exit
   localises a corruption to the call that caused it. Asserts vanish with `python -O` (like Java without `-ea`); real argument validation uses exceptions.
3. **Why a broad `except` exists at two boundaries only** (`invoke_tool_call`, `_process`): a failing tool/case must become data, not kill the run. Everywhere else errors propagate.
4. **Thread-safety argument, not just tests.** `run_tool_calls` shares no mutable state between threads (frozen inputs, a private thawed copy per tool, immutable outputs). The shared structures
   (`RunLedger`, `ThreadSafeFindingStore`, `AtomicCounter`) hold one lock for each whole public method and never call foreign code while holding it -> linearisable, no lock-ordering deadlock.
   `tests/legacy_unsafe.py` shows the lost-update interleaving deterministically (barrier between read and write); the stress tests alone could not *prove* absence of a race.
5. **Deadlock-freedom of `run_live`.** Workers block only on `queue.get`, never exit before their sentinel, and catch every failure per item (even `BaseException`); the producer always sends N sentinels in `finally`. Tested with a dying worker and a failing stream under a deadline helper.
6. **Both models of concurrency**: message passing (producer -> bounded queue -> workers) and shared memory (locked ledger).
7. **Refactoring safely.** Characterisation tests were written and passed on the old code first (`01526fe`), then the agent was rewritten; the new tests also pin the on-disk log schema.
8. **Recursion with termination.** Every recursive function documents its base case and what strictly decreases (subtree, `conds[1:]`, nesting depth). `conditions_hold` was checked against the original loop on a grid of 1000+ inputs.
9. **Limits to admit:** timeouts are post-hoc (threads cannot be pre-empted); the GIL means CPU-bound tools gain nothing from threads (API-bound calls do); real-agent behaviour is unverified; BUG-6 and tool edits are statically tested only.

## 3-minute demo script
1. `pytest` (189 green) -> 2. show `docs/reports/bugs/ALL_before_on_v0-original.txt` (4 failed on the original code) -> 3. `medscript live` demo -> 4. show `git log --graph` -> 5. open `docs/03_UML.md`.
