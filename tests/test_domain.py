"""Partition / boundary / rep-exposure tests for medrax.domain (Weeks 2, 6, 10-11)."""
import dataclasses

import pytest

from medrax.domain import (
    AnalysisSession, FindingStatus, ReasoningStep, ToolFinding, count_findings,
    deep_freeze, deep_thaw, flatten_findings, step_depth, trace_from_dict, trace_to_dict,
)


def finding(cid="c1", name="classifier", **kw):
    return ToolFinding(call_id=cid, tool_name=name, args=kw.pop("args", {}), **kw)


# ---- ToolFinding: input-space partitions -------------------------------------------------
@pytest.mark.parametrize("cid", ["", "   ", None, 5])
def test_finding_rejects_bad_call_id(cid):
    with pytest.raises((ValueError, TypeError)):
        ToolFinding(call_id=cid, tool_name="t", args={})


@pytest.mark.parametrize("name", ["", "\t"])
def test_finding_rejects_blank_tool_name(name):
    with pytest.raises(ValueError):
        ToolFinding(call_id="c", tool_name=name, args={})


def test_finding_rejects_non_mapping_args():
    with pytest.raises(TypeError):
        ToolFinding(call_id="c", tool_name="t", args=[1, 2])  # type: ignore[arg-type]


@pytest.mark.parametrize("status", list(FindingStatus))
def test_finding_accepts_each_status(status):
    assert finding(status=status).status is status


def test_finding_status_string_is_coerced_and_bad_one_rejected():
    assert finding(status="error").status is FindingStatus.ERROR
    with pytest.raises(ValueError):
        finding(status="nonsense")


# ---- immutability & defensive copying ----------------------------------------------------
def test_finding_is_frozen():
    f = finding()
    with pytest.raises(dataclasses.FrozenInstanceError):
        f.content = "x"  # type: ignore[misc]


def test_caller_dict_mutation_does_not_leak_into_finding():
    raw = {"image": "a.png", "opts": {"k": [1, 2]}}
    f = finding(args=raw)
    raw["image"] = "HACKED"
    raw["opts"]["k"].append(3)
    assert f.args["image"] == "a.png" and f.args["opts"]["k"] == (1, 2)


def test_finding_args_and_nested_values_are_read_only():
    f = finding(args={"opts": {"k": [1]}})
    with pytest.raises(TypeError):
        f.args["new"] = 1  # type: ignore[index]
    with pytest.raises(TypeError):
        f.args["opts"]["k2"] = 1  # type: ignore[index]


def test_finding_is_hashable_and_equal_by_value():
    a, b = finding(args={"x": 1}), finding(args={"x": 1})
    assert a == b and hash(a) == hash(b) and len({a, b}) == 1


def test_to_dict_is_a_fresh_copy():
    f = finding(args={"opts": {"k": [1]}})
    d = f.to_dict()
    d["args"]["opts"]["k"].append(99)
    assert f.args["opts"]["k"] == (1,)


def test_deep_freeze_thaw_round_trip():
    data = {"a": [1, {"b": 2}], "c": {"d": []}}
    assert deep_thaw(deep_freeze(data)) == data


# ---- ReasoningStep / recursion: boundary values on depth & size --------------------------
def chain(n):
    node = ReasoningStep("leaf", (finding("id0"),))
    for i in range(1, n):
        node = ReasoningStep(f"n{i}", (finding(f"id{i}"),), (node,))
    return node


@pytest.mark.parametrize("n", [1, 2, 3, 200])
def test_depth_and_count_on_chains(n):
    t = chain(n)
    assert step_depth(t) == n and count_findings(t) == n
    assert len(flatten_findings(t)) == n


def test_leaf_without_findings_base_case():
    s = ReasoningStep("empty")
    assert step_depth(s) == 1 and count_findings(s) == 0 and flatten_findings(s) == ()


def test_preorder_flatten_order():
    a, b, c = finding("a"), finding("b"), finding("c")
    t = ReasoningStep("root", (a,), (ReasoningStep("l", (b,)), ReasoningStep("r", (c,))))
    assert [f.call_id for f in flatten_findings(t)] == ["a", "b", "c"]


