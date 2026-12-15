# Reproducing the MedRAX results (the part that needs a run)

**Status: not executed.** Everything in docs 01-06 was produced and verified offline (code, tests, static analysis).
No ChestAgentBench run, no model download and no LLM call was made while preparing this repository, so *no accuracy number appears anywhere in it*.
This guide tells you what to run; paste your own numbers into the table at the bottom.

Facts below come from the repo's own README files (`README.md`, `experiments/README.md`, `experiments/ace_medrax/README.md`) and `quickstart.py`.

## 0. What each entry point actually does
| Entry point | What it evaluates | Needs |
|---|---|---|
| `python quickstart.py --model <m> --max-cases N --use-urls` | a **plain multimodal LLM** on ChestAgentBench (no MedRAX tools), i.e. the paper's GPT-4o baseline row | LLM key only |
| `python -m experiments.ace_medrax.run --mode eval --label baseline [--max-samples N --split test]` | the **MedRAX agent** (LLM + tools) on ChestAgentBench, no playbook | LLM key + tool weights (GPU) |
| `experiments/benchmark_medrax.ipynb` | MedRAX on the benchmark, notebook form (not inspected) | as above |
| `python main.py` | Gradio demo of the agent | as above |
| `experiments/{analyze_axes,compare_runs,inspect_logs,validate_logs}.py` | offline analysis of saved logs | nothing |

## 1. Environment (free): Kaggle notebook with GPU (T4) or Colab
```bash
git clone <your fork> && cd MedRAX
pip install -e .            # pins a git commit of transformers; slow, do it first
huggingface-cli download wanglab/chestagentbench --repo-type dataset --local-dir chestagentbench
unzip chestagentbench/figures.zip
```
Record `python --version` and `pip freeze` in your report.

## 2. LLM without paying for GPT-4o
`main.py` reads `OPENAI_BASE_URL`, and the OpenAI SDK normally honours it, so an OpenAI-compatible endpoint can be substituted:
```bash
export OPENAI_API_KEY=<gemini key from Google AI Studio>
export OPENAI_BASE_URL=https://generativelanguage.googleapis.com/v1beta/openai/
```
Use a vision-capable model name from AI Studio for `--model`. *Verify with a 1-case run first*: I did not test this endpoint, and free tiers are rate-limited
(spread 50-100 questions over several days; fix a seed/subset and record it).

## 3. Runs
```bash
python quickstart.py --model <vision-model> --temperature 0.2 --max-cases 20 --log-prefix baseline_llm --use-urls
python -m experiments.ace_medrax.run --mode eval --label medrax_baseline --max-samples 20
python experiments/analyze_axes.py   # see its --help for the log path argument
```
Keep the raw logs. Per-category accuracy comes from `analyze_axes.py` / `inspect_logs.py`.

## 4. Drive it from the DSL
```bash
cd dsl
PYTHONPATH=..:. python -m medscript live examples/cxr_reproduction.med \
    --cases my_cases.jsonl --backend medrax --workers 1 --vram 15 --ram 16
```
`my_cases.jsonl` has one `{"case_id","category","question","image_path","gold_answer"}` object per line (convert from the benchmark JSON; the exact field names
in the dataset were not inspected here, so write a 10-line converter). `--backend medrax` builds the agent through `main.initialize_agent` and answers each case with it.
Keep `--workers 1` for the real agent: the tool models are large and were not verified to be thread-safe. The `expect` rules are then checked against **measured** accuracy.
Limitation: `build_tools` hard-codes 8-bit loading, so a `quantize` rule cannot be forwarded to MedRAX.
`--backend scripted` + `examples/demo_*` only demonstrates the machinery on **synthetic** data.

## 5. Regression check after refactoring (the strongest evidence)
1. Run section 3 on `v0-original` (tag) with a fixed subset -> save logs as *before*.
2. Check out `develop`, run the same subset -> *after*.
3. `python experiments/compare_runs.py ...` and report differences. With temperature 0 differences should be small; LLM nondeterminism means exact equality is not expected.

| Setting | LLM | Tools enabled | N cases | Overall | Detection | Classification | Localization | ... |
|---|---|---|---|---|---|---|---|---|
| Paper (MedRAX, Table 1) | GPT-4o | all | 2,500 | _see paper_ | | | | |
| Yours, `v0-original` | | | | | | | | |
| Yours, `develop` | | | | | | | | |

Explain any gap honestly: different LLM, fewer tools, 8-bit loading, smaller subset.

## 6. Compute (estimate, not measured)
LLM via API: no GPU. Local tools (CheXagent VQA, LLaVA-Med, grounding, report generation) need a CUDA GPU; start with classifier + segmentation (smallest) and
add heavier tools only if VRAM allows. The full 2,500 questions with GPT-4o was estimated at roughly $50-150; a seeded 20-50 case subset is a small fraction of that.
