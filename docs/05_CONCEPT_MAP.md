# Course concept -> where it is implemented -> commits

Python equivalents of the Java-based syllabus: Javadoc -> docstrings with `Requires/Ensures/Raises`; `checkRep()` ->
`_check_rep()` with `assert self._check_rep()`; JUnit -> pytest; immutable class -> `@dataclass(frozen=True)` + `deep_freeze`;
ANTLR (Java target) -> ANTLR4 **Python target** (as accepted in Assignment 2). *Confirm with the instructor that the Python equivalents are acceptable.*

| Week | Concept | Implementation | Commits |
|---|---|---|---|
| 1 | Design, modelling, UML | `docs/03_UML.md` (before/after class + 2 sequence diagrams) | `docs/project-documentation` |
| 2 | Static checking, test-first, partitioning | `ruff.toml`, mypy clean on owned modules, `docs/04_TEST_PLAN_PARTITIONS.md`, `tests/test_validation.py`, `tests/test_domain.py`, AST tests | `41184f3`, `18fd5b0`, `a163b7f` |
| 3 | Unit tests, code review, version control | 189 tests, `docs/01_CODE_REVIEW_FINDINGS.md`, feature/bugfix/refactor branches with `--no-ff` merges, CI, PR template | whole history; `.github/` |
| 4 | Specifications, pre/postconditions | `Requires/Ensures/Raises` on all 55 public functions of new modules; **enforced** by `test_every_public_function_documents_a_contract` | `18fd5b0`, `4661869` |
| 5 | Assertions, avoiding debugging | `assert self._check_rep()`; `validate_*` fail-fast boundaries; wired into classifier + segmentation tools | `18fd5b0` |
| 6 | Mutability, defensive copying | frozen `ToolFinding/ReasoningStep/ToolCall/CaseTelemetry`; `deep_freeze`; BUG-4, BUG-5 | `a163b7f`, `a09fdde`, `168be04` |
| 7 | Recursion | `step_depth`, `count_findings`, `flatten_findings`, `trace_to/from_dict`, `deep_freeze/thaw` (each with a termination argument), `conditions_hold` (DSL) verified against the original loop | `a163b7f`, `4661869` |
| 8 | Reproduce / localise / fix bugs | `docs/02_BUG_LOG.md`, BUG-1..6, failing-test-first commits | `1aa21f3`..`f9bae6a` |
| 9 | Mid-semester break | - | - |
| 10-11 | ADTs, AF, RI, rep exposure | `AnalysisSession`, `ThreadSafeFindingStore`, `AtomicCounter`, `RunLedger`: AF + RI in docstrings, `_check_rep`, rep-exposure tests, corruption tests | `a163b7f`, `ac084cf`, `1e9fb8f` |
| 12 | Recursive data types, regex, grammars | `ReasoningStep` tree; `extract_choice` regex; MedScript grammar `dsl/grammar/MedScript.g4` | `a163b7f`, `1e9fb8f`, A2 |
| 13-14 | Parser generators, AST, parse-tree traversal, error handling | ANTLR4 grammar -> visitor -> immutable AST (`dsl/medscript/parser.py`); `MedScriptSyntaxError`, CLI exit code 2 | `eeb14f7` (imported A2), tests in `dsl/tests/test_medscript.py` |
| 15 | Concurrency, races | `run_tool_calls(parallel=True)`, `run_live` (producer + N `CaseWorker`s + bounded queue + locked `RunLedger`), race exposed in `tests/legacy_unsafe.py` and removed by `AtomicCounter` | `ac084cf`, `76c7371`, `1e9fb8f` |
| 16 | Little languages, code as data, team VC | MedScript -> `ExecutionPlan` -> `run_live` against a backend; `docs/08_GIT_WORKFLOW_AND_PEER_REVIEW.md` | `eeb14f7`, `1e9fb8f` |
| 17 | Revision / presentation | `docs/00_PROJECT_OVERVIEW.md` (viva notes) | - |

## Semester-project rubric -> evidence

| Rubric line (weight) | Evidence |
|---|---|
| Architectural specs & immutability (15%) | contract docstrings + meta-test; frozen types; `deep_freeze`; rep-exposure tests |
| Testing, assertions & bug localisation (10%) | partition suites, runtime assertions, `docs/02_BUG_LOG.md` |
| ADT design & invariants (15%) | 4 ADTs with AF/RI/`_check_rep`; AST test enforces assert-on-entry-and-exit |
| Grammar, parsing & AST (10%) | `dsl/grammar/MedScript.g4`, visitor, error recovery (Assignment 2 work, integrated) |
| Concurrency, Git workflow & teamwork (10%) | `concurrency.py`, `executor.py`, race tests; branches + merges; **peer reviews must be done by the team on GitHub** (see doc 08) |
| Documentation (10%) | this `docs/` folder |
| Demonstration (10%) | `python -m medscript live ...` demo; viva notes in doc 00 |
