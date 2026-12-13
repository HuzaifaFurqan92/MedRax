"""Regression tests for bugs found in MedScript (docs/BUG_LOG.md)."""
import pytest

from medscript import Environment, parse, plan
from medscript.planner import ExecutionPlan
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent


def _plan():
    return plan(parse((ROOT / "examples/cxr_reproduction.med").read_text()), Environment(24, 64))


def test_bug5_execution_plan_quant_map_is_read_only():
    """BUG-5: ExecutionPlan is frozen=True but its quant_map was a plain dict, so
    plan.quant_map['llava_med'] = '4bit' silently changed a 'frozen' plan."""
    p = _plan()
    with pytest.raises(TypeError):
        p.quant_map["llava_med"] = "4bit"  # type: ignore[index]
    assert p.quantization()["llava_med"] == "8bit"


def test_bug5_plan_does_not_alias_the_dict_it_was_built_from():
    src = {"llava_med": "8bit"}
    p = ExecutionPlan(experiment_name="x", model="m", temperature=0.0, device="cpu", weights="w",
                      tools=("llava_med",), quant_map=src, benchmark=None, cases=0, categories=(),
                      expectations=(), asks=(), retries=0, timeout_sec=1, report_path=None,
                      log_prefix="p")
    src["llava_med"] = "4bit"
    assert p.quantization() == {"llava_med": "8bit"}


def test_quantization_returns_a_private_copy():
    p = _plan()
    q = p.quantization(); q["x"] = "y"
    assert "x" not in p.quantization()
