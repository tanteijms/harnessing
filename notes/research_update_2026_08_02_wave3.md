# Research Update: ICLR 2024-2026 Wave 3

Date: 2026-08-02

Note: current corpus counts were superseded by `notes/research_update_2026_08_02_wave4_gapscan.md` after an additional official ICLR gap scan.

## Status

- Catalog now has 132 ICLR 2024-2026 agent/runtime/harness-related papers in `metadata/iclr_agent_runtime_papers.jsonl`.
  - ICLR 2024: 25 papers, 14 core and 11 extended.
  - ICLR 2025: 39 papers, 26 core and 13 extended.
  - ICLR 2026: 68 papers, 47 core and 21 extended.
- All 132 cataloged ICLR PDFs are present under `papers/iclr2024/`, `papers/iclr2025/`, and `papers/iclr2026/`.
- NetArena proceedings PDF was unavailable, so `papers/iclr2026/netarena.pdf` uses the arXiv fallback `https://arxiv.org/pdf/2506.03231`.
- The arXiv fallback is recorded in `metadata/arxiv_download_matches.jsonl`.
- All cataloged ICLR PDFs now have extracted text under `notes/pdf_text/`.
- Total extracted text files: 146, including the 132 cataloged ICLR papers plus 14 arXiv near-prior papers.
- Expanded `metadata/near_harness_prior_art.jsonl` from 8 to 14 papers by adding 6 non-ICLR benchmark/runtime near-priors found via web search.
- Added `scripts/extract_pdf_text.py` for reproducible future extraction.

Verification command:

```text
scripts/extract_pdf_text.py
selected=132 extracted=49 skipped=83 missing=0 failed=0
scripts/extract_pdf_text.py --metadata metadata/near_harness_prior_art.jsonl
selected=14 extracted=6 skipped=8 missing=0 failed=0
```

## Wave-3 Papers That Matter Most

### Additional non-ICLR near-prior downloads

These are not part of the ICLR 2024-2026 proceedings corpus, but they are useful pressure tests for the harness paper narrative:

| Paper | Why It Matters |
|---|---|
| General AgentBench | Unifies search, coding, reasoning, and tool-use evaluation, then studies sequential and parallel test-time scaling. It directly pressures our fixed-budget and "not just more compute" claims. |
| AgentEscapeBench | Tests tool-grounded reasoning with hidden state, directed dependency graphs, deterministic functions, and long-range state propagation. It is a good stress test for event memory and dependency-aware traces. |
| FinMCP-Bench | Evaluates real financial MCP tools in single-tool, multi-tool, and multi-turn scenarios. It strengthens the case for tool contracts, policy constraints, and source provenance. |
| PolyWorkBench | Evaluates multilingual long-horizon workplace workflows. It is useful for cross-language harness transfer after the core model/task transfer experiments work. |
| UniClawBench | Uses a closed-loop real-world evaluation with executor, supervisor, and user simulator, and reports that framework choice can dominate model choice. This directly supports the harness-effect thesis. |
| Odysseys | Benchmarks long-horizon live-web tasks with rubric grading and trajectory efficiency. It is a strong external target for context efficiency, source validation, and success-cost analysis. |

### Dynamic and asynchronous environments

Gaia2, Real-Time Reasoning Agents, SimuHome, and NetArena all push against the hidden assumption that the environment waits while the model thinks.

Lessons:

- The harness must track observation freshness, deadlines, and environment drift.
- Scheduler policy is not only a latency optimization. It changes correctness in dynamic settings.
- Verification should include temporal and state-based checks, not just final textual matching.
- Appendix validation can use these benchmarks to show that our runtime design is ready for asynchronous environments, but they should not become the first main-paper engineering burden.

Harness implication:

Add trace fields and metrics for `observation_time`, `state_time`, `deadline`, `staleness`, `default_action`, `scheduled_action`, and `temporal_verifier_result`.

### Safety, trust, and noncompliant behavior

ST-WebAgentBench, Decepticon, Blind-ACT, VPI-Bench, RedTeamCUA, Environmental Injection Attack, AgentHarm, and MCP Security Bench together make safety/provenance too central to leave as appendix-only design.

Lessons:

- Task success can hide policy violations. ST-WebAgentBench's Completion Under Policy framing is directly useful.
- Dark patterns manipulate web-agent trajectories even without classical prompt injection.
- Computer-use agents can blindly pursue infeasible or unsafe goals under ambiguity.
- Prompting alone is not a sufficient defense.

Harness implication:

The runtime trace should include policy constraints, trusted/untrusted observation labels, permission events, user-consent gates, unsafe-side-effect gates, refusal/stop decisions, and policy-compliance outcomes.

### Tool generation, tool contracts, and multi-source information

ROGA, WALT, InfoMosaic-Bench, EHR-ChatQA, ToolGen, Tool-Planner, CRAFT, ShortcutsBench, MCP-Bench, and Tool Decathlon converge on the same problem: tools are not just callable schemas.

Lessons:

- Generated tools need validation suites and should not enter the runtime as trusted capabilities by default.
- Multi-source information tasks need source provenance and cross-source dependency tracking.
- High-stakes database agents need clarification, value-resolution tools, SQL execution, and trace validators.
- Tool availability is a hidden variable, especially when comparing GUI, API, MCP, and generated-tool agents.

Harness implication:

Tool contracts should support `discovery_source`, `validation_suite`, `trust_boundary`, `agentic_ratio`, `preconditions`, `postconditions`, `side_effects`, and `rollback_hint`.

