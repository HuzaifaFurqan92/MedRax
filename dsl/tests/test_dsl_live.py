"""Tests for telemetry, RunLedger ADT, the concurrent executor, backends and the `live` CLI."""
import json
import pathlib
import threading

import pytest
from langchain_core.messages import AIMessage

from medscript import Environment, parse, plan
from medscript.__main__ import main
from medscript.backends import MedRAXAgentBackend, ScriptedBackend, build_medrax_backend, extract_choice
from medscript.executor import normalize_answer, run_live
from medscript.ledger import RunLedger
from medscript.telemetry import CaseResult, CaseTelemetry, load_cases_jsonl

ROOT = pathlib.Path(__file__).resolve().parent.parent


# ------------------------------------------------------------------ helpers
def mk_plan(categories=(), cases=0, retries=0, timeout=30):
    lines = ['model "gpt-4o" temperature 0.0;', "use classifier;"]
    if cases:
        lines.append(f"benchmark chestagentbench cases {cases};")
    if categories:
        lines.append(f"categories {', '.join(categories)};")
    lines += [f"retries {retries};", f"timeout {timeout};"]
    return plan(parse("experiment t {\n" + "\n".join(lines) + "\n}"), Environment(None, None))


def case(i, cat="detection", gold="A"):
    return CaseTelemetry(f"c{i}", cat, f"q{i}?", f"img{i}.png", gold)


def deadline(fn, seconds=10):
    """Run fn in a thread; fail (instead of hanging the suite) if it deadlocks."""
    box = {}

    def target():
        try:
            box["value"] = fn()
        except BaseException as exc:  # noqa: BLE001
            box["error"] = exc

    t = threading.Thread(target=target, daemon=True)
    t.start(); t.join(seconds)
    assert not t.is_alive(), "DEADLOCK: run did not finish"
    if "error" in box:
        raise box["error"]
    return box["value"]


class Answers:
    """Backend answering from a dict; counts calls per case (thread-safe enough for tests)."""
    def __init__(self, mapping, fail_first=None):
        self.mapping, self.calls, self.fail_first = mapping, {}, fail_first or {}
        self.lock = threading.Lock()

    def answer(self, c):
        with self.lock:
            n = self.calls[c.case_id] = self.calls.get(c.case_id, 0) + 1
        if n <= self.fail_first.get(c.case_id, 0):
            raise RuntimeError("transient")
        return self.mapping[c.case_id]


# ------------------------------------------------------------------ telemetry
@pytest.mark.parametrize("field", ["case_id", "category", "question", "image_path"])
def test_case_rejects_blank_required_fields(field):
    kw = dict(case_id="c", category="x", question="q", image_path="i.png"); kw[field] = "  "
    with pytest.raises(ValueError):
        CaseTelemetry(**kw)


def test_case_type_checks_and_frozen_metadata():
    with pytest.raises(TypeError):
        CaseTelemetry("c", "x", "q", "i", gold_answer=3)  # type: ignore[arg-type]
    with pytest.raises(TypeError):
        CaseTelemetry("c", "x", "q", "i", metadata=[1])  # type: ignore[arg-type]
    raw = {"k": [1, {"z": 2}]}
    c = CaseTelemetry("c", "x", "q", "i", metadata=raw)
    raw["k"].append(3); raw["k"][1]["z"] = 99
    assert c.metadata["k"][0] == 1 and c.metadata["k"][1]["z"] == 2 and len(c.metadata["k"]) == 2
    with pytest.raises(TypeError):
        c.metadata["new"] = 1  # type: ignore[index]


def test_from_dict_missing_key_and_result_validation():
    with pytest.raises(ValueError):
        CaseTelemetry.from_dict({"case_id": "c"})
    with pytest.raises(ValueError):
        CaseResult("c", "x", "A", True, latency_s=-1)
    with pytest.raises(ValueError):
        CaseResult("c", "x", "A", True, latency_s=0, attempts=0)


def test_load_cases_jsonl_streams_and_reports_line_numbers(tmp_path):
    f = tmp_path / "c.jsonl"
    good = json.dumps({"case_id": "1", "category": "x", "question": "q", "image_path": "i"})
    f.write_text(good + "\n\n" + good.replace('"1"', '"2"') + "\n{not json}\n")
    it = load_cases_jsonl(str(f))
    assert next(it).case_id == "1" and next(it).case_id == "2"      # blank line skipped
    with pytest.raises(ValueError, match=r":4:"):
        next(it)


