"""Unit tests for MedScript (ANTLR4 parser, AST visitor, validator, planner, emitter, CLI, evaluator)."""
import json
import pathlib
import pytest

from medscript import parse, parse_tree_str, validate, errors, plan, Environment
from medscript.errors import MedScriptSyntaxError
from medscript.emitter import emit_python, emit_benchmark_flags
from medscript.mock_agent import route
from medscript.evaluator import evaluate, load_results
from medscript.__main__ import main as cli_main
from medscript import ast as A

ROOT = pathlib.Path(__file__).resolve().parent.parent
BASE = 'experiment t { model "gpt-4o"; use segmentation; %s }'


def src(body=""):
    return BASE % body


def codes(text):
    return {d.code for d in validate(parse(text))}


# ---------------------------------------------------------------- syntax & ANTLR4
def test_paper_example_parses_with_24_statements():
    exp = parse((ROOT / "examples/cxr_reproduction.med").read_text())
    assert exp.name == "medrax_paper_setup" and len(exp.statements) == 24


def test_parse_tree_str_contains_expected_rules():
    tree_str = parse_tree_str('experiment t { use grounding quantize 8bit; }')
    assert "(useRule use grounding quantize 8bit ;)" in tree_str


def test_missing_semicolon_is_syntax_error():
    with pytest.raises(MedScriptSyntaxError):
        parse('experiment t { model "gpt-4o" use segmentation; }')


def test_unknown_tool_is_syntax_error():
    with pytest.raises(MedScriptSyntaxError):
        parse(src("use teleportation;"))


def test_unterminated_string_is_syntax_error():
    with pytest.raises(MedScriptSyntaxError):
        parse('experiment t { model "gpt-4o; }')


def test_comments_and_whitespace_are_skipped():
    exp = parse('experiment t {\n // hi\n model   "m" ;\n}')
    assert exp.statements == (A.ModelRule(3, "m", None),)


def test_syntax_error_reports_position():
    with pytest.raises(MedScriptSyntaxError) as e:
        parse('experiment t {\n model "m"\n use vqa; }')
    assert e.value.line == 3 and e.value.column >= 1


# ---------------------------------------------------------------- AST
def test_ast_is_immutable():
    exp = parse(src())
    with pytest.raises(Exception):
        exp.name = "other"


def test_use_with_quantize_builds_expected_node():
    exp = parse(src("use llava_med quantize 8bit;"))
    assert A.UseRule(1, "llava_med", "8bit") in exp.statements


def test_when_rule_with_and_builds_two_comparisons():
    exp = parse(src("when vram < 16 and ram <= 32 then skip grounding;"))
    w = [s for s in exp.statements if isinstance(s, A.WhenRule)][0]
    assert [c.op for c in w.conditions] == ["<", "<="] and w.action == A.SkipAction("grounding")


def test_timeout_and_report_ast_nodes():
    exp = parse(src('timeout 90; report "out/r.json";'))
    assert A.TimeoutRule(1, 90) in exp.statements
    assert A.ReportRule(1, "out/r.json") in exp.statements


# ---------------------------------------------------------------- semantics & boundaries
def test_valid_minimal_script_has_no_errors():
    assert not errors(validate(parse(src('device cpu; weights "/w";'))))


def test_missing_model_rejected():
    assert "E001" in codes('experiment t { use vqa; }')


def test_duplicate_model_rejected():
    assert "E002" in codes('experiment t { model "gpt-4o"; model "gpt-4o-mini"; use vqa; }')


def test_non_positive_benchmark_cases_rejected():
    assert "E013" in codes(src("benchmark chestagentbench cases 0;"))


def test_duplicate_benchmark_rejected():
    assert "E014" in codes(src("benchmark chestagentbench cases 5; benchmark other cases 10;"))


def test_when_on_unused_tool_warns():
    d = validate(parse(src("when vram < 16 then skip grounding;")))
    assert any(x.code == "W004" and x.severity == "warning" for x in d)


def test_temperature_boundaries():
    assert "E007" not in codes('experiment t { model "m" temperature 2.0; use vqa; }')
    assert "E007" in codes('experiment t { model "m" temperature 2.1; use vqa; }')


def test_threshold_boundaries():
    assert "E008" not in codes(src("benchmark chestagentbench cases 3; expect overall >= 1.0;"))
    assert "E008" in codes(src("benchmark chestagentbench cases 3; expect overall >= 1.01;"))


def test_use_and_skip_same_tool_rejected():
    assert "E003" in codes(src("skip segmentation;"))


def test_quantize_unsupported_tool_rejected():
    assert "E005" in codes('experiment t { model "m"; use segmentation quantize 4bit; }')


def test_expect_without_benchmark_rejected():
    assert "E009" in codes(src("expect overall >= 0.5;"))


def test_bad_image_extension_rejected():
    assert "E010" in codes(src('ask "Is there a nodule?" on "x.txt";'))


