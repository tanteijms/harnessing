# Runtime MVP Spec v0

Date: 2026-08-02

Purpose: define the smallest runtime that can support the paper experiments.

## 1. Scope

The MVP is not a production agent framework. It is an experimental instrument for measuring the harness effect.

Must support:

- fixed-model / varied-harness experiments
- replayable traces
- tool contracts
- verifier/recovery policies
- context policies
- clarification as an action
- simple policy optimization over discrete knobs

Should defer:

- full GUI automation
- multi-tenant platform features
- plugin marketplaces
- long-lived user personalization
- deep RL training

## 2. Core Python Package Shape

Suggested layout:

```text
harness_runtime/
  action_ir.py
  events.py
  contracts.py
  context.py
  scheduler.py
  verification.py
  recovery.py
  clarification.py
  dynamics.py
  policies.py
  optimizer.py
  adapters/
    model_base.py
    tool_base.py
    shell.py
    python_exec.py
    browsergym.py
    mcp.py
  eval/
    swe.py
    webarena.py
    taubench.py
  traces/
```

## 3. Action IR

The runtime should parse model outputs into a canonical action object.

```json
{
  "type": "ToolCall",
  "target": "shell.exec",
  "arguments": {"cmd": "pytest tests/test_login.py"},
  "confidence": 0.74,
  "expected_postcondition": "targeted login tests pass",
  "risk": "workspace_write_or_test",
  "requires_verification": true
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
- `ProbeEnvironment`
- `Fork`
- `Join`
- `Terminate`

## 4. Tool Contract

```json
{
  "name": "shell.exec",
  "schema": {"cmd": "string", "cwd": "string?"},
  "permissions": ["filesystem:workspace", "process:spawn"],
  "preconditions": ["cwd_exists", "command_allowed"],
  "postconditions": ["exit_code_logged", "stdout_logged", "stderr_logged"],
  "side_effects": ["filesystem", "process"],
  "verifier": "exit_code_and_artifact_check",
  "rollback": "git_snapshot_or_none",
  "cost_model": {"latency": "measured", "tokens": 0}
}
```

Contract checks should produce trace events even when they reject an action.

Wave-2 tool-contract update:

WALT shows that discovered web tools should enter the runtime only after validation. A contract can therefore include optional fields for discovered/high-level tools:

```json
{
  "discovery_source": "human|trace_mined|website_reverse_engineered|llm_generated",
  "validation_suite": ["search_blue_kayak", "empty_result", "bad_enum"],
  "implementation_type": "api|url|dom|gui|agentic_fallback",
  "agentic_ratio": 0.0,
  "trust_boundary": "local|mcp_remote|web_observation|user_provided"
}
```

`agentic_ratio` is the fraction of a tool implementation that still depends on model reasoning at execution time. Lower is preferable for reproducibility, cost, and security auditing.

## 5. Event Schema

Every runtime state transition emits JSONL.

```json
{
  "event_id": "e_000001",
  "run_id": "r_001",
  "parent_event_id": null,
  "time": "2026-08-02T19:00:00+08:00",
  "kind": "ToolCall",
  "payload": {},
  "policy": {"name": "H3", "decision_id": "p_000041"},
  "provenance": {"source": "model|tool|user|environment|verifier", "trust": "trusted|untrusted|mixed"},
  "attribution": {"candidate_owner": "model|harness|tool|environment|user", "failure_type": null},
  "state_hash": "sha256:...",
  "budget": {"input_tokens": 0, "output_tokens": 0, "usd": 0.0, "latency_ms": 0}
}
```

Core events:

- `TaskSpec`
- `ContextCompiled`
- `ModelRequest`
- `ModelResponse`
- `ActionParsed`
- `ActionRejected`
- `ToolPreconditionCheck`
- `ToolCall`
- `ToolResult`
- `StateDelta`
- `VerifierResult`
- `RecoveryDecision`
- `ClarificationRequest`
- `ClarificationAnswer`
- `DynamicsProbe`
- `ProvenanceCheck`
- `SecurityDecision`
- `FailureAttribution`
- `FaultInjection`
- `BudgetEvent`
- `Fork`
- `Join`
- `Terminate`

Wave-2 reading update:

- ADP makes action/observation trajectories a likely community standard for training data. Our trace should stay exportable to an ADP-like trajectory, while preserving runtime-only fields such as policy choices, contracts, verification, recovery, state hashes, budgets, and trust/provenance labels.
- AgenTracer and Aegis show that counterfactual replay and fault injection are becoming credible failure-attribution tools. The MVP trace should therefore leave hooks for responsibility labels and synthetic perturbation experiments.
- VPI-Bench, RedTeamCUA, and MCP Security Bench imply that every observation/tool response should carry provenance and trust level. This is cheap to add early and painful to retrofit later.

Wave-3 reading update:

- Gaia2, Real-Time Reasoning Agents, SimuHome, and NetArena show that the environment may evolve while the model is thinking. Trace events should carry `observation_time`, `state_time`, `staleness_ms`, optional `deadline`, and `temporal_verifier_result`.
- ST-WebAgentBench, Decepticon, and Blind-ACT show that task completion can hide unsafe or noncompliant behavior. Trace events should carry `policy_constraint`, `policy_compliance_result`, `unsafe_side_effect_gate`, and `stop_or_refusal_reason`.
- WideSearch, InfoMosaic-Bench, and EHR-ChatQA show that source and tool provenance are not optional for research, multi-source, and high-stakes database agents. Tool/observation events should carry `source_id`, `source_validation_result`, and `clarification_answerability` when relevant.
- ASB, BrowserART, Reliable Weak-to-Strong Monitoring, and Control-Flow Hijacking Defenses show that security enforcement is a runtime problem. Trace events should carry `attack_surface`, `defense_policy_id`, `monitor_score`, `monitor_decision`, `human_escalation`, `control_flow_policy_id`, `allowed_control_flow_edge`, and `least_privilege_scope` when relevant.

## 6. H0-H4 Runtime Ladder

| Level | Runtime Behavior | What To Log |
|---|---|---|
| H0 | Vanilla ReAct, append-only context, schema-only tools. | model/tool/final outcome |
| H1 | Explicit tool registry, standard parser, fixed retry limit. | action parse failures, tool results |
| H2 | Context compiler and task state. | context source/provenance, summaries |
| H3 | Tool contracts, verifier hooks, recovery policy, trace replay. | contract failures, verifier results, recovery paths |
| H4 | Trace-optimized policies over H3. | policy choice, optimizer trial, transfer score |

This extends AI Harness Engineering's H0-H3 ladder by adding H4 as the optimization and transfer layer.

## 7. Policy Config

```json
{
  "context_policy": "retrieval_summary",
  "tool_contract_level": "pre_post_side_effect",
  "verification_policy": "after_side_effect",
  "recovery_policy": "repair_then_alternative_then_clarify",
  "clarification_policy": "thresholded_explore_before_ask",
  "dynamics_policy": "none",
  "scheduler_policy": "sequential",
  "temporal_policy": "none",
  "provenance_policy": "trusted_tool_only",
  "monitor_policy": "none",
  "control_flow_policy": "none",
  "max_steps": 40,
  "max_tool_calls": 80,
  "max_usd": 2.0
}
```

The first optimizer can search over these discrete values with Thompson sampling or Bayesian optimization.

## 8. Minimal Task Adapters

### SWE Adapter

Inputs:

- repo path
- issue text
- test command
- gold/pass tests if available

Tools:

- read/search files
- edit files
- run shell
- run tests

Verifiers:

- targeted tests
- regression tests
- diff sanity check
- optional reward model

### Web/Tool Adapter

Inputs:

- task instruction
- environment reset function
- tool list
- success evaluator

Tools:

- browser action
- search/read page
- API/MCP call

Verifiers:

- environment success
- postcondition checks
- policy compliance

Verifier policy update:

After WebArbiter and ProRe, the verifier layer should support four verifier families:

- execution-grounded checks: tests, state queries, environment evaluators
- contract checks: precondition/postcondition/side-effect verification
- learned process rewards: WebPRM/SWE-RM-style step or trajectory reward models
- proactive probes: verifier-created sub-tasks that inspect hidden state before assigning success

## 9. First Pilot

Pilot target:

- 10 SWE tasks
- 10 Ambig-SWE tasks
- 10 WebArena/tau-bench style tasks
- 2 models
- H0, H1, H2, H3

Need to produce:

- first harness sensitivity plot
- failure taxonomy table
- per-run trace examples
- cost/latency accounting

## 10. Success Criteria

The MVP is sufficient for a paper pilot if it can answer:

1. Does H3 outperform H0/H1 under fixed model and budget?
2. Which module explains the gain?
3. Does the same H3 policy transfer to another model?
4. Are trace-level failures more diagnostic than final success/fail?
5. Does H4 improve H3 without simply spending more budget?

Wave-3 success criteria additions:

6. Can traces distinguish nominal task success from policy-compliant success?
7. Can the runtime identify stale observations or deadline-sensitive actions?
8. Can source/tool provenance explain information-seeking and tool-selection failures?
9. Can monitor/control-flow events explain and prevent unsafe agent or subagent invocations?
10. Can the runtime report a utility-security tradeoff rather than only task success?
