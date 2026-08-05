# Universal Agent Harness Design v0

Date: 2026-08-02

## 1. Research Claim

We should build the system as an experimental instrument for this claim:

> LLM-agent performance depends on a hidden runtime layer. If the harness is formalized, logged, replayed, and optimized as a first-class policy object, we can improve success, cost, reliability, and transfer across models.

The system should therefore expose and measure:

- context policy
- tool policy
- verification policy
- recovery policy
- scheduling policy
- budget/termination policy
- model adapter behavior

## 2. Minimal Runtime Abstraction

### Runtime equation

`Run = H(M, E, T, B)`

Where:

- `M`: model or model ensemble
- `E`: environment and tool backends
- `T`: task spec
- `B`: budget constraints
- `H`: harness runtime policy

Decompose:

`H = (A, C, R, D, Q, V, S, P, L)`

- `A`: Action IR
- `C`: Context compiler
- `R`: Tool registry and contracts
- `D`: Environment dynamics and deployment-time adaptation
- `Q`: Clarification policy
- `V`: Verification policy
- `S`: Scheduler
- `P`: Recovery/termination policy
- `L`: Event log and replay engine

## 3. Action IR

The model should not directly control the environment. It proposes actions in a canonical IR:

```json
{
  "type": "ToolCall",
  "tool": "search.web",
  "arguments": {"query": "ICLR harness agent runtime"},
  "confidence": 0.72,
  "rationale_ref": "optional-private-or-redacted",
  "expected_postcondition": "relevant sources found"
}
```

Required action types:

- `Plan`
- `ToolCall`
- `Patch`
- `AskClarification`
- `Verify`
- `Rollback`
- `Summarize`
- `Fork`
- `Join`
- `Terminate`

Why this matters:

- lets different model APIs share one runtime
- supports GUI, shell, web, API, and MCP tools
- makes invalid/malformed actions measurable
- lets the scheduler parallelize or defer actions

## 4. Tool Contract Registry

Each tool should be registered as:

```json
{
  "name": "shell.exec",
  "schema": {},
  "permissions": ["filesystem:workspace", "network:optional"],
  "preconditions": ["cwd exists", "command allowed"],
  "postconditions": ["exit code captured", "stdout/stderr logged"],
  "side_effects": ["filesystem", "process"],
  "verifier": "shell_exit_and_artifact_check",
  "rollback": "best_effort"
}
```

Important fields:

- schema
- permissions
- preconditions
- postconditions
- side effects
- verifier
- retry policy
- rollback hint
- cost model
- latency model

MCP can be one backend, but the paper should not be "we use MCP." The contribution is the runtime contract layer above any tool transport.

## 5. Event Log

Everything should be event-sourced:

```json
{
  "event_id": "e_00142",
  "run_id": "r_2026_08_02_001",
  "time": "2026-08-02T17:00:00+08:00",
  "kind": "ToolResult",
  "parent_event": "e_00141",
  "payload": {},
  "state_hash": "sha256:...",
  "cost": {"tokens": 0, "usd": 0.0, "latency_ms": 842}
}
```

Core event kinds:

- `TaskSpec`
- `ContextCompiled`
- `ModelRequest`
- `ModelResponse`
- `ActionParsed`
- `ActionRejected`
- `ToolCall`
- `ToolResult`
- `StateDelta`
- `VerifierResult`
- `RecoveryAction`
- `BudgetEvent`
- `Fork`
- `Join`
- `Terminate`

Why this matters:

- replay exact runs
- branch from failures
- compare harness policies on the same state
- train/tune policies from traces
- produce process-level failure analysis

## 6. Context Compiler

The model context should be compiled from the event log and task state, not hand-concatenated.

Inputs:

- task spec
- active plan
- current environment state
- relevant events
- tool outputs
- verifier feedback
- memory retrieval
- budget state

Policies to ablate:

- full history
- summarization
- retrieval over traces
- state-only view
- recent-k turns
- verifier-focused view
- tool-output compression

Key metric:

`Context Efficiency = success / input_tokens`

## 7. Environment Dynamics And Adaptation

Recent web-agent papers show that agents fail when they do not understand either the syntax of a new environment or the causal effects of actions in that environment. The harness should therefore maintain a deployment-time dynamics module.

Inputs:

- observations from exploratory or task-time interactions
- tool contract metadata
- state deltas from the event log
- verifier outcomes
- failed actions and recovery events

Runtime policies to support:

- no adaptation
- syntax alignment through examples or adapter prompts
- short proactive probing before task execution
- in-context environment rules learned from traces
- lightweight next-state simulation for risky candidate actions
- amortized dynamics cache shared across tasks in the same environment

