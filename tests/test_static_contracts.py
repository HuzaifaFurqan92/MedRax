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
