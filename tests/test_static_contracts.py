"""Static-analysis tests (Week 2): enforce rules over the source tree itself."""
import ast
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CORE = [ROOT / "main.py", ROOT / "interface.py", ROOT / "quickstart.py"] + sorted(
    list((ROOT / "medrax" / "agent").rglob("*.py"))
    + list((ROOT / "medrax" / "tools").rglob("*.py"))
    + list((ROOT / "medrax" / "utils").rglob("*.py"))
)


def _mutable_defaults(path: Path):
    tree = ast.parse(path.read_text())
    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            for d in node.args.defaults + [d for d in node.args.kw_defaults if d is not None]:
                if isinstance(d, (ast.List, ast.Dict, ast.Set)):
                    yield f"{path.name}:{node.lineno} {node.name}()"


def test_bug4_no_mutable_default_arguments_in_core():
    """BUG-4: initialize_agent(openai_kwargs={}) shared one dict across calls."""
    offenders = [o for p in CORE for o in _mutable_defaults(p)]
    assert offenders == []


# ---- Week 4/11 meta-tests: enforce the course rules on the NEW modules themselves ----------
DSL = ROOT / "dsl" / "medscript"
NEW_MODULES = [ROOT / "medrax" / "domain.py", ROOT / "medrax" / "concurrency.py",
               ROOT / "medrax" / "utils" / "validation.py"] + [
    DSL / f"{n}.py" for n in ("planner", "evaluator", "mock_agent", "emitter", "validator", "parser",
                              "telemetry", "ledger", "executor", "backends")]


def _public_defs(tree):
    """Public module-level functions and public methods of public classes (ANTLR visitor
    overrides live in the private class ``_ASTBuilder`` and are excluded on purpose)."""
    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and not node.name.startswith("_"):
            yield node
        elif isinstance(node, ast.ClassDef) and not node.name.startswith("_"):
            for item in node.body:
                if isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef)) and not item.name.startswith("_"):
                    yield item


def test_every_public_function_documents_a_contract():
    """Week 4: each public function/method states Requires and/or Ensures."""
    missing = []
    for path in NEW_MODULES:
        for fn in _public_defs(ast.parse(path.read_text())):
            doc = ast.get_docstring(fn) or ""
            if "Requires" not in doc and "Ensures" not in doc:
                missing.append(f"{path.name}:{fn.lineno} {fn.name}")
    assert missing == []


def _is_check_rep_assert(node):
    return (isinstance(node, ast.Assert) and isinstance(node.test, ast.Call)
            and isinstance(node.test.func, ast.Attribute) and node.test.func.attr == "_check_rep")


def test_adt_public_methods_assert_check_rep_at_start_and_end():
    """Week 11: every public method of an ADT calls ``assert self._check_rep()`` on entry and exit."""
    problems, adts_seen = [], 0
    for path in NEW_MODULES:
        for cls in [n for n in ast.walk(ast.parse(path.read_text())) if isinstance(n, ast.ClassDef)]:
            if not any(isinstance(n, ast.FunctionDef) and n.name == "_check_rep" for n in cls.body):
                continue
            adts_seen += 1
            for fn in cls.body:
                if not isinstance(fn, ast.FunctionDef) or fn.name.startswith("_") and not fn.name in ("__init__", "__len__"):
                    continue
                if any(isinstance(d, ast.Name) and d.id == "staticmethod" for d in fn.decorator_list):
                    continue
                asserts = [n for n in ast.walk(fn) if _is_check_rep_assert(n)]
                needed = 1 if fn.name == "__init__" else 2  # constructor: rep does not exist on entry
                if len(asserts) < needed:
                    problems.append(f"{cls.name}.{fn.name}: {len(asserts)} _check_rep asserts")
    assert adts_seen >= 3 and problems == []


def test_tools_validate_their_input_path_inside_the_try_block():
    """Boundary rule: tool _run() validates image_path first, within the error-returning try."""
    for name in ("classification", "segmentation"):
        tree = ast.parse((ROOT / "medrax" / "tools" / f"{name}.py").read_text())
        run = next(n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef) and n.name == "_run")
        try_node = next(n for n in run.body if isinstance(n, ast.Try))
        first = ast.unparse(try_node.body[0])
        assert "validate_image_path" in first, f"{name}: first try-statement is {first!r}"


def test_bug6_arun_never_passes_run_manager_positionally_into_run():
    """BUG-6: XRayPhraseGroundingTool._arun called self._run(image_path, phrase, run_manager);
    _run's 3rd positional parameter is max_new_tokens, so an async call got a callback manager
    where an int was expected. Static check (the tools cannot be imported without torch)."""
    offenders = []
    for path in sorted((ROOT / "medrax" / "tools").glob("*.py")):
        tree = ast.parse(path.read_text())
        for fn in [n for n in ast.walk(tree) if isinstance(n, ast.AsyncFunctionDef) and n.name == "_arun"]:
            for call in [n for n in ast.walk(fn) if isinstance(n, ast.Call)]:
                f = call.func
                if isinstance(f, ast.Attribute) and f.attr == "_run":
                    if any(isinstance(a, ast.Name) and a.id == "run_manager" for a in call.args):
                        offenders.append(f"{path.name}:{call.lineno}")
    assert offenders == []
