# Before / after metrics

Reproduce with: `scripts/collect_metrics.sh <repo_root> <repo>/ruff.toml <label>` (the "before" numbers were taken on a git worktree of tag `v0-original`).
Config is pinned in `ruff.toml` (rules E, F, W, I, B, UP, BLE; E501 ignored) so the numbers do not depend on the ruff version.

| Metric (same file groups before/after) | Before (`v0-original`) | After (`develop`) |
|---|---|---|
| ruff: `medrax/agent` + `medrax/utils` | 28 | 7 |
| ruff: `main.py`, `quickstart.py`, `interface.py` | 56 | 55 |
| ruff: `classification.py`, `segmentation.py` | 53 | 53 |
| **ruff total (same files)** | **137** | **115** |
| ruff B006 mutable default arguments | 1 | 0 |
| mypy errors, `medrax/agent` + `medrax/utils` | 24 | 0 |
| Tests outside the ACE experiments | 0 | 189 |
| New modules (domain, concurrency, validation, DSL live engine): ruff + mypy | - | clean |

Coverage of the modules written/refactored in this project (pytest-cov, 189 tests): `agent.py` 99 %, `domain.py` 92 %, `concurrency.py` 97 %,
`validation.py` 100 %, DSL `executor/ledger/telemetry` 100 %, `backends.py` 95 % (see `docs/reports/coverage_after.txt`; includes ANTLR-generated files, so the overall 92 % is not a quality claim).

Honest reading of the table: the lint drop is concentrated in the files that were actually refactored. `main.py`, `quickstart.py`, `interface.py`
and the tools were reviewed but only partly changed, because they cannot be exercised without torch/GPU weights, and refactoring code that cannot be run
would not be behaviour-preserving evidence.

**Benchmark accuracy before/after is not included**: no ChestAgentBench run was performed while preparing this code (see `07_REPRODUCTION_GUIDE.md`).
