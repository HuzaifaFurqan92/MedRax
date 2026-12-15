"""Verified MedRAX Python launcher and ChestAgentBench CLI flag emitter."""
from __future__ import annotations
from .planner import ExecutionPlan

# Verified against bowang-lab/MedRAX main.py (build_tools) and README.md
TOOL_CLASS_MAP = {
    "classifier": "ChestXRayClassifierTool",
    "segmentation": "ChestXRaySegmentationTool",
    "vqa": "XRayVQATool",  # CheXagent VQA in MedRAX (README.md & main.py)
    "llava_med": "LlavaMedTool",
    "grounding": "XRayPhraseGroundingTool",
    "report_gen": "ChestXRayReportGeneratorTool",
    "synthesis": "ChestXRayGeneratorTool",
    "visualizer": "ImageVisualizerTool",
    "dicom": "DicomProcessorTool",
}


def emit_python(p: ExecutionPlan) -> str:
    """Emit a MedRAX launcher script verified against bowang-lab/MedRAX README.md & main.py.

    Requires: ``p`` is an ExecutionPlan.
    Ensures: valid Python source listing only tools known to TOOL_CLASS_MAP; ``p`` is not modified.
    """
    tool_classes = [TOOL_CLASS_MAP[t] for t in p.tools if t in TOOL_CLASS_MAP]
    tools_repr = ", ".join(f'"{cls}"' for cls in tool_classes)
    q_map = p.quantization()
    lines = [
        '"""Auto-generated MedRAX launcher script by MedScript (run from MedRAX repo root)."""',
        "from main import initialize_agent",
        "",
        f"TOOLS_TO_USE = [{tools_repr}]",
        f"MODEL_DIR = {p.weights!r}",
        "",
        "# Informational settings (not passed to README initialize_agent(); applied in MedRAX main.py / runner):",
        f"INFO_DEVICE = {p.device!r}          # main.py: build_tools(..., device=...)",
        f"INFO_MODEL = {p.model!r}            # main.py: ChatOpenAI(model=..., ...)",
        f"INFO_TEMPERATURE = {p.temperature!r}    # main.py: ChatOpenAI(..., temperature=...)",
        f"INFO_QUANTIZATION = {q_map!r}  # main.py: load_in_8bit=True on LlavaMedTool / XRayPhraseGroundingTool",
        f"INFO_RETRIES = {p.retries!r}        # runner retry policy",
        f"INFO_TIMEOUT_SEC = {p.timeout_sec!r}  # runner request timeout",
        f"INFO_REPORT_PATH = {p.report_path!r}  # MedScript output report target",
        "",
        "def build_agent():",
        "    # Matches bowang-lab/MedRAX README.md initialize_agent signature:",
        "    return initialize_agent(",
        "        'medrax/docs/system_prompts.txt',",
        "        tools_to_use=TOOLS_TO_USE,",
        "        model_dir=MODEL_DIR,",
        "    )",
        "",
        "if __name__ == '__main__':",
        "    agent, tools_dict = build_agent()",
        "    print('Initialized MedRAX agent with', len(tools_dict), 'tools')",
    ]
    return "\n".join(lines) + "\n"


def emit_benchmark_flags(p: ExecutionPlan) -> str:
    """Emit CLI flags for MedRAX quickstart.py (verified against README.md).

    Requires: ``p`` is an ExecutionPlan. Ensures: one line of space-separated flags.
    """
    return (
        f"--model {p.model} --temperature {p.temperature} "
        f"--max-cases {p.cases} --log-prefix {p.log_prefix} --use-urls"
    )
