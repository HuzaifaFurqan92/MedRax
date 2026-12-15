## What and why
<!-- one paragraph; link the issue / bug id (BUG-n) -->

## Type
- [ ] bugfix (failing test committed first)  - [ ] feature  - [ ] refactor (behaviour unchanged, characterisation tests first)

## Evidence
- [ ] `pytest` green  - [ ] `ruff` + `mypy` green  - [ ] before/after output pasted below

## Reviewer checklist (docs/08_GIT_WORKFLOW_AND_PEER_REVIEW.md)
- [ ] Requires / Ensures / Raises on every new public function
- [ ] Partition + boundary tests; the new test failed before the fix for the right reason
- [ ] No rep exposure; inputs copied; nothing mutable returned
- [ ] ADT: AF + RI documented, `_check_rep()` on entry and exit
- [ ] Shared state: lock named, never held across foreign calls
- [ ] Refactoring and behaviour change in separate commits
- [ ] No secrets committed

## Review comments (reviewer fills in; keep the discussion on this PR as evidence)
