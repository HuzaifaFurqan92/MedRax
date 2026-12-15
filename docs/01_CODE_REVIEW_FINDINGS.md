# Code review findings (MedRAX @ `v0-original`, commit d243cc5)

Method: read `main.py`, `quickstart.py`, `medrax/agent/agent.py`, `medrax/tools/{classification,segmentation,grounding}.py`
and the `__init__` files; ran `ruff` (pinned `ruff.toml`) and `mypy`. Line numbers refer to the **original** code
(`git show v0-original:<file>`). Status: **Fixed** (test + commit), **Documented** (reviewed, deliberately not changed), **Mitigated**.

| ID | Location (orig.) | Finding | Severity | Course concept | Status |
|---|---|---|---|---|---|
| F1 | `agent.py:178-179` | Log file name has 1-second resolution, so two tool rounds in one second overwrite each other; concurrent runs collide. Silent data loss. | High | W8 bug fix, W15 shared resource | **Fixed** BUG-1 (`6e4ba0b`) |
| F2 | `agent.py:152` | `tool.invoke()` has no error handling: one failing tool aborts the whole agent run. | High | W5 fail-fast boundaries, W4 spec | **Fixed** BUG-2 (`4e23c0c`) |
| F3 | `agent.py:130` | `state["messages"][-1]` on an empty history raises an opaque `IndexError`. | Medium | W4 precondition | **Fixed** BUG-3 (`4e23c0c`) |
| F4 | `main.py:70` | `openai_kwargs={}` mutable default argument shared between calls. | Medium | W6 mutability | **Fixed** BUG-4 (`a09fdde`) |
| F5 | `grounding.py:251` | `_arun` calls `self._run(image_path, phrase, run_manager)`; the 3rd positional parameter of `_run` is `max_new_tokens`, so the async path passes a callback manager as an int. Found by mypy (`arg-type`). | High (async path) | W8, W2 static checking | **Fixed** BUG-6 (`f9bae6a`), static test only (tool needs torch) |
| F6 | `agent.py:155-158` | `ToolMessage(..., args=...)` relies on an undocumented extra field; mypy: `"ToolMessage" has no attribute "args"`. Also made `_save_tool_calls` untypeable. | Medium | W2, W6 | **Fixed** (`76c7371`): args kept in `additional_kwargs`; log schema unchanged (characterisation test) |
| F7 | `agent.py:147-164` | `print()` used as logging (no levels, cannot be silenced/redirected). | Low | W5 | **Fixed** (`76c7371`): `logging` |
| F8 | `agent.py` whole | Tool execution, error handling and logging in one method; no parallelism for independent calls. | Medium | W15, DRY | **Fixed**: `medrax/concurrency.py`, opt-in `parallel_tools` |
| F9 | `agent.py` state | Mutable dict shapes (`ToolCallLog`, message payloads) passed around; no value types. | Medium | W6 immutability | **Mitigated**: frozen `ToolFinding`/`ReasoningStep`/`ToolCall` (`medrax/domain.py`) used on the execution path |
| F10 | `classification.py:74,108` | Docstring says `Raises: Exception`, but `_run` catches *every* exception (`:124`) and returns an error pair: spec contradicts code. | Medium | W4 specs | **Fixed** (docstring) (`18fd5b0`); behaviour kept |
| F11 | `classification.py:124`, `segmentation.py:293`, `quickstart.py:38,48,174`, `interface.py:178` | Broad `except Exception` (ruff BLE001). Inside tools it hides bugs behind an error dict. | Medium | W5 | **Documented**: kept in tools (the agent relies on the error-dict contract); the new boundary code uses a *justified* `noqa` |
| F12 | tools `_run` | No input validation: bad path/extension surfaces as a decoder traceback from deep inside skimage/torch. | Medium | W4 preconditions, W5 | **Fixed** for classification + segmentation (`18fd5b0`, `medrax/utils/validation.py`); other tools **Documented** |
| F13 | `classification.py:130`, `segmentation.py:302`, `xray_vqa.py:178`, `llava_med.py:163`, ... | `_arun` just calls the synchronous `_run`, blocking the event loop (fake async). | Low | W15 | **Documented** |
| F14 | `medrax/tools/__init__.py:4` | `from .x import *` for every tool: `ChestXRayInput` is defined in both `classification.py:18` and `report_generation.py:22`; the later import silently shadows the earlier (mypy `assignment`). | Medium | W11 abstraction / naming | **Documented** (rename one schema class) |
| F15 | `main.py:3,11-13` | Wildcard imports (`from typing import *`, `from medrax.* import *`): hidden dependencies, namespace pollution. | Low | W1 design | **Documented** (cannot be exercised without torch) |
| F16 | `main.py:20,35,41,64` | Hard-coded `/model-weights`, `device="cuda"`, `load_in_8bit=True`; a MedScript `quantize` rule therefore cannot be forwarded. | Medium | W1 configurability | **Documented**; MedScript backend notes the limitation |
| F17 | `main.py:57` | Unknown tool name is only printed (`Warning: unknown tool ... skipped`) and silently dropped. | Medium | W4, W5 fail-fast | **Documented**; MedScript's validator catches this statically |
| F18 | `quickstart.py:13-20` | Module-level mutable globals (`logger`, `model_name`, `log_filename`) + `global logger`. | Low | W6 | **Documented** |
| F19 | `segmentation.py:85,98` | `temp_dir: Optional[Path]` defaults, `mkdir(exist_ok=True)` without `parents=True`. | Low | W4 | **Documented** |
| F20 | tests | Only `tests/test_ace_medrax.py` (16 tests, experiments code). **Nothing** tested `medrax/agent` or `medrax/tools`. | High | W3 | **Fixed**: 150 new tests (189 total with the 39 from Assignment 2), all runnable without GPU/API |
| F21 | MedScript (A2) `planner.py` | `ExecutionPlan` is `frozen=True` but `quant_map` is a plain `dict`: a "frozen" plan could be mutated. | High | W6 | **Fixed** BUG-5 (`168be04`) |
| F22 | MedScript (A2) | `run` only used a keyword mock; no ADT/contracts/concurrency. | Medium | W4, W10, W15 | **Fixed**: `telemetry/ledger/executor/backends` |
| F23 | `README.md` vs `experiments/README.md:2` | The main README says ChestAgentBench has **7** categories, `experiments/README.md` says **8**. Documentation inconsistency that matters when reproducing per-category numbers. | Low | W3 review | **Documented** |

Lint/type totals (same file groups, pinned config): see `06_METRICS.md`.
