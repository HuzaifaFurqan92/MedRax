# Bug-fix sprint log (reproduce -> localise -> fix -> keep the regression test)

Every bug was first reproduced with a **failing test** on a feature branch (`test(BUG-n)` commit), then fixed
(`fix(BUG-n)` commit). "Before" evidence below was produced by running the new tests against the **untouched**
`v0-original` code (a git worktree), not against a half-fixed tree. Raw outputs: `docs/reports/bugs/`.

| Bug | Symptom | Reproduction (test) | Localisation | Fix | Commits |
|---|---|---|---|---|---|
| **BUG-1** | Second tool-call log written in the same second overwrites the first (`assert 1 == 2`: one file instead of two). | `tests/test_agent_bugs.py::test_bug1_...` with a frozen clock (`tests/fakes.py::FrozenDatetime`) so the race on the 1-second timestamp is deterministic. | `Agent._save_tool_calls`: name built from `%Y%m%d_%H%M%S` only. | `%f` microseconds + `uuid4` suffix. | `1aa21f3` -> `6e4ba0b` |
| **BUG-2** | A tool raising `RuntimeError("weights missing")` propagates out of the LangGraph run (`During task with name 'execute'`). | `test_bug2_failing_tool_does_not_crash_agent_loop` | `Agent.execute_tools`: `invoke()` unguarded. | Errors become a `tool error (...)` message; later centralised in `invoke_tool_call`. | `793c474` -> `4e23c0c` |
| **BUG-3** | `has_tool_calls({"messages": []})` -> `IndexError: list index out of range`. | `test_bug3_has_tool_calls_rejects_empty_history_with_clear_error` | `agent.py:130` indexing before checking. | Precondition check -> `ValueError("state must contain at least one message")`. | `793c474` -> `4e23c0c` |
| **BUG-4** | `initialize_agent(openai_kwargs={})` default dict is shared by every call. | `tests/test_static_contracts.py::test_bug4_...` (AST scan of the core for list/dict/set defaults) -> `main.py:61 initialize_agent()` | AST test names the function; ruff B006 agrees. | `None` default + `dict(openai_kwargs or {})`. | `d66f312` -> `a09fdde` |
| **BUG-5** | `plan.quant_map["llava_med"] = "4bit"` silently changes a `frozen=True` ExecutionPlan (`DID NOT RAISE TypeError`; plan afterwards reports `4bit`). | `dsl/tests/test_dsl_bugs.py` (3 tests) | `ExecutionPlan` field typed `dict`; `frozen` only blocks re-assignment of the attribute. | `__post_init__` stores `MappingProxyType(dict(...))`; `quantization()` returns a copy. | `f194ff4` -> `168be04` |
| **BUG-6** | `XRayPhraseGroundingTool._arun` passes `run_manager` into `_run`'s `max_new_tokens` slot. | `test_bug6_arun_never_passes_run_manager_positionally_into_run` (AST) -> `grounding.py:251` | mypy `arg-type`, confirmed by reading both signatures (`grounding.py:134` vs `:251`). | pass `run_manager=run_manager` by keyword. | `d37a885` -> `f9bae6a` |

**Before (untouched `v0-original`)** - `docs/reports/bugs/ALL_before_on_v0-original.txt`:
`4 failed, 1 passed` (the 1 passing test is the characterisation test of *intended* behaviour: unknown tool name).
**After:** `5 passed`.

A correction worth mentioning in the viva: the first version of the BUG-1 test failed for the *wrong* reason (the
test fixture lacked the undocumented `args` field). Re-running the tests on a clean `v0-original` worktree exposed this,
the fixture was fixed (`836d2e3`) and the evidence regenerated (`c015eb6`). A failing test is only evidence if it fails for the right reason.

Runtime assertions used for localisation: `assert self._check_rep()` in the ADTs (`AnalysisSession`, `ThreadSafeFindingStore`,
`AtomicCounter`, `RunLedger`) turns a corrupted representation into an immediate `AssertionError` at the faulty call
(`test_check_rep_detects_corruption`, `test_ledger_check_rep_detects_corruption`).
