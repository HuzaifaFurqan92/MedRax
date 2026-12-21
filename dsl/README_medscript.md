# MedScript

**MedScript** is an external domain-specific language (little language) for configuring, validating, and planning chest X-ray (CXR) experiments for **MedRAX** (*ICML 2025*, `arXiv:2502.02673`, `github.com/bowang-lab/MedRAX`).

## Installation

```bash
pip install antlr4-python3-runtime==4.13.2 pytest
```

*(Optional, to regenerate the ANTLR4 parser from `grammar/MedScript.g4`:)*
```bash
java -jar antlr-4.13.2-complete.jar -Dlanguage=Python3 -visitor -no-listener -o medscript/_antlr grammar/MedScript.g4
```

## CLI Usage

```bash
python -m medscript check examples/cxr_reproduction.med
python -m medscript plan  examples/cxr_reproduction.med --vram 24 --ram 64
python -m medscript plan  examples/cxr_reproduction.med --vram 8  --ram 16
python -m medscript emit  examples/cxr_reproduction.med --vram 24 --ram 64
python -m medscript tree  examples/cxr_reproduction.med
python -m medscript run   examples/cxr_reproduction.med data/paper_table1.json --vram 24 --ram 64
python -m medscript run   examples/fail_demo.med data/paper_table1.json
```

## Running Tests

```bash
pytest -v
```
*(If global plugins fail to load in your Python environment, run `PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 python -m pytest -v`.)*

## Grammar Summary

`grammar/MedScript.g4` defines **20 parser rules** (including 14 statement rules) and **11 lexer rules** covering `model`, `use`/`skip` tools, `quantize`, `device`, `weights`, `benchmark ... cases`, `categories`, `retries`, `timeout`, `report`, `log_prefix`, `ask ... on ...`, `expect`, and hardware-conditional `when ... then ...` rules. The ANTLR4-generated parser builds a parse tree, and `_ASTBuilder` (`MedScriptVisitor`) constructs an immutable `@dataclass(frozen=True)` AST.

## Scope and Limitations

1. MedScript configures, statically validates, and plans MedRAX experiments.
2. This project **did not run MedRAX or ChestAgentBench** (no OpenAI API key or GPU weights in this environment).
3. `medscript/mock_agent.py` only demonstrates keyword-based tool routing and makes **no accuracy claims**.
4. `expect` rules in `examples/cxr_reproduction.med` and `examples/fail_demo.med` are evaluated against the **paper's reported Table 1 numbers** (`data/paper_table1.json`) to validate the evaluator—this is **not** a reproduction of the paper's results.
5. The emitted Python launcher (`emit`) is verified against `bowang-lab/MedRAX` (`README.md` & `main.py`) and requires the user's MedRAX checkout, OpenAI API key, and model weights to execute.

