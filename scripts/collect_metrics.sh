#!/usr/bin/env bash
# Usage: scripts/collect_metrics.sh <repo_root> <ruff_config> <label>
# Measures the SAME file groups on any revision so "before" and "after" are comparable.
set -u
ROOT="$1"; CFG="$2"; LABEL="$3"; cd "$ROOT"
cnt() { ruff check --config "$CFG" "$@" --output-format=concise 2>/dev/null | grep -cE '^[^ ]+:[0-9]+:[0-9]+:'; }
AGENT="medrax/agent medrax/utils"
ENTRY="main.py quickstart.py interface.py"
TOOLS="medrax/tools/classification.py medrax/tools/segmentation.py"
echo "label: $LABEL"
echo "ruff_agent_utils: $(cnt $AGENT)"
echo "ruff_entrypoints(main,quickstart,interface): $(cnt $ENTRY)"
echo "ruff_two_tools(classification,segmentation): $(cnt $TOOLS)"
echo "ruff_total_same_files: $(cnt $AGENT $ENTRY $TOOLS)"
echo "ruff_B006_mutable_defaults: $(ruff check --config "$CFG" $AGENT $ENTRY $TOOLS --select B006 --output-format=concise 2>/dev/null | grep -cE '^[^ ]+:[0-9]+:[0-9]+:')"
echo "mypy_agent_utils: $(mypy medrax/agent medrax/utils --ignore-missing-imports 2>&1 | tail -1)"
n=$(PYTHONPATH=.:dsl python -m pytest tests dsl/tests --ignore=tests/test_ace_medrax.py --collect-only -q -p no:cacheprovider 2>/dev/null | tail -1)
echo "tests_outside_ACE_experiments: ${n:-none}"
