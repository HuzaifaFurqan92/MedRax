#!/usr/bin/env bash
# Usage: scripts/collect_metrics.sh <repo_root> <ruff_config> <label>
# Measures the SAME file set on any revision so "before" and "after" are comparable.
set -u
ROOT="$1"; CFG="$2"; LABEL="$3"; cd "$ROOT"
SET="medrax/agent medrax/utils main.py quickstart.py interface.py medrax/tools/classification.py medrax/tools/segmentation.py"
echo "label: $LABEL"
echo "ruff_errors: $(ruff check --config "$CFG" $SET --output-format=concise 2>/dev/null | grep -cE '^[^ ]+:[0-9]+:[0-9]+:')"
echo "ruff_B006_mutable_defaults: $(ruff check --config "$CFG" $SET --select B006 --output-format=concise 2>/dev/null | grep -cE '^[^ ]+:[0-9]+:[0-9]+:')"
echo "ruff_BLE001_blind_except: $(ruff check --config "$CFG" $SET --select BLE001 --output-format=concise 2>/dev/null | grep -cE '^[^ ]+:[0-9]+:[0-9]+:')"
echo "mypy_errors_agent_utils: $(mypy medrax/agent medrax/utils --ignore-missing-imports 2>&1 | tail -1)"
echo "tests_collected: $(PYTHONPATH=. python -m pytest tests --ignore=tests/test_ace_medrax.py --collect-only -q -p no:cacheprovider 2>/dev/null | tail -1)"