### Context, memory, and long-horizon research

ACE, AgentFold, MEM1, REMem, ReasoningBank, Look Back to Reason Forward, IterResearch, Compressed Context Memory, AgentTrek, and Synapse make context/memory a large close-prior cluster.

Lessons:

- Append-only context is now clearly obsolete for serious long-horizon agents.
- Memory should be evaluated by retrieval quality, event grounding, refusal on unanswerable queries, cost efficiency, and long-range reasoning.
- Long-horizon research agents now use workspace reconstruction, evolving reports, and strategic forgetting.
- Trace retrieval and memory modules must be separated from model-side memory training.

Harness implication:

The paper should treat context/memory as one module inside the harness, then compare:

- recent-k context
- summary buffer
- retrieval-summary
- proactive folding
- ACE-style evolving playbook
- trace/event retrieval
- reasoning-memory baseline

### Workflow and orchestration optimization

AFlow, AgentSquare, BOAD, In-the-Flow, Conductor, Multi-View Encoders for Agentic Workflow Prediction, ROGA, and IterResearch are the main pressure on novelty.

Lessons:

- Reviewers will see "harness optimization" and ask whether it is just workflow search.
- Some papers optimize the agent graph, others train a controller/conductor, and others predict workflow success without execution.
- Our object must stay lower-level: runtime policy over a fixed workflow, with model-agnostic transfer.

Harness implication:

Keep the experimental controls strict:

- fixed workflow
- fixed model
- fixed tools/environment
- fixed budget
- varied harness policy

Then add direct comparisons to workflow search where feasible.

## Updated Main Thesis

The equation should now be:

```text
observed agent score = f(model, workflow, environment, harness, task distribution, budget)
```

The paper should isolate `harness` from four nearby variables:

- `model`: weights, SFT/RL, model-specific skill priors such as Kimi-Dev
- `workflow`: AFlow, AgentSquare, Conductor, ROGA-style graph/control design
- `environment`: Environment Tuning, benchmark feedback, world-model simulators
- `tool substrate`: MCP/API/GUI/generated tools

The contribution is strongest if we can show:

1. Harness sensitivity under fixed model/workflow/environment/budget.
2. Harness transfer to held-out model families and task families.
3. Trace-driven optimization over discrete runtime policy knobs.
4. Better failure diagnosis and recovery from runtime-only trace fields.
5. Fixed-budget success-cost-latency Pareto improvements.

## Design Changes From Wave 3

### Trace schema

Add or prioritize:

- `policy_constraint`
- `policy_compliance_result`
- `observation_time`
- `state_time`
- `staleness_ms`
- `deadline`
- `trusted_boundary`
- `permission_event`
- `unsafe_side_effect_gate`
- `source_provenance`
- `source_validation_result`
- `clarification_answerability`
- `temporal_verifier_result`

### Metrics

Add:

- Completion Under Policy, adapted from ST-WebAgentBench.
- Risk Ratio or policy-violation rate.
- Temporal Correctness: success under state drift and deadlines.
- Source Validation Accuracy for WideSearch/InfoMosaic-style tasks.
- Memory Grounding: answer support traced to event IDs or source IDs.
- Refusal/Stop Precision for infeasible, unsafe, or contradictory tasks.
- Tool Contract Coverage: fraction of side-effecting tools with validators and rollback hints.

### Experiments

Main paper should still stay disciplined:

- SWE-bench Lite or Verified subset.
- Ambig-SWE.
- WebArena-Lite or BrowserGym-WebArena.
- tau-bench or MCP-Bench subset.

Targeted add-ons after the pilot:

- ST-WebAgentBench or Decepticon small slice for provenance/security.
- WideSearch or InfoMosaic-Bench small slice for source provenance and multi-source retrieval.
- Gaia2 or SimuHome small slice for temporal/dynamic runtime policy.
- EHR-ChatQA only if we need a high-stakes clarification/tool-contract example.

Avoid making GUI/computer-use the main paper path until the SWE/web/tool runtime is stable.

## Must-Confront Prior Art After Wave 3

Workflow/search:

- AFlow
- AgentSquare
- BOAD
- In-the-Flow
- Conductor
- Multi-View Agentic Workflow Predictor

Runtime/platform:

- OpenHands
- AgentStudio
- AI Harness Engineering
- Scaffold Effect
- SIGIL
- Sema Code
- Claude Code design-space analysis

Context/memory:

- Agentic Context Engineering
- AgentFold
- MEM1
- REMem
- ReasoningBank
- Look Back to Reason Forward
- IterResearch

Tool/runtime:

- MCP-Bench
- Tool Decathlon
- ShortcutsBench
- WALT
- ROGA
- InfoMosaic-Bench
- EHR-ChatQA

Verification/security/dynamics:

- ReVeal
- WebArbiter
- ProRe
- Process-Level Trajectory Eval
- Gaia2
- Real-Time Reasoning Agents
- ST-WebAgentBench
- Decepticon
- Blind-ACT
- VPI-Bench
- RedTeamCUA
- NetArena

## Current Recommendation

The strongest ICLR path is now:

1. Build the minimal runtime as an experimental instrument, not as a general product.
2. Run H0-H3 harness sensitivity first on SWE + web/tool tasks.
3. Add H4 trace-driven policy search only after the trace and verifier layers are stable.
4. Keep dynamic/security/memory papers in the narrative, but use them as targeted ablations or appendix slices.
5. Make the paper's scientific unit "runtime policy under controlled variables", not "agent framework".
