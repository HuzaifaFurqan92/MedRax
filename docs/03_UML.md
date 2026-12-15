# UML (Mermaid - renders on GitHub; paste into https://mermaid.live to export PNG/SVG for slides)

## 1. Before: original agent (`v0-original`)
```mermaid
classDiagram
  class Agent {
    +model
    +tools: dict
    +workflow
    +log_tools: bool
    +process_request(state)
    +has_tool_calls(state) bool
    +execute_tools(state)
    +_save_tool_calls(calls)
  }
  class AgentState { <<TypedDict>> messages: list }
  class ToolCallLog { <<TypedDict, mutable>> }
  Agent ..> AgentState
  Agent ..> ToolCallLog : writes JSON
  note for Agent "execute_tools: loop + invoke + print + error-prone logging in ONE method"
```

## 2. After: agent + immutable domain + concurrency
```mermaid
classDiagram
  class Agent {
    +parallel_tools: bool
    +max_workers: int
    +execute_tools(state)
    +has_tool_calls(state) bool
    -_save_tool_calls(calls)
  }
  class ToolCall { <<frozen>> call_id; name; args(frozen) }
  class ToolFinding { <<frozen>> call_id; tool_name; args(frozen); content; status }
  class FindingStatus { <<enum>> OK; ERROR; INVALID_TOOL }
  class ReasoningStep { <<frozen, recursive>> label; findings: tuple; children: tuple }
  class AnalysisSession { <<ADT>> -_question; -_image_path; -_steps; +add_step(); +steps(); +findings(); +depth(); -_check_rep() }
  class ThreadSafeFindingStore { <<ADT, lock>> +put(); +get(); +snapshot(); -_check_rep() }
  class AtomicCounter { <<ADT, lock>> +increment(); +value }
  class run_tool_calls { <<function>> parallel | sequential; order preserved }
  Agent ..> ToolCall : builds
  Agent ..> run_tool_calls : delegates
  run_tool_calls ..> ToolFinding : returns tuple
  ToolFinding --> FindingStatus
  ReasoningStep o-- ToolFinding
  ReasoningStep o-- ReasoningStep : children
  AnalysisSession o-- ReasoningStep
  ThreadSafeFindingStore o-- ToolFinding
```

## 3. MedScript DSL + live execution engine
```mermaid
classDiagram
  class MedScriptParser { <<ANTLR4 generated>> }
  class ASTBuilder { <<visitor>> }
  class Experiment { <<AST, frozen>> statements }
  class ExecutionPlan { <<frozen>> quant_map(read-only) }
  class CaseTelemetry { <<frozen>> case_id; category; question; image_path; gold_answer; metadata(frozen) }
  class CaseResult { <<frozen>> }
  class RunLedger { <<ADT, lock>> +record(); +accuracy(); +overall(); +metrics(); +counts(); -_check_rep() }
  class Backend { <<Protocol>> +answer(case) str }
  class ScriptedBackend
  class MedRAXAgentBackend
  class LiveRunReport { <<frozen>> }
  MedScriptParser --> ASTBuilder : parse tree
  ASTBuilder --> Experiment
  Experiment --> ExecutionPlan : plan(env) / conditions_hold (recursive)
  ExecutionPlan --> run_live
  CaseTelemetry --> run_live : stream
  run_live ..> Backend
  Backend <|.. ScriptedBackend
  Backend <|.. MedRAXAgentBackend
  run_live --> RunLedger : shared memory (lock)
  RunLedger o-- CaseResult
  run_live --> LiveRunReport
```

## 4. Sequence: one agent turn with parallel tools
```mermaid
sequenceDiagram
  participant LG as LangGraph
  participant A as Agent.execute_tools
  participant R as run_tool_calls
  participant P as ThreadPool
  participant T1 as tool A
  participant T2 as tool B
  LG->>A: state (last msg = AIMessage with tool_calls)
  A->>A: ToolCall(call_id,name,args) x N  (frozen copies)
  A->>R: run_tool_calls(tools, calls, parallel=True)
  R->>P: map(invoke_tool_call, calls)
  par
    P->>T1: invoke(thawed args)
    P->>T2: invoke(thawed args)
  end
  T1-->>P: result | exception
  T2-->>P: result | exception
  P-->>R: ToolFinding x N (input order; errors -> status ERROR)
  R-->>A: tuple[ToolFinding]
  A->>A: ToolMessage per finding; _save_tool_calls (unique file)
  A-->>LG: {"messages": [...]}
```

## 5. Sequence: `medscript live` (message passing + shared memory)
```mermaid
sequenceDiagram
  participant CLI as __main__ live
  participant E as run_live
  participant Pr as CaseProducer thread
  participant Q as Queue(maxsize=2*workers)
  participant W as CaseWorker x N
  participant B as Backend
  participant L as RunLedger (lock)
  CLI->>E: plan, load_cases_jsonl(...), backend, workers
  E->>Pr: start
  E->>W: start N
  loop each case (filter category, dedupe, stop at plan.cases)
    Pr->>Q: put(CaseTelemetry)
    W->>Q: get()
    W->>B: answer(case) (retries, post-hoc timeout)
    B-->>W: text | exception
    W->>L: record(CaseResult)
  end
  Pr->>Q: put(STOP) x N  (in finally)
  W-->>E: exit on STOP
  E-->>CLI: ledger.metrics -> expect rules -> PASS/FAIL
```
