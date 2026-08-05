# Research Update: ICLR Gap Scan Wave 4

Date: 2026-08-02

## Status

- Ran an additional official ICLR proceedings keyword scan for agent/tool/browser/security/runtime/planning papers.
- Added 11 previously missing ICLR 2025/2026 papers to `metadata/iclr_agent_runtime_papers.jsonl`.
- Downloaded all 11 PDFs from official ICLR proceedings.
- Extracted all 11 texts under `notes/pdf_text/`.
- Current corpus:
  - 143 ICLR proceedings papers in `metadata/iclr_agent_runtime_papers.jsonl`.
  - ICLR 2024: 25 papers.
  - ICLR 2025: 45 papers.
  - ICLR 2026: 73 papers.
  - 14 non-ICLR arXiv near-prior papers in `metadata/near_harness_prior_art.jsonl`.
  - 157 extracted text files total.

Verification:

```text
scripts/extract_pdf_text.py
selected=143 extracted=11 skipped=132 missing=0 failed=0
```

## Newly Added ICLR Papers

| Year | Paper | Why It Matters |
|---|---|---|
| 2025 | Agent Security Bench (ASB) | Formalizes attacks and defenses across agent stages: system prompt, user prompt, tool usage, memory retrieval, and planning. This makes security a harness-stage concern, not only a model-alignment concern. |
| 2025 | Aligned LLMs Are Not Aligned Browser Agents / BrowserART | Shows chat refusal does not reliably transfer to browser agents. This strongly supports runtime-level safety gates and browser-specific policy enforcement. |
| 2025 | Interactive Speculative Planning | Treats latency, user interruption, and speculative intermediate steps as part of agent planning. This strengthens scheduler/user-interaction policy as a harness module. |
| 2025 | OSCAR | Builds OS control through state-aware reasoning, state-machine execution, error handling, and re-planning. This is a GUI/OS runtime baseline. |
| 2025 | Agent-Oriented Planning | Defines solvability, completeness, and non-redundancy for multi-agent task decomposition. This is a workflow/orchestration baseline. |
| 2025 | CycleQD Agent Skill Acquisition | Improves AgentBench skills through model-side quality-diversity training. This is a model-training counterpoint to harness improvements. |
| 2026 | ToolACE-MT | Generates multi-turn, multi-step tool/dialogue trajectories with offline verification. This is a data-generation baseline for tool-agent training. |
| 2026 | MCPMark | Stress-tests realistic MCP usage with CRUD operations, curated initial state, programmatic verification, and long tool-call trajectories. This strengthens our "MCP is substrate, not harness" position. |
| 2026 | Reliable Weak-to-Strong Monitoring of LLM Agents | Shows monitor scaffolding and escalation policy matter for detecting covert agent misbehavior. Monitoring should become an explicit runtime policy. |
| 2026 | HackWorld | Evaluates computer-use agents on exploiting web application vulnerabilities through GUI interaction. Useful safety validation, but too engineering-heavy for the first main line. |
| 2026 | Control-Flow Hijacking Defenses | Shows semantic alignment checks are insufficient for multi-agent security and proposes control-flow integrity/least-privilege enforcement. This maps directly to harness-level policy enforcement. |

## Design Implications

### Security moves into the core runtime

Before this batch, provenance/security was already important because of VPI-Bench, RedTeamCUA, MCP Security Bench, ST-WebAgentBench, and Decepticon. ASB, BrowserART, Reliable Monitoring, HackWorld, and Control-Flow Hijacking make the case stronger:

- Browser/tool/agent alignment cannot be inherited from chat-model alignment.
- Monitor design is a runtime/scaffolding choice.
- Multi-agent systems need control-flow integrity and least privilege.
- Memory poisoning and tool-stage attacks require event-level provenance and policy checks.

Runtime fields to add:

- `attack_surface`
- `defense_policy_id`
- `monitor_score`
- `monitor_decision`
- `human_escalation`
- `control_flow_policy_id`
- `allowed_control_flow_edge`
- `least_privilege_scope`
- `memory_trust_level`
- `tool_trust_level`

Metrics to add:

- utility-security balance
- monitor TPR/FPR/AUROC
- escalation efficiency
- control-flow violation catch rate
- unsafe action block rate
- memory-poisoning catch rate

### MCP and tool-use evaluation gets tougher

MCPMark suggests that MCP benchmarks should not be read-only or shallow. Our tau/MCP slice should prefer tasks with:

- curated initial state
- CRUD operations
- multi-turn dependencies
- programmatic verifiers
- many tool calls
- state mutation and rollback pressure

This reinforces the existing tool-contract design:

- schema
- preconditions
- postconditions
- side effects
- validation suite
- rollback hint
- trust boundary

### Scheduler and interaction policy need user-facing metrics

Interactive Speculative Planning supports measuring not only latency but user experience:

- time to useful partial plan
- interruption handling
- speculative step correctness
- user-burden per task
- commit/rollback success

This is useful for H4, but it should not replace the core fixed-budget success-cost-latency experiment.

### Keep workflow and model training separate

Agent-Oriented Planning and CycleQD are useful counterpoints:

- AOP optimizes decomposition and agent allocation at the workflow layer.
- CycleQD improves the model's agent skills through training.

Our controls should keep:

- workflow fixed when testing harness sensitivity
- model weights fixed when testing harness gain
- environment/tool substrate fixed when testing harness transfer

## Updated Reviewer-Risk Notes

New likely objections:

- "Is this just agent safety monitoring?"
  - Answer: monitoring is one runtime policy; the contribution includes context, contracts, verification, recovery, scheduling, clarification, provenance, and transfer.
- "Is this just MCPMark/MCP-Bench with another agent?"
  - Answer: MCP is a tool substrate; we add contracts, trace replay, failure attribution, policy optimization, and cross-model transfer.
- "If chat alignment fails in browser agents, why should harness policies help?"
  - Answer: because browser/tool execution needs runtime enforcement: permission gates, trusted/untrusted observations, control-flow integrity, verifier-gated side effects, and refusal/stop policies.
- "Are gains from model training or tool dialogue data?"
  - Answer: compare against CycleQD/ToolACE-style training as prior art, but run frozen-model controlled experiments.

## Updated Priority

For the next close-reading pass, prioritize:

1. ASB, BrowserART, Reliable Weak-to-Strong Monitoring, Control-Flow Hijacking.
2. MCPMark, MCP-Bench, Tool Decathlon, WALT.
3. OSCAR, Interactive Speculative Planning, Speculative Actions, Dynamic Speculative Agent Planning.
4. AFlow, AgentSquare, BOAD, In-the-Flow, Agent-Oriented Planning.
5. ACE, AgentFold, MEM1, REMem, ReasoningBank, IterResearch.
