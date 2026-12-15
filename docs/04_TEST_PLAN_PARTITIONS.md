# Test plan: equivalence partitions and boundary values (Week 2)

Rule used: one test (or one `parametrize` row) per partition, plus the **boundaries** between partitions.
All tests run in about 1.5 s with no GPU, weights, network or API key (fakes in `tests/fakes.py`).

| Unit under test | Input dimension | Partitions | Boundary values tested | File |
|---|---|---|---|---|
| `ToolFinding` | `call_id` | non-blank / `""` / whitespace / `None` / non-str | `"   "` | `tests/test_domain.py` |
| | `tool_name` | non-blank / blank | `"\t"` | |
| | `args` | empty / flat / nested (list in dict) / non-Mapping | nested mutation, caller-dict mutation after construction | |
| | `status` | each enum value / string coercible / invalid string | | |
| `ReasoningStep` + recursion | tree shape | leaf with no findings / chain / branching | depth 1, 2, 3, **200**; empty step | |
| | children/findings container | tuple / list (copied) / wrong element type | list mutated after construction | |
| `trace_from_dict` | input | valid round trip / `{}` / blank label / bad child / non-mapping / `None` | | |
| `AnalysisSession` | constructor args | valid / blank / `None` | `"  "` | |
| | `add_step` | fresh ids / duplicate `call_id` / wrong type | state unchanged after a rejected add | |
| | queries | empty session / populated / unknown tool | `depth()==0` for empty | |
| `validate_image_path` | path | existing png/jpg/jpeg (any case) / missing / wrong extension / directory named `x.png` / blank / non-str | uppercase `.PNG` | `tests/test_validation.py` |
| `validate_bbox` | box vs image | inside / touching edges / empty (`x0==x1`) / inverted / outside / NaN, inf / wrong arity / non-number | `(0,0,w,h)`, `(0,0,1,1)`, `(5,0,5,5)` | |
| `validate_probabilities` | scores | all in [0,1] / `<0` / `>1` / NaN / non-number / empty | `0.0`, `1.0`, `-0.0001`, `1.0001` | |
| `run_tool_calls` | call list | empty / 1 / many; unique / duplicate ids | `max_workers` in {None, 0, -1} | `tests/test_concurrency.py` |
| | tool outcome | ok / raises / unknown name | | |
| | scheduling | sequential vs parallel (barrier proves overlap; control proves the barrier would time out sequentially) | result order when the first call finishes last | |
| `Agent` | model script | no tools / one call / two calls in a turn / failing tool / unknown tool | empty history | `tests/test_agent_behaviour.py`, `test_agent_bugs.py` |
| | logging | on (schema pinned) / off (no directory) | two writes in the same second | |
| `RunLedger` | results | none / all correct / all wrong / mixed / ungraded / erroring | empty ledger returns `None` not `0.0` | `dsl/tests/test_dsl_live.py` |
| `run_live` | stream | empty / filtered by category / duplicate ids / more than `cases` / exactly `cases` / `cases 0` | limit = stream length, limit > stream, limit = 0 | |
| | backend | ok / transient failure then ok / always failing / non-str / slow (timeout) / `BaseException` | `retries` = 0, 1, 2 | |
| | workers | 1 / many / 0 | `workers=0` rejected | |
| `conditions_hold` | conjunction | size 0, 1, 2 x {vram, ram} x 5 operators x resource known/unknown | empty conjunction; unknown at either position; 500-deep | `dsl/tests/test_dsl_conditions.py` |
| `extract_choice` | reply text | "answer is X" / "Answer: (c)" / last-line letter / article "A ..." / empty / out-of-range letter | multiple "answer is" (last wins) | `test_dsl_live.py` |

Black-box vs white-box: partitions above are black-box (derived from the specs). White-box additions:
`_check_rep` corruption tests, `AtomicCounter`/`RunLedger` thread-stress tests, rep-exposure tests that inspect `_steps` identity,
and AST tests (`tests/test_static_contracts.py`) that read the source: mutable defaults, contract docstrings, `assert self._check_rep()` on entry/exit.

Test-first evidence: for every bug the `test(BUG-n)` commit precedes the `fix(BUG-n)` commit; the agent refactor was preceded by a
characterisation commit (`01526fe`) whose tests passed on the old code and still pass on the new.