def test_non_positive_timeout_rejected():
    assert "E011" in codes(src("timeout 0;"))


def test_cpu_with_heavy_unquantized_tool_warns():
    d = validate(parse('experiment t { model "m"; device cpu; use grounding; }'))
    assert any(x.code == "W003" and x.severity == "warning" for x in d)


def test_expect_metric_must_be_in_categories():
    t = src("benchmark chestagentbench cases 3; categories detection; expect diagnosis >= 0.5;")
    assert "E018" in codes(t)


# ---------------------------------------------------------------- planning
def test_when_boundary_vram_16_is_not_less_than_16():
    exp = parse(src("use grounding; when vram < 16 then skip grounding;"))
    assert "grounding" in plan(exp, Environment(vram_gb=16)).tools
    assert "grounding" not in plan(exp, Environment(vram_gb=15.9)).tools


def test_when_with_unknown_resource_is_not_applied_and_noted():
    p = plan(parse(src("use grounding; when vram < 16 then skip grounding;")))
    assert "grounding" in p.tools and any("not evaluated" in n for n in p.notes)


def test_when_quantize_action_overrides():
    p = plan(parse(src("use grounding; when ram < 32 then quantize grounding 4bit;")), Environment(ram_gb=16))
    assert p.quantization()["grounding"] == "4bit"


def test_default_retries_is_three_and_timeout_is_120():
    p = plan(parse(src()))
    assert p.retries == 3 and p.timeout_sec == 120


# ---------------------------------------------------------------- verified emission
def test_emitted_python_compiles_and_uses_verified_medrax_api():
    p = plan(parse((ROOT / "examples/cxr_reproduction.med").read_text()), Environment(24, 64))
    code = emit_python(p)
    compile(code, "<generated>", "exec")
    assert "from main import initialize_agent" in code
    assert '"ChestXRayClassifierTool"' in code
    assert '"XRayVQATool"' in code
    assert "CheXagentTool" not in code
    assert "model_dir=MODEL_DIR" in code


def test_benchmark_flags_match_quickstart_readme():
    p = plan(parse((ROOT / "examples/cxr_reproduction.med").read_text()), Environment(24, 64))
    assert emit_benchmark_flags(p) == "--model gpt-4o --temperature 0.2 --max-cases 20 --log-prefix medscript_run --use-urls"


# ---------------------------------------------------------------- mock routing & paper Table 1
def test_routing_only_uses_active_tools():
    p = plan(parse(src()))
    tools = [s.tool for s in route(p, "Is there a pleural effusion? Where is it?")]
    assert tools == ["segmentation"]


def test_routing_with_no_match_falls_back_to_llm():
    assert route(plan(parse(src())), "hello")[0].tool == "(none)"


def test_expect_not_evaluated_without_results():
    p = plan(parse(src("benchmark chestagentbench cases 3; expect overall >= 0.5;")))
    assert evaluate(p, None)[0].status == "NOT EVALUATED"


def test_paper_table1_json_values_are_pinned():
    raw = json.loads((ROOT / "data/paper_table1.json").read_text(encoding="utf-8"))
    assert "_source" in raw and "not measurements" in raw["_source"].lower()
    expected = {
        "detection": 0.641,
        "classification": 0.629,
        "localization": 0.636,
        "comparison": 0.618,
        "relationship": 0.631,
        "diagnosis": 0.625,
        "characterization": 0.640,
        "overall": 0.631,
    }
    for k, v in expected.items():
        assert raw[k] == pytest.approx(v)


def test_cxr_reproduction_expectations_pass_against_paper_table1():
    p = plan(parse((ROOT / "examples/cxr_reproduction.med").read_text()), Environment(24, 64))
    res = load_results(str(ROOT / "data/paper_table1.json"))
    outcomes = evaluate(p, res)
    assert len(outcomes) == 5 and all(o.status == "PASS" for o in outcomes)


def test_fail_demo_fails_against_paper_table1():
    p = plan(parse((ROOT / "examples/fail_demo.med").read_text()), Environment(24, 64))
    res = load_results(str(ROOT / "data/paper_table1.json"))
    outcomes = evaluate(p, res)
    assert len(outcomes) == 1 and outcomes[0].status == "FAIL"


def test_cli_subcommands():
    med = str(ROOT / "examples/cxr_reproduction.med")
    tbl = str(ROOT / "data/paper_table1.json")
    assert cli_main(["check", med]) == 0
    assert cli_main(["plan", med, "--vram", "24", "--ram", "64"]) == 0
    assert cli_main(["plan", med, "--vram", "8", "--ram", "16"]) == 0
    assert cli_main(["emit", med]) == 0
    assert cli_main(["tree", med]) == 0
    assert cli_main(["run", med, tbl, "--vram", "24", "--ram", "64"]) == 0
    assert cli_main(["run", str(ROOT / "examples/fail_demo.med"), tbl]) == 3