This module lets us position against Web Agents with World Models and Test-Time Adaptation. Their insight becomes one component of our harness, while our system decides when dynamics grounding is worth its cost and how it interacts with contracts, verification, and scheduling.

Metrics:

- syntactic invalid-action rate
- dynamics-induced failure rate
- irreversible-action avoidance
- adaptation cost amortized per task
- transfer to held-out sites/tools

## 8. Clarification Policy

Ambig-SWE suggests that models often fail to ask useful questions even when missing information is obvious. The harness should make clarification an explicit action, not a personality trait of the prompt.

Clarification policy answers:

- when task information is insufficient
- whether missing information can be inferred from the environment
- when to explore before asking the user
- how many questions to ask under a user burden budget
- whether a question is answerable by the user
- how to incorporate the answer into the event log and context

Candidate policy signals:

- conflicting plans or low action confidence
- missing tool preconditions
- repeated verifier failures
- high predicted cost of making an assumption
- ambiguity detector score
- user-burden budget

Metrics:

- underspecification detection accuracy
- clarification precision and recall
- average questions per solved task
- user-burden-adjusted success
- performance gap recovered from underspecified to fully specified tasks

## 9. Scheduler

The scheduler decides how to execute actions:

- sequential ReAct
- plan-then-execute
- speculative execution
- DAG-based parallel execution
- verifier-gated execution
- budget-aware stopping
- branch-and-bound search

This is where Flash-Searcher-style runtime speedups become our system component.

Metrics:

- wall-clock latency
- model calls
- tool calls
- invalid actions
- duplicated work
- final success

## 10. Verification And Recovery

Verification policy answers:

- when to verify
- what verifier to use
- how much verifier budget to spend
- when to trust model self-verification
- when to require environment-grounded verification

Recovery policy answers:

- retry same action
- repair arguments
- choose alternative tool
- recompile context
- ask clarification
- rollback
- terminate

Failure labels:

- invalid action
- wrong tool
- wrong argument
- missing precondition
- postcondition failure
- hallucinated observation
- context omission
- verifier false positive
- verifier false negative
- recovery loop
- budget exhaustion
- premature termination

## 11. Harness Optimizer

Start simple:

- knobs are discrete runtime choices
- reward is success-cost-latency score
- search with bandits or Bayesian optimization
- train on a small development set
- test on held-out tasks and held-out models

Example knobs:

```json
{
  "context_policy": "retrieval_summary",
  "verifier_frequency": "after_side_effect",
  "dynamics_policy": "probe_then_cache",
  "retry_limit": 2,
  "parallel_branches": 3,
  "tool_retrieval_top_k": 8,
  "ask_clarification_threshold": 0.35,
  "termination_policy": "verifier_or_budget"
}
```

Core experiment:

- optimize harness on model A
- run same optimized harness on model B
- compare against model-B-native hand-written baseline

This is the paper's transfer story.

## 12. MVP Implementation

### Phase 1

- Action IR parser
- event log JSONL
- shell/browser/API tool contracts
- simple context compiler
- ReAct and plan-then-execute policies
- basic verifier hooks
- clarification action and user/proxy adapter

### Phase 2

- replay and branch
- failure taxonomy
- cost/latency accounting
- model adapters
- MCP adapter
- parallel scheduler
- dynamics cache and probing policy

### Phase 3

- bandit optimizer over harness knobs
- trace-derived policy suggestions
- held-out cross-model transfer experiments

## 13. First Experiments

### Experiment A: Harness sensitivity

Fixed:

- same model
- same task set
- same budget

Varied:

- runtime policy

Report:

- success
- cost
- latency
- steps
- invalid actions
- verification failures
- recovery success
- clarification quality
- dynamics-grounding cost

### Experiment B: Harness transfer

Train/tune harness policy on:

- model A
- task split A

Evaluate on:

- model B/C
- task split B

Claim:

Good harness policies transfer better than prompt-only or workflow-only tweaks.

### Experiment C: Failure attribution

Compare:

- final success/fail only
- trace-level failure labels

Claim:

Trace-level diagnosis explains where harness changes help.

### Experiment D: Ambiguity and dynamics

Compare:

- fully specified tasks
- underspecified tasks without interaction
- underspecified tasks with model-prompted interaction
- underspecified tasks with harness-gated clarification
- novel environments without dynamics probing
- novel environments with harness-managed dynamics probing

Claim:

Clarification and dynamics grounding are runtime decisions that trade off success, cost, and user burden.

## 14. Paper Positioning

Not this:

> We built a universal agent framework.

This:

> We define, measure, and optimize the harness as the runtime layer that mediates between models and environments.

The implementation is necessary, but the paper's scientific object is the harness effect.
