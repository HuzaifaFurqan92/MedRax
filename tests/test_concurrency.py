"""Concurrency tests (Week 15): parallelism is real, order is kept, races are exposed and removed."""
import threading
import time

import pytest

from medrax.concurrency import (
    AtomicCounter, ThreadSafeFindingStore, ToolCall, invoke_tool_call, run_tool_calls,
)
from medrax.domain import FindingStatus, ToolFinding
from fakes import make_tool
from legacy_unsafe import UnsafeCounter


def tools_dict(*pairs):
    return {t.name: t for t in (make_tool(n, f) for n, f in pairs)}


# ---- run_tool_calls: partitions on input ------------------------------------------------
def test_empty_calls_boundary():
    assert run_tool_calls({}, (), parallel=True) == ()


@pytest.mark.parametrize("bad", [0, -1])
def test_max_workers_must_be_positive(bad):
    with pytest.raises(ValueError):
        run_tool_calls({}, (ToolCall("1", "t", {}),), max_workers=bad)


def test_duplicate_call_ids_rejected():
    with pytest.raises(ValueError):
        run_tool_calls({}, (ToolCall("1", "t", {}), ToolCall("1", "u", {})))


def test_unknown_tool_error_tool_and_ok_tool_statuses():
    def boom(x: str = "") -> str:
        raise RuntimeError("bad weights")

    tools = tools_dict(("ok", lambda x="": f"got {x}"), ("boom", boom))
    out = run_tool_calls(tools, [ToolCall("1", "ok", {"x": "a"}), ToolCall("2", "boom", {"x": "b"}),
                                 ToolCall("3", "ghost", {})])
    assert [f.status for f in out] == [FindingStatus.OK, FindingStatus.ERROR, FindingStatus.INVALID_TOOL]
    assert out[0].content == "got a" and "bad weights" in out[1].content
    assert out[2].content == "invalid tool, please retry"


def test_tool_gets_private_copy_of_args():
    seen = {}

    def mutate(d: dict) -> str:
        d["injected"] = True
        seen["args"] = d
        return "x"

    call = ToolCall("1", "mutate", {"d": {"k": 1}})
    f = invoke_tool_call({"mutate": make_tool("mutate", mutate)}, call)
    assert f.status is FindingStatus.OK and "injected" not in call.args["d"]


# ---- real parallelism & ordering --------------------------------------------------------
def test_parallel_mode_really_runs_calls_concurrently():
    barrier = threading.Barrier(2, timeout=2.0)

    def meet(x: str = "") -> str:
        barrier.wait()  # only passes if BOTH calls are running at the same time
        return "met"

    tools = tools_dict(("a", meet), ("b", meet))
    out = run_tool_calls(tools, [ToolCall("1", "a", {}), ToolCall("2", "b", {})], parallel=True)
    assert [f.status for f in out] == [FindingStatus.OK, FindingStatus.OK]


def test_sequential_mode_control_cannot_meet_at_barrier():
    barrier = threading.Barrier(2, timeout=0.2)

    def meet(x: str = "") -> str:
        barrier.wait()
        return "met"

    tools = tools_dict(("a", meet), ("b", meet))
    out = run_tool_calls(tools, [ToolCall("1", "a", {}), ToolCall("2", "b", {})], parallel=False)
    assert out[0].status is FindingStatus.ERROR  # BrokenBarrierError captured as a finding


def test_results_keep_input_order_even_when_finish_order_differs():
    def slow(x: str = "") -> str:
        time.sleep(0.15); return "slow"

    def fast(x: str = "") -> str:
        return "fast"

    tools = tools_dict(("slow", slow), ("fast", fast))
    calls = [ToolCall("1", "slow", {}), ToolCall("2", "fast", {})]
    par = run_tool_calls(tools, calls, parallel=True)
    assert [f.call_id for f in par] == ["1", "2"]
    assert par == run_tool_calls(tools, calls, parallel=False)


# ---- the race: 'before' exposes it, 'after' removes it ----------------------------------
def test_unsafe_counter_loses_an_update_under_a_bad_interleaving():
    """Exposes the race: both threads read 0, both write 1 -> one increment is lost."""
    c = UnsafeCounter()
    barrier = threading.Barrier(2, timeout=2.0)
    ts = [threading.Thread(target=c.increment, kwargs={"after_read": barrier.wait}) for _ in range(2)]
    [t.start() for t in ts]; [t.join() for t in ts]
    assert c.value == 1  # should have been 2: lost update


def test_atomic_counter_has_no_lost_updates_under_stress():
    c = AtomicCounter()
    threads = [threading.Thread(target=lambda: [c.increment() for _ in range(500)]) for _ in range(16)]
    [t.start() for t in threads]; [t.join() for t in threads]
    assert c.value == 8000


def test_store_concurrent_puts_all_land_and_duplicates_rejected():
    store = ThreadSafeFindingStore()
    errors = []

    def worker(base):
        for i in range(100):
            store.put(ToolFinding(f"{base}-{i}", "t", {}))
        try:  # every worker also tries a duplicate of its own first id
            store.put(ToolFinding(f"{base}-0", "t", {}))
        except ValueError as exc:
            errors.append(exc)

    ts = [threading.Thread(target=worker, args=(b,)) for b in range(8)]
    [t.start() for t in ts]; [t.join() for t in ts]
    assert len(store) == 800 and len(errors) == 8
    assert len({f.call_id for f in store.snapshot()}) == 800


def test_store_type_check_and_get():
    store = ThreadSafeFindingStore()
    with pytest.raises(TypeError):
        store.put("x")  # type: ignore[arg-type]
    f = ToolFinding("1", "t", {})
    store.put(f)
    assert store.get("1") == f and store.get("zz") is None
