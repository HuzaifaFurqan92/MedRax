"""Lightweight mock MedRAX router for offline testing and demonstration."""
from __future__ import annotations
from dataclasses import dataclass
from .planner import ExecutionPlan

TOOL_KEYWORDS = {
    "classifier": ("classify", "effusion", "pneumonia", "cardiomegaly", "nodule", "pathology", "edema"),
    "segmentation": ("segment", "effusion", "lung", "heart", "mask", "boundary", "size"),
    "grounding": ("where", "locate", "box", "region", "ground"),
    "vqa": ("what", "explain", "describe", "why", "chexagent"),
    "llava_med": ("clinical", "diagnosis", "impression"),
    "report_gen": ("report", "findings", "summary"),
    "synthesis": ("generate", "synthetic"),
    "visualizer": ("show", "display", "visualize"),
    "dicom": ("dicom", "dcm", "metadata"),
}


@dataclass(frozen=True)
class RouteStep:
    tool: str
    reason: str


def route(p: ExecutionPlan, query: str) -> list[RouteStep]:
    """Select active tools from ExecutionPlan matching keywords in query.

    Requires: ``query`` is a str. Ensures: a non-empty list; only tools active in ``p`` appear;
        the single step ``(none)`` is returned when nothing matches.
    """
    q_low = query.lower()
    steps: list[RouteStep] = []
    for tool in p.tools:
        kws = TOOL_KEYWORDS.get(tool, ())
        matched = [k for k in kws if k in q_low]
        if matched:
            steps.append(RouteStep(tool=tool, reason=f"matched keywords: {', '.join(matched)}"))
    if not steps:
        steps.append(RouteStep(tool="(none)", reason="no tool matched; falling back to base LLM"))
    return steps
