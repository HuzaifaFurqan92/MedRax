"""Semantic validator for MedScript ASTs."""
from __future__ import annotations
import pathlib
from . import ast as A
from .errors import Diagnostic

QUANTIZABLE_TOOLS = frozenset({"llava_med", "grounding"})
HEAVY_TOOLS = frozenset({"llava_med", "grounding", "synthesis"})
VALID_IMAGE_EXTS = frozenset({".png", ".jpg", ".jpeg", ".dcm", ".dicom"})


def validate(exp: A.Experiment) -> list[Diagnostic]:
    """Validate semantic rules and return a list of Diagnostics.

    Requires: ``exp`` is a parsed Experiment.
    Ensures: every diagnostic has a stable code, severity ("error"/"warning") and source line;
        the experiment is valid for planning iff ``errors(result)`` is empty. ``exp`` is not modified.
    """
    diags: list[Diagnostic] = []

    models = [s for s in exp.statements if isinstance(s, A.ModelRule)]
    uses = [s for s in exp.statements if isinstance(s, A.UseRule)]
    skips = [s for s in exp.statements if isinstance(s, A.SkipRule)]
    devices = [s for s in exp.statements if isinstance(s, A.DeviceRule)]
    benchmarks = [s for s in exp.statements if isinstance(s, A.BenchmarkRule)]
    cats_rules = [s for s in exp.statements if isinstance(s, A.CategoriesRule)]
    expects = [s for s in exp.statements if isinstance(s, A.ExpectRule)]
    asks = [s for s in exp.statements if isinstance(s, A.AskRule)]
    timeouts = [s for s in exp.statements if isinstance(s, A.TimeoutRule)]
    reports = [s for s in exp.statements if isinstance(s, A.ReportRule)]

    if not models:
        diags.append(Diagnostic("E001", "error", "Missing required 'model' rule.", 1))
    elif len(models) > 1:
        diags.append(Diagnostic("E002", "error", "Duplicate 'model' rule; specify only one backbone model.", models[1].line))

    for m in models:
        if m.temperature is not None and not (0.0 <= m.temperature <= 2.0):
            diags.append(Diagnostic("E007", "error", f"Temperature {m.temperature} out of range [0.0, 2.0].", m.line))

    used_tools = {u.tool: u for u in uses}
    for sk in skips:
        if sk.tool in used_tools:
            diags.append(Diagnostic("E003", "error", f"Tool '{sk.tool}' cannot be both used and skipped.", sk.line))

    for u in uses:
        if u.quantize is not None and u.tool not in QUANTIZABLE_TOOLS:
            diags.append(Diagnostic("E005", "error", f"Tool '{u.tool}' does not support quantization.", u.line))

    if len(benchmarks) > 1:
        diags.append(Diagnostic("E014", "error", "Duplicate 'benchmark' rule; specify only one benchmark.", benchmarks[1].line))

    for b in benchmarks:
        if b.cases <= 0:
            diags.append(Diagnostic("E013", "error", f"Benchmark cases ({b.cases}) must be > 0.", b.line))

    if expects and not benchmarks:
        diags.append(Diagnostic("E009", "error", "'expect' requires a 'benchmark' rule.", expects[0].line))

    whens = [s for s in exp.statements if isinstance(s, A.WhenRule)]
    for w in whens:
        if w.action.tool not in used_tools:
            diags.append(Diagnostic("W004", "warning", f"'when' rule targets unused tool '{w.action.tool}'.", w.line))

    active_cats: set[str] | None = None
    if cats_rules:
        active_cats = set()
        for c in cats_rules:
            active_cats.update(c.categories)

    for ex in expects:
        if not (0.0 <= ex.threshold <= 1.0):
            diags.append(Diagnostic("E008", "error", f"Threshold {ex.threshold} out of range [0.0, 1.0].", ex.line))
        if active_cats is not None and ex.metric != "overall" and ex.metric not in active_cats:
            diags.append(Diagnostic("E018", "error", f"Expected metric '{ex.metric}' is not in declared categories.", ex.line))

    for ak in asks:
        ext = pathlib.Path(ak.image_path).suffix.lower()
        if ext not in VALID_IMAGE_EXTS:
            diags.append(Diagnostic("E010", "error", f"Unsupported image extension {ext!r} for {ak.image_path!r}.", ak.line))

    for t in timeouts:
        if t.seconds <= 0:
            diags.append(Diagnostic("E011", "error", f"Timeout {t.seconds}s must be positive.", t.line))

    for rp in reports:
        if not rp.path.strip():
            diags.append(Diagnostic("E012", "error", "Report output path cannot be empty.", rp.line))

    device = devices[-1].device if devices else "cuda"
    if device == "cpu":
        for u in uses:
            if u.tool in HEAVY_TOOLS and u.quantize is None:
                diags.append(Diagnostic("W003", "warning", f"Heavy tool '{u.tool}' on CPU without quantization may be slow.", u.line))

    return diags


def errors(diags: list[Diagnostic]) -> list[Diagnostic]:
    """Filter diagnostics.

    Ensures: the sub-list (order preserved) of diagnostics whose severity is "error".
    """
    return [d for d in diags if d.severity == "error"]
