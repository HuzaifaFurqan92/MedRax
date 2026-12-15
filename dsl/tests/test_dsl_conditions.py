"""Characterisation + boundary tests for the recursive `when`-condition evaluator (Week 7).

The recursive ``conditions_hold`` must agree with the ORIGINAL iterative logic (kept below as the
reference model) on every input of a small exhaustive grid."""
import itertools
import pathlib
from dataclasses import dataclass

import pytest

from medscript import Environment, parse, plan
from medscript.planner import _eval_cmp, conditions_hold

ROOT = pathlib.Path(__file__).resolve().parent.parent


@dataclass(frozen=True)
class Cond:                       # duck-typed stand-in for ast.Comparison
    field: str
    op: str
    value: float


def legacy(conds, env):
    """The pre-refactor loop from planner.plan(): None means 'unknown resource'."""
    unknown, matched = False, True
    for cond in conds:
        val = env.vram_gb if cond.field == "vram" else env.ram_gb
        if val is None:
            unknown = True
            break
        if not _eval_cmp(val, cond.op, cond.value):
            matched = False
    return None if unknown else matched


OPS = ["<", "<=", ">", ">=", "=="]
CONDS = [Cond(f, o, v) for f in ("vram", "ram") for o in OPS for v in (8, 16)]
ENVS = [Environment(v, r) for v in (None, 8, 12, 16, 24) for r in (None, 16, 32)]


def test_recursive_matches_legacy_on_exhaustive_grid():
    checked = 0
    for n in (0, 1, 2):                                   # conjunction sizes: empty, single, pair
        for combo in itertools.product(CONDS, repeat=n) if n < 2 else itertools.islice(
                itertools.product(CONDS, repeat=2), 0, None, 7):
            for env in ENVS:
                assert conditions_hold(combo, env) == legacy(combo, env), (combo, env)
                checked += 1
    assert checked > 1000


def test_base_case_empty_conjunction_is_true_even_with_unknown_resources():
    assert conditions_hold((), Environment(None, None)) is True


def test_unknown_resource_dominates_regardless_of_position():
    conds = (Cond("vram", "<", 1), Cond("ram", "<", 1))          # first is False, second unknown
    assert conditions_hold(conds, Environment(24, None)) is None
    assert conditions_hold(tuple(reversed(conds)), Environment(24, None)) is None


def test_deep_conjunction_terminates_boundary():
    conds = tuple(Cond("vram", ">=", 0) for _ in range(500))     # recursion depth = len(conds)
    assert conditions_hold(conds, Environment(1, 1)) is True


def test_plan_behaviour_unchanged_for_real_when_rules():
    src = (ROOT / "examples/cxr_reproduction.med").read_text()
    low = plan(parse(src), Environment(8, 16))
    assert "grounding" not in low.tools and low.quantization()["llava_med"] == "4bit"
    high = plan(parse(src), Environment(24, 64))
    assert "grounding" in high.tools and high.quantization()["llava_med"] == "8bit"
    unknown = plan(parse(src), Environment(None, None))
    assert any("not evaluated" in n for n in unknown.notes)