# ------------------------------------------------------------------ ledger ADT
def res(i, cat="a", correct=True, error=None):
    return CaseResult(f"c{i}", cat, "A", correct, 0.1, 1, error)


def test_ledger_empty_boundary():
    L = RunLedger()
    assert L.processed() == 0 and L.overall() is None and L.accuracy("a") is None and L.metrics() == {}


def test_ledger_partitions_all_correct_all_wrong_mixed_ungraded():
    L = RunLedger()
    for i in range(3): L.record(res(i, "allright", True))
    for i in range(3, 5): L.record(res(i, "allwrong", False))
    for i in range(5, 9): L.record(res(i, "mixed", i % 2 == 0))
    L.record(res(9, "ungraded", None))
    assert L.accuracy("allright") == 1.0 and L.accuracy("allwrong") == 0.0
    assert L.accuracy("mixed") == pytest.approx(0.5) and L.accuracy("ungraded") is None
    assert L.overall() == pytest.approx(5 / 9) and L.processed() == 10
    assert "ungraded" not in L.metrics() and L.metrics()["overall"] == pytest.approx(5 / 9)


def test_ledger_errors_count_as_processed_and_wrong():
    L = RunLedger()
    L.record(res(1, "a", True)); L.record(res(2, "a", False, error="boom"))
    assert L.counts()["a"] == {"processed": 2, "graded": 2, "correct": 1, "errors": 1}
    assert L.accuracy("a") == 0.5


def test_ledger_rejects_duplicates_and_bad_types_without_changing_state():
    L = RunLedger(); L.record(res(1))
    with pytest.raises(ValueError):
        L.record(res(1))
    with pytest.raises(TypeError):
        L.record("nope")  # type: ignore[arg-type]
    assert L.processed() == 1


def test_ledger_rep_exposure_metrics_and_counts_are_copies():
    L = RunLedger(); L.record(res(1))
    m = L.metrics(); m["a"] = 0.0; m["hack"] = 1.0
    c = L.counts(); c["a"]["correct"] = 99; c["x"] = {}
    assert L.accuracy("a") == 1.0 and "hack" not in L.metrics() and L.counts()["a"]["correct"] == 1


def test_ledger_check_rep_detects_corruption():
    L = RunLedger(); L.record(res(1))
    L._tally["a"] = (1, 1, 5, 0)          # correct > graded
    with pytest.raises(AssertionError):
        L._check_rep()


def test_ledger_thread_stress_exact_totals():
    L = RunLedger()

    def work(base):
        for i in range(100):
            L.record(res(base * 1000 + i, f"cat{base % 3}", i % 2 == 0))

    ts = [threading.Thread(target=work, args=(b,)) for b in range(8)]
    [t.start() for t in ts]; [t.join() for t in ts]
    assert L.processed() == 800
    assert sum(v["processed"] for v in L.counts().values()) == 800
    assert L.overall() == pytest.approx(0.5)


# ------------------------------------------------------------------ executor
def test_run_live_end_to_end_metrics_and_worker_count_independence():
    cases = [case(i, "detection", "A") for i in range(6)] + [case(10 + i, "diagnosis", "A") for i in range(4)]
    answers = {c.case_id: ("A" if c.case_id not in ("c0", "c10", "c11") else "B") for c in cases}
    reports = {}
    for w in (1, 4):
        ledger, rep = deadline(lambda w=w: run_live(mk_plan(), iter(cases), Answers(answers), workers=w))
        reports[w] = dict(rep.metrics)
        assert ledger.processed() == 10 and rep.submitted == 10 and rep.workers == w
    assert reports[1] == reports[4]
    assert reports[1]["detection"] == pytest.approx(5 / 6) and reports[1]["diagnosis"] == pytest.approx(0.5)


def test_run_live_filters_categories_limits_cases_and_skips_duplicates():
    cases = [case(1, "detection"), case(2, "localization"), case(1, "detection"),
             case(3, "diagnosis"), case(4, "detection"), case(5, "detection")]
    answers = {c.case_id: "A" for c in cases}
    _, rep = deadline(lambda: run_live(mk_plan(("detection", "diagnosis"), cases=3), iter(cases),
                                       Answers(answers), workers=2))
    assert (rep.submitted, rep.skipped_category, rep.skipped_duplicate) == (3, 1, 1)


