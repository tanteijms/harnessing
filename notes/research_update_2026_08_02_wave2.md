# Research Update: ICLR 2026 Wave 2

Date: 2026-08-02

## Status

- Added 16 more ICLR 2026 papers to `metadata/iclr_agent_runtime_papers.jsonl`.
- Downloaded all 16 PDFs from official ICLR proceedings.
- Extracted text for all 16 papers under `notes/pdf_text/`.
- Current corpus:
  - 83 ICLR proceedings papers in catalog
  - 83 ICLR PDFs downloaded
  - 8 direct near-prior arXiv PDFs
  - 91 extracted text files

## Newly Added Papers

| Paper | Why It Matters For Harness |
|---|---|
| Don't Just Fine-tune the Agent, Tune the Environment | Environment feedback/curriculum can explain agent gains; our experiments must fix environment when measuring harness effects. |
| Dynamic Speculative Agent Planning | Scheduler policy is a first-class runtime knob with latency-cost tradeoffs. |
| Agentic Context Engineering | Context is an evolving playbook, not a buffer; strong baseline for our context compiler. |
| Agent Data Protocol | Community trajectory format for agent SFT; our trace must go beyond action/observation. |
| Aegis | Synthetic fault injection and attribution can create training/eval data for recovery. |
| AgenTracer | Counterfactual replay is credible for step/agent-level failure localization. |
| LongHorizonUI | GUI frameworks already bundle perception, reflection, executor fallback, and rollback. |
| ProRe | Verification can be proactive state probing, not passive final judging. |
| WALT | Websites can be reverse-engineered into validated high-level tools. |
| WebArbiter | Learned process reward models are strong verifier candidates. |
| Evaluating Memory in LLM Agents | Memory needs retrieval, test-time learning, long-range understanding, selective forgetting metrics. |
| VPI-Bench | Visual prompt injection requires provenance and permission-aware runtime traces. |
| ViMo | GUI world models are plausible dynamics modules. |
| WebDS | Web + data-science is a strong realistic transfer benchmark. |
| VitaBench | Real app tasks stress clarification, shifting user intent, and 66-tool orchestration. |
| WorldGym | World-model environments could lower evaluation cost, but need calibration. |

## Updated Thesis

The strongest thesis remains:

> Agent performance is not only a function of model capability. It also depends on a hidden runtime policy layer that controls context, action representation, tool contracts, verification, recovery, scheduling, clarification, and environment adaptation.

Wave 2 makes the thesis more precise:

```text
observed agent score = f(model, workflow, environment, harness, task distribution, budget)
```

The paper must isolate `harness` from `workflow` and `environment`. Otherwise it will be confused with ADAS/AFlow/AgentSquare on the workflow side, or Environment Tuning on the environment side.

## Design Changes

### Trace Schema

Add runtime-only fields that ADP-style training data usually does not keep:

- `policy_id`
- `policy_decision`
- `tool_contract_id`
- `precondition_result`
- `postcondition_result`
- `provenance`
- `trust_level`
- `permission_event`
- `failure_attribution`
- `recovery_decision`
- `state_hash`
- `budget_snapshot`

### Tool Contracts

Support both human-authored and discovered tools:

- source: human, trace-mined, website reverse-engineered, LLM-generated
- validation suite
- preconditions and postconditions
- side effects
- trust boundary
- rollback hint
- agentic ratio: how much execution still depends on model reasoning

### Verification Policy

Verifier should not be a single final test. It should support:

- deterministic execution checks
- contract checks
- learned process rewards
- proactive probes
- security/provenance checks

### Recovery Policy

Aegis and AgenTracer suggest that recovery should be conditioned on attribution:

- model reasoning error -> replan or ask clarification
- malformed tool call -> repair arguments
- unmet precondition -> gather context or ask user
- environment/tool fault -> retry, fallback tool, or rollback
- security/provenance violation -> block, sandbox, or require confirmation

## Experiment Implications

Main paper should stay disciplined:

- Primary: SWE-bench Lite/Verified, Ambig-SWE, WebArena/tau-bench/MCP-Bench subset.
- Stretch: WebDS or VitaBench for realistic cross-domain transfer.
- GUI/security: cite and maybe run small appendix validation, but do not make it the main engineering load before the pilot works.

New ablations to add:

- no provenance/trust labels
- no failure attribution
- no proactive verifier
- schema-only tools vs contract tools vs discovered validated tools
- fixed context summary vs ACE-style evolving playbook vs our context compiler
- sequential scheduler vs speculative scheduler under fixed budget

## Positioning Sentence

Against new close prior art:

> ADP standardizes trajectories for training; ACE optimizes context; WALT discovers tools; AgenTracer/Aegis attribute failures; WebArbiter/ProRe build verifiers. We unify these as runtime policy choices, log them in replayable traces, and test whether optimized harness policies transfer across models and environments under fixed budgets.

This is the cleanest current ICLR story.