def test_step_copies_input_lists():
    fl, ch = [finding("a")], [ReasoningStep("k")]
    s = ReasoningStep("root", fl, ch)  # type: ignore[arg-type]
    fl.append(finding("zzz")); ch.clear()
    assert len(s.findings) == 1 and len(s.children) == 1


def test_step_type_and_label_validation():
    with pytest.raises(ValueError):
        ReasoningStep("  ")
    with pytest.raises(TypeError):
        ReasoningStep("x", findings=("not a finding",))  # type: ignore[arg-type]
    with pytest.raises(TypeError):
        ReasoningStep("x", children=(1,))  # type: ignore[arg-type]


def test_trace_round_trip_and_malformed_input():
    t = chain(4)
    assert trace_from_dict(trace_to_dict(t)) == t
    for bad in ({}, {"label": ""}, {"label": "x", "children": [{"nope": 1}]}, "str", None):
        with pytest.raises(ValueError):
            trace_from_dict(bad)  # type: ignore[arg-type]


# ---- AnalysisSession ADT -----------------------------------------------------------------
def session():
    return AnalysisSession("Is there an effusion?", "cxr.png")


@pytest.mark.parametrize("q,p", [("", "a.png"), ("q", ""), ("  ", "a.png"), ("q", None)])
def test_session_constructor_rejects_blank(q, p):
    with pytest.raises(ValueError):
        AnalysisSession(q, p)  # type: ignore[arg-type]


def test_empty_session_boundary():
    s = session()
    assert s.steps() == () and s.findings() == () and s.depth() == 0


def test_add_step_and_queries():
    s = session()
    s.add_step(ReasoningStep("a", (finding("1", "classifier"),)))
    s.add_step(ReasoningStep("b", (finding("2", "vqa"),), (ReasoningStep("c", (finding("3", "vqa"),)),)))
    assert [f.call_id for f in s.findings()] == ["1", "2", "3"]
    assert [f.call_id for f in s.findings_for("vqa")] == ["2", "3"]
    assert s.findings_for("nothing") == () and s.depth() == 2


def test_duplicate_call_id_rejected_and_state_unchanged():
    s = session()
    s.add_step(ReasoningStep("a", (finding("1"),)))
    with pytest.raises(ValueError):
        s.add_step(ReasoningStep("b", (finding("1"),)))
    assert len(s.steps()) == 1


def test_add_step_rejects_wrong_type():
    with pytest.raises(TypeError):
        session().add_step("nope")  # type: ignore[arg-type]


def test_session_dict_round_trip():
    s = session()
    s.add_step(chain(3))
    assert AnalysisSession.from_dict(s.to_dict()).to_dict() == s.to_dict()
    with pytest.raises(ValueError):
        AnalysisSession.from_dict({"question": "q"})


# ---- rep-exposure audit (white-box) ------------------------------------------------------
def test_steps_returns_tuple_not_internal_list():
    s = session()
    s.add_step(ReasoningStep("a"))
    out = s.steps()
    assert isinstance(out, tuple) and out is not s._steps
    assert not hasattr(out, "append")


def test_to_dict_mutation_cannot_corrupt_session():
    s = session()
    s.add_step(ReasoningStep("a", (finding("1", args={"k": [1]}),)))
    snap = s.to_dict()
    snap["steps"].append({"label": "evil"})
    snap["steps"][0]["findings"][0]["call_id"] = "X"
    assert [f.call_id for f in s.findings()] == ["1"] and len(s.steps()) == 1


def test_stored_step_cannot_be_altered_through_caller_references():
    kids = [ReasoningStep("kid")]
    step = ReasoningStep("root", children=kids)  # type: ignore[arg-type]
    s = session(); s.add_step(step)
    kids.append(ReasoningStep("injected"))
    assert len(s.steps()[0].children) == 1


def test_check_rep_detects_corruption():
    s = session()
    s._steps.append("garbage")  # simulate a bug that breaks the invariant
    with pytest.raises(AssertionError):
        s._check_rep()
