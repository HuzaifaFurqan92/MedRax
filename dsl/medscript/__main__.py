"""CLI entry point: python -m medscript <check|plan|emit|run|tree> <file> [results.json] [--vram N] [--ram N]"""
from __future__ import annotations
import argparse
import sys
import pathlib
from . import parse, parse_tree_str, validate, errors, plan, Environment
from .emitter import emit_python, emit_benchmark_flags
from .evaluator import evaluate, load_results
from .errors import MedScriptSyntaxError
from .mock_agent import route


def _load_and_check(path_str: str):
    src = pathlib.Path(path_str).read_text(encoding="utf-8")
    exp = parse(src)
    diags = validate(exp)
    return src, exp, diags


def _live(p, ns) -> int:
    """Run the plan against a live case stream; print metrics and expectation outcomes."""
    import json

    from .backends import ScriptedBackend, build_medrax_backend
    from .executor import run_live
    from .telemetry import load_cases_jsonl

    if not ns.cases:
        print("[ERROR] 'live' needs --cases <file.jsonl>")
        return 2
    if ns.backend == "scripted":
        if not ns.answers:
            print("[ERROR] scripted backend needs --answers <file.json>")
            return 2
        backend = ScriptedBackend(json.loads(pathlib.Path(ns.answers).read_text(encoding="utf-8")))
        workers = ns.workers or 4
    else:
        backend = build_medrax_backend(p)
        workers = ns.workers or 1  # MedRAX tools load large models: stay serial unless told otherwise
    try:
        _ledger, report = run_live(p, load_cases_jsonl(ns.cases), backend, workers=workers)
    except ValueError as exc:
        print(f"[ERROR] {exc}")
        return 2
    print(f"Live run '{p.experiment_name}': backend={ns.backend}, workers={report.workers}, "
          f"submitted={report.submitted}, skipped(category)={report.skipped_category}, "
          f"skipped(duplicate)={report.skipped_duplicate}")
    for cat, c in sorted(report.counts.items()):
        print(f"  {cat}: {c['correct']}/{c['graded']} correct, {c['errors']} errors")
    failed = False
    for o in evaluate(p, dict(report.metrics)):
        print(f"  Expect {o.metric}: {o.actual} {o.op} {o.threshold} -> {o.status}")
        failed = failed or o.status == "FAIL"
    return 3 if failed else 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="medscript", description="MedScript DSL for MedRAX")
    ap.add_argument("command", choices=["check", "plan", "emit", "run", "tree", "live"])
    ap.add_argument("script", help="Path to .med script")
    ap.add_argument("results", nargs="?", default=None, help="Optional results JSON for 'run'")
    ap.add_argument("--vram", type=float, default=None, help="Available GPU VRAM in GB")
    ap.add_argument("--ram", type=float, default=None, help="Available system RAM in GB")
    ap.add_argument("--cases", default=None, help="[live] JSON-lines file of cases")
    ap.add_argument("--workers", type=int, default=None, help="[live] concurrent CaseWorkers (default 4 scripted, 1 medrax)")
    ap.add_argument("--backend", choices=["scripted", "medrax"], default="scripted", help="[live] answer source")
    ap.add_argument("--answers", default=None, help="[live, scripted] JSON {case_id: answer}")

    try:
        ns = ap.parse_args(argv if argv is not None else sys.argv[1:])
    except SystemExit as e:
        return int(e.code) if isinstance(e.code, int) else 1

    cmd, script_path = ns.command, ns.script
    try:
        src, exp, diags = _load_and_check(script_path)
    except MedScriptSyntaxError as exc:
        print(f"[SYNTAX ERROR] {exc}")
        return 2

    if cmd == "tree":
        print(parse_tree_str(src))
        print(f"AST: Experiment(name={exp.name!r}, statements={len(exp.statements)})")
        return 0

    for d in diags:
        print(f"[{d.severity.upper()}] {d.code} (line {d.line}): {d.message}")

    if cmd == "check":
        if errors(diags):
            return 2
        print(f"OK: {exp.name} ({len(exp.statements)} statements, {len(diags)} warnings)")
        return 0

    if errors(diags):
        return 2

    p = plan(exp, Environment(vram_gb=ns.vram, ram_gb=ns.ram))

    if cmd == "plan":
        print(f"Experiment : {p.experiment_name}")
        print(f"Model/Temp : {p.model} (temperature={p.temperature})")
        print(f"Device/Wts : {p.device} | weights={p.weights}")
        print(f"Tools      : {', '.join(p.tools)}")
        print(f"Quantize   : {p.quantization()}")
        print(f"Benchmark  : {p.benchmark} (cases={p.cases}, retries={p.retries}, timeout={p.timeout_sec}s)")
        print(f"Report/Log : report={p.report_path} | log_prefix={p.log_prefix}")
        for note in p.notes:
            print(f"Note       : {note}")
        return 0

    if cmd == "emit":
        print("# --- Emitted MedRAX Launcher ---")
        print(emit_python(p), end="")
        print("# --- Emitted ChestAgentBench Command ---")
        print(f"python quickstart.py {emit_benchmark_flags(p)}")
        return 0

    if cmd == "live":
        return _live(p, ns)

    # cmd == "run"
    print(f"Running MedScript '{p.experiment_name}' (mock router + expectation evaluator)")
    for ak in p.asks:
        steps = route(p, ak.prompt)
        routed = ", ".join(f"{s.tool} ({s.reason})" for s in steps)
        print(f"  Ask on {ak.image_path!r}: {ak.prompt!r} -> {routed}")
    res = load_results(ns.results) if ns.results else None
    outcomes = evaluate(p, res)
    failed = False
    for o in outcomes:
        print(f"  Expect {o.metric}: {o.actual} {o.op} {o.threshold} -> {o.status}")
        if o.status == "FAIL":
            failed = True
    return 3 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