def test_cases_limit_boundary_exact_and_larger_than_stream():
    cases = [case(i) for i in range(3)]
    ans = Answers({c.case_id: "A" for c in cases})
    assert deadline(lambda: run_live(mk_plan(cases=3), iter(cases), ans))[1].submitted == 3
    assert deadline(lambda: run_live(mk_plan(cases=99), iter(cases), ans))[1].submitted == 3
    assert deadline(lambda: run_live(mk_plan(cases=0), iter(cases), ans))[1].submitted == 3   # 0 = no limit


def test_empty_stream_and_bad_worker_count():
    ledger, rep = deadline(lambda: run_live(mk_plan(), iter([]), Answers({}), workers=3))
    assert ledger.processed() == 0 and rep.metrics == {}
    with pytest.raises(ValueError):
        run_live(mk_plan(), iter([]), Answers({}), workers=0)


def test_retry_policy_transient_failure_then_success():
    c = case(1)
    be = Answers({"c1": "A"}, fail_first={"c1": 2})
    ledger, _ = deadline(lambda: run_live(mk_plan(retries=2), iter([c]), be))
    assert be.calls["c1"] == 3 and ledger.accuracy("detection") == 1.0 and ledger.counts()["detection"]["errors"] == 0


def test_retry_exhaustion_records_error_and_counts_wrong():
    c = case(1)
    be = Answers({"c1": "A"}, fail_first={"c1": 99})
    ledger, _ = deadline(lambda: run_live(mk_plan(retries=1), iter([c]), be))
    assert be.calls["c1"] == 2
    assert ledger.counts()["detection"] == {"processed": 1, "graded": 1, "correct": 0, "errors": 1}


def test_timeout_is_enforced_post_hoc_with_injected_clock():
    t = [0.0]

    def clock():
        t[0] += 5.0
        return t[0]

    ledger, _ = run_live(mk_plan(retries=0, timeout=1), iter([case(1)]), Answers({"c1": "A"}), clock=clock)
    assert ledger.counts()["detection"]["errors"] == 1 and ledger.accuracy("detection") == 0.0


def test_non_string_answer_becomes_an_error_not_a_crash():
    class Bad:
        def answer(self, c): return None
    ledger, _ = deadline(lambda: run_live(mk_plan(), iter([case(1), case(2)]), Bad(), workers=2))
    assert ledger.counts()["detection"]["errors"] == 2


def test_ungraded_case_without_gold_answer():
    c = CaseTelemetry("u1", "detection", "q", "i.png")           # gold_answer None
    ledger, _ = run_live(mk_plan(), iter([c]), Answers({"u1": "A"}))
    assert ledger.processed() == 1 and ledger.accuracy("detection") is None


def test_workers_really_run_concurrently():
    barrier = threading.Barrier(2, timeout=3.0)

    class Meet:
        def answer(self, c):
            barrier.wait()          # passes only if two workers are inside answer() at the same time
            return "A"
    ledger, _ = deadline(lambda: run_live(mk_plan(), iter([case(1), case(2)]), Meet(), workers=2))
    assert ledger.counts()["detection"]["errors"] == 0


def test_producer_failure_is_reraised_after_clean_shutdown():
    def stream():
        yield case(1)
        raise RuntimeError("stream broke")
    with pytest.raises(RuntimeError, match="stream broke"):
        deadline(lambda: run_live(mk_plan(), stream(), Answers({"c1": "A"}), workers=3))


def test_worker_dying_with_base_exception_does_not_deadlock_producer():
    class Fatal(BaseException):
        pass

    class Boom:
        def answer(self, c): raise Fatal("worker killed")
    with pytest.raises(Fatal):
        deadline(lambda: run_live(mk_plan(), iter([case(i) for i in range(30)]), Boom(), workers=2))


@pytest.mark.parametrize("raw,norm", [(" b. ", "B"), ("(c)", "C"), ("D", "D"), ("", ""), ("a)", "A")])
def test_normalize_answer_partitions(raw, norm):
    assert normalize_answer(raw) == norm and normalize_answer(norm) == norm   # idempotent


# ------------------------------------------------------------------ backends
@pytest.mark.parametrize("text,expected", [
    ("The answer is B", "B"), ("Answer: (c)", "C"), ("answer is A. wait, the answer is D", "D"),
    ("reasoning...\nE", "E"), ("reasoning...\n(F).", "F"), ("A pleural effusion is visible", None),
    ("", None), ("The answer is G", None)])
def test_extract_choice_partitions(text, expected):
    assert extract_choice(text) == expected


def test_scripted_backend_copies_answers_and_reports_unknown_ids():
    src = {"c1": "A"}
    be = ScriptedBackend(src); src["c1"] = "Z"
    assert be.answer(case(1)) == "A"
    with pytest.raises(LookupError):
        be.answer(case(2))


