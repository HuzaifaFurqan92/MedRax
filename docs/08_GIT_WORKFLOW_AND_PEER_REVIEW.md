# Git workflow and peer review

## Branching used in this repository
`main` is the untouched upstream; tag **`v0-original`** marks the baseline for all before/after comparisons. All work lands on `develop` via `--no-ff` merges.

| Prefix | Used for | Examples |
|---|---|---|
| `bugfix/*` | test-first bug fixes | `bugfix/log-filename-collision`, `bugfix/agent-robustness`, `bugfix/mutable-default-openai-kwargs`, `bugfix/execution-plan-quant-map-mutable`, `bugfix/grounding-arun-positional-arg` |
| `feature/*` | new behaviour | `feature/domain-adts`, `feature/concurrent-tool-runner`, `feature/input-contracts`, `feature/import-medscript-dsl`, `feature/dsl-live-execution` |
| `refactor/*` | behaviour-preserving changes (a characterisation commit comes first) | `refactor/agent-contracts-and-runner`, `refactor/dsl-recursive-conditions` |
| `chore/*`, `docs/*` | tooling, reports, documentation | `chore/static-typing-and-lint`, `docs/metrics-and-reports` |

Commit rules followed: atomic commits; `test(...)`, `fix(...)`, `feat(...)`, `refactor(...)` prefixes; **never refactor and change behaviour in the same commit**;
`git log --oneline --graph develop` shows the history.

## IMPORTANT: peer reviews are not in this history
The merges above were made locally by one author. **They contain no peer review.** The rubric asks for "merged Pull Requests containing documented peer code reviews",
so the team must produce those themselves. Do not fabricate reviews; use this:

```bash
git remote add origin <your GitHub repo> && git push origin develop v0-original
scripts/replay_as_prs.sh            # dry run: prints what it would create
DRY_RUN=0 scripts/replay_as_prs.sh  # pushes base/<name> and pr/<name> branch pairs
```
For each merge on `develop` the script creates `base/<name>` (the commit before the merge) and `pr/<name>` (the branch tip). On GitHub open a pull request
**pr/<name> -> base/<name>**: the diff is exactly the original change, a teammate can review and comment on it for real, and you keep the PR page as evidence.
(You do not need to merge these PRs; the code is already in `develop`.) Better still: do all *future* changes through real PRs from the start.

## Review checklist (paste into the PR; `.github/PULL_REQUEST_TEMPLATE.md` already has it)
- [ ] Does every new public function state `Requires` / `Ensures` / `Raises`?
- [ ] Is there a test per partition and per boundary? Did the test fail before the fix, for the right reason?
- [ ] Mutable inputs copied on the way in, no internal mutable state returned (rep exposure)?
- [ ] ADT: AF and RI written down, `_check_rep()` asserted on entry and exit of each public method?
- [ ] Shared state: which lock guards it? Is it ever held while calling foreign code?
- [ ] Behaviour change and refactoring in **separate** commits?
- [ ] ruff + mypy + pytest green; no secrets committed (`.env` is git-ignored).

## Replacing the local committer identity
Commits here use the placeholder identity `SC Project Team <team@example.com>`. Before presenting, either rebase with your own identities
(`git rebase -r --exec 'git commit --amend --reset-author --no-edit' v0-original`) or simply continue from here with your own commits.