class FakeAgent:
    def __init__(self, reply="The answer is B"):
        self.calls, self.reply = [], reply
        self.workflow = self

    def invoke(self, payload, config):
        self.calls.append((payload, config))
        return {"messages": [AIMessage(content=self.reply)]}


def test_medrax_backend_message_layout_and_unique_thread_ids(tmp_path):
    img = tmp_path / "x.png"; img.write_bytes(b"\x89PNG")
    agent = FakeAgent()
    be = MedRAXAgentBackend(agent)
    c = CaseTelemetry("k1", "detection", "Is there an effusion?", str(img), "B")
    assert be.answer(c) == "B" and be.answer(c) == "B"
    (p1, cfg1), (_, cfg2) = agent.calls
    msgs = p1["messages"]
    assert msgs[0]["content"] == f"image_path: {img}" and msgs[1]["content"][0]["type"] == "image_url"
    assert msgs[-1]["content"][0]["text"] == "Is there an effusion?"
    assert cfg1["configurable"]["thread_id"] != cfg2["configurable"]["thread_id"]


def test_medrax_backend_handles_block_content_missing_image_and_no_letter():
    agent = FakeAgent()
    agent.invoke = lambda payload, config: {"messages": [AIMessage(content=[{"type": "text", "text": "no letter here"}])]}
    c = CaseTelemetry("k", "x", "q", "does_not_exist.png")
    assert MedRAXAgentBackend(agent).answer(c) == "no letter here"


def test_build_medrax_backend_maps_plan_to_initialize_agent_kwargs():
    seen = {}

    def fake_init(prompt_file, **kw):
        seen.update(kw, prompt_file=prompt_file)
        return FakeAgent(), {}

    p = plan(parse(
        'experiment t { model "gpt-4o" temperature 0.3; device cpu; weights "/w"; use classifier; use vqa; }'),
        Environment(None, None))
    be = build_medrax_backend(p, initialize_agent=fake_init,
                              env={"OPENAI_API_KEY": "k", "OPENAI_BASE_URL": "http://x"})
    assert isinstance(be, MedRAXAgentBackend)
    assert seen["tools_to_use"] == ["ChestXRayClassifierTool", "XRayVQATool"]
    assert (seen["device"], seen["model"], seen["temperature"], seen["model_dir"]) == ("cpu", "gpt-4o", 0.3, "/w")
    assert seen["openai_kwargs"] == {"api_key": "k", "base_url": "http://x"}


# ------------------------------------------------------------------ CLI
LIVE = ["live", str(ROOT / "examples/live_demo.med")]


def test_cli_live_demo_reports_counts_and_fails_the_strict_expectation(capsys):
    code = main(LIVE + ["--cases", str(ROOT / "examples/demo_cases.jsonl"),
                        "--answers", str(ROOT / "examples/demo_answers.json"), "--workers", "3"])
    out = capsys.readouterr().out
    assert code == 3                                      # diagnosis >= 0.90 fails (2/3)
    # independent reference model of the stream rules (filter categories, dedupe, stop at limit)
    allowed, seen, sub, skip_cat, skip_dup = {"detection", "classification", "diagnosis"}, set(), 0, 0, 0
    for row in map(json.loads, (ROOT / "examples/demo_cases.jsonl").read_text().splitlines()):
        if sub >= 12: break
        if row["category"] not in allowed: skip_cat += 1; continue
        if row["case_id"] in seen: skip_dup += 1; continue
        seen.add(row["case_id"]); sub += 1
    assert skip_cat > 0 and skip_dup == 1                  # the demo really exercises both filters
    assert f"submitted={sub}" in out and f"skipped(category)={skip_cat}" in out and f"skipped(duplicate)={skip_dup}" in out
    assert "diagnosis: 2/3 correct" in out and "Expect overall" in out and "Expect diagnosis" in out and "FAIL" in out


def test_cli_live_usage_errors(capsys, tmp_path):
    assert main(LIVE) == 2 and "--cases" in capsys.readouterr().out
    assert main(LIVE + ["--cases", str(ROOT / "examples/demo_cases.jsonl")]) == 2
    assert "--answers" in capsys.readouterr().out
    bad = tmp_path / "bad.jsonl"; bad.write_text("{oops\n")
    ans = tmp_path / "a.json"; ans.write_text("{}")
    assert main(LIVE + ["--cases", str(bad), "--answers", str(ans)]) == 2
    assert "bad.jsonl:1" in capsys.readouterr().out
