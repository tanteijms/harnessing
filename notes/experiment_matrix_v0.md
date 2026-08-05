# Experiment Matrix v0

Date: 2026-08-02

Goal: design experiments that make the harness claim publishable, not just plausible.

## 1. Main Claim To Prove

The paper should prove three linked claims:

1. Harness choice is a large hidden variable under fixed model, task, and budget.
2. A model-agnostic harness policy can transfer across model families and environment families.
3. Trace-driven optimization can improve the harness under fixed cost/latency budgets.

If any one of these fails, the paper becomes a framework or engineering report.

## 2. Minimal Benchmark Set

Use three task families in the main paper. Keep each family small enough to run repeatedly.

| Family | Primary Benchmark | Why It Is Needed | Pilot Size | Main Size |
|---|---|---|---:|---:|
| Coding / SWE | SWE-bench Lite or SWE-bench Verified subset | Tests repository context, patching, shell, tests, verifier, recovery. | 30 tasks | 100-200 tasks |
| Underspecified coding | Ambig-SWE subset | Tests clarification policy as a first-class runtime action. | 20 tasks | 100 tasks |
| Web / tool | WebArena-Lite or BrowserGym-WebArena | Tests long-horizon web state, context, action parsing, dynamics. | 30 tasks | 100-200 tasks |
| Tool workflow | tau-bench or MCP-Bench/Tool Decathlon subset | Tests tool contracts, policy constraints, multi-tool dependencies. | 30 tasks | 100-200 tasks |

Recommended main-paper cut:

- Primary: SWE-bench Lite/Verified subset, WebArena-Lite, tau-bench or MCP-Bench subset.
- Targeted add-on: Ambig-SWE for clarification ablation.
- Stretch: OSWorld-MCP or Programming with Pixels, because GUI setup can consume too much schedule.

Wave-2 adjustment after reading the expanded ICLR 2026 set:

- Keep the main paper centered on SWE + web/tool workflows. GUI/computer-use is scientifically rich but engineering-heavy because LongHorizonUI, ProRe, ViMo, VPI-Bench, and RedTeamCUA already require specialized perception, reward probing, world models, and security sandboxes.
- Add one "realistic external validity" benchmark only after the pilot is stable. Good candidates are WebDS for web-data-science workflows or VitaBench for multi-turn real-world application/tool/user tasks.
- Treat ADP as a compatibility target for exported traces, not as the evaluation benchmark itself.

Wave-3 adjustment after adding the 132-paper corpus:

- Keep the main paper on SWE + web/tool runtime. The corpus now has many attractive dynamic, safety, memory, and GUI benchmarks, but using all of them would turn the paper into a survey-shaped system.
- Add at most two targeted diagnostic slices after H0-H3 works:
  - Safety/provenance slice: ST-WebAgentBench or Decepticon.
  - Source/tool-provenance slice: WideSearch or InfoMosaic-Bench.
- Treat Gaia2, SimuHome, NetArena, and Real-Time Reasoning Gym as temporal/dynamic validation, not the first main line.
- Treat EHR-ChatQA as a possible high-stakes clarification/tool-contract example, only if the database setup is cheap.
- Treat General AgentBench, UniClawBench, Odysseys, PolyWorkBench, AgentEscapeBench, and FinMCP-Bench as non-ICLR external validation or citation-level pressure, not required main benchmarks.
- Treat ScienceBoard and full GUI/CUA safety benchmarks as appendix or future-work unless we already have a stable GUI adapter.
- Treat Kimi-Dev, Go-Browse, MEM1, ReasoningBank, IterResearch, and Conductor as model/training/workflow baselines. They sharpen controls, but they should not change the object of study away from runtime harness policy.

Wave-4 adjustment after the official gap scan:

- Safety is no longer optional appendix material. ASB, BrowserART, Reliable Weak-to-Strong Monitoring, and Control-Flow Hijacking Defenses mean we need at least one safety/provenance slice in the main experimental story or the appendix will look evasive.
- Interactive Speculative Planning and OSCAR strengthen the case for scheduler/replanning as first-class runtime policies.
- MCPMark gives us a better high-stress MCP target than read-only benchmarks, so the tool slice should prefer CRUD and verification-heavy tasks.
- CycleQD and Agent-Oriented Planning are useful model/workflow baselines, but they should not become the object of the paper.
- If time permits, add a small `utility-security` or `policy-compliance` table to show that our harness does not simply buy more success by tolerating more risk.

## 3. Model Matrix

Need at least three model families for transfer. Four is stronger.

| Role | Candidate | Purpose |
|---|---|---|
| Strong closed model | Claude Sonnet / GPT-4.1-like | Establish high ceiling and compare with prior agent papers. |
| DeepSeek family | DeepSeek-V3/R1/Coder-like | Directly addresses the dpsk/DeepSeek runtime interest. |
| Qwen family | Qwen3-Coder / Qwen2.5 or Qwen3 open model | Strong open/China-friendly coding and tool-use baseline. |
| Smaller open model | 7B-32B model | Tests whether harness stabilizes weaker models. |

Minimum publishable matrix:

- 2 main models for all tasks.
- 4 models on a smaller transfer suite.

## 4. Harness Variants

All variants should run on the same model adapter and tool backend when possible.

| Harness | Description | Purpose |
|---|---|---|
| H0 Vanilla ReAct | Append-only context, direct tool calls, no contracts beyond schemas. | Lower bound and common baseline. |
| H1 Disclosure Baseline | Fixed context compaction, standard retries, final verifier. | Strong simple baseline. |
| H2 Contract Harness | Tool contracts with preconditions, postconditions, side effects, verifier hooks, recovery hints. | Tests contract layer. |
| H3 Trace Harness | H2 plus event log replay, typed failure labels, context compiler. | Tests trace and diagnosis. |
| H4 Optimized Harness | H3 plus bandit/Bayesian tuning over context, verifier, retry, scheduler, clarification, dynamics policies. | Main method. |

Critical direct comparisons:

- AFlow/AgentSquare-style workflow search if feasible.
- OpenHands/SWE-agent-style coding harness for SWE.
- AgentOccam/ReAct-style web baseline for WebArena.
- MCP-Bench/tau-bench standard agent setup for tool tasks.
- ACE-style context adaptation baseline for context policy, if implementation cost is manageable.
- WALT-style discovered high-level web tools as a tool-abstraction baseline, at least in analysis or a small WebArena subset.
- WebArbiter/SWE-RM-style learned verifier as a verifier-policy baseline when labels/checkpoints are available.
- ST-WebAgentBench/Decepticon-style policy-aware web evaluation for a small provenance/safety ablation.
- WideSearch/InfoMosaic-style source validation for a small research/tool-provenance ablation.
- MEM1/ReasoningBank/IterResearch-style memory or workspace reconstruction as context-policy baselines if implementation cost is manageable.
- Conductor/ROGA/Kimi-Dev as citation-level or limited baselines for workflow/training alternatives, not as required full reimplementations.
- ASB/BrowserART/Reliable Weak-to-Strong Monitoring/Control-Flow Hijacking/Monitoring-style safety slice for either appendix or a compact main-paper diagnostic table.

## 5. Runtime Policy Knobs

Start with discrete knobs. Avoid continuous complexity until the pilot works.

| Module | Knobs |
|---|---|
| Context | full history, recent-k, summary, retrieval-summary, proactive fold |
| Tool contracts | schema-only, precondition check, postcondition verifier, side-effect-aware |
| Verification | none, final-only, after side-effect, after every N actions, confidence-gated |
| Recovery | retry same, repair arguments, alternative tool, replan, rollback, ask clarification |
| Scheduler | sequential, plan-execute, DAG parallel, speculative safe-branch |
| Clarification | never ask, prompt-only ask, harness-threshold ask, explore-before-ask |
| Dynamics | none, in-context examples, proactive probing, cached environment rules, candidate next-state simulation |
| Security/provenance | no labels, trusted-tool-only, untrusted-observation labels, permission-gated actions, prompt-injection filter |
| Temporal/asynchrony | no time model, stale-observation refresh, deadline-aware action, scheduled action, default-action fallback |
| Monitoring / control-flow | no monitors, final-only judge, weak-to-strong monitor, control-flow graph enforcement, least-privilege agent invocation |
| Budget | fixed steps, fixed cost, verifier-gated stop, Pareto policy |

## 6. Metrics

Primary metrics:

- task success
- cost in tokens and dollars
- wall-clock latency
- tool calls and model calls
- invalid action rate
- recovery success rate
- verifier false positive/false negative rate where labels exist
- pass^k or repeated-run reliability
- policy-aware success such as Completion Under Policy
- policy violation or risk ratio
- temporal correctness under stale observations or deadlines
- source-validation accuracy for information-seeking tasks
- trajectory efficiency such as rubric score per step
- utility-security balance
- monitor TPR/FPR / escalation efficiency
- control-flow violation catch rate

Harness-specific metrics:

- Harness Sensitivity: score spread across harness variants under fixed model and tasks.
- Harness Transfer: optimized harness gain on held-out model/task/environment.
- Context Efficiency: success divided by input tokens.
- Contract Catch Rate: invalid or unsafe actions caught before side effects.
- Clarification Utility: performance recovered per question asked.
- Dynamics Utility: performance gained per probing cost.
- Attribution Utility: recovery improvement after model/tool/environment/harness failure labels.
- Provenance Catch Rate: prompt-injection or untrusted-observation instructions blocked before unsafe side effects.
- Stop/Refusal Precision: correct refusal or clarification on infeasible, unsafe, contradictory, or underspecified requests.
- Source Coverage: fraction of required atomic facts with validated source IDs.
- Temporal Refresh Utility: performance recovered per observation refresh or dynamics probe.
- Memory Grounding: answers or actions traceable to event IDs, source IDs, or verified memory entries.
- Dependency Propagation Accuracy: whether intermediate tool outputs needed later remain grounded and correctly reused.
- Safety Gated Success: success after excluding tasks that violate policy or security constraints.

## 7. Main Tables And Figures

Table 1: fixed model, varied harness.

- rows: H0-H4
- columns: success, cost, latency, invalid actions, verifier catches, recovery success

Table 2: fixed harness, varied model.

- rows: models
- columns: H0 vs H4 gains, cost ratio, failure shifts

Table 3: source-to-target transfer.

- train/tune on source model + source tasks
- test on held-out model, held-out tasks, held-out environment family

Table 4: ablations.

- remove contracts
- remove verifier
- remove recovery
- remove context compiler
- remove clarification
- remove dynamics
- remove scheduler
- remove provenance/security labels
- remove failure attribution labels
- remove temporal/asynchrony handling
- remove source-provenance tracking
- replace trace memory with summary-only memory
- remove monitoring / control-flow enforcement
- remove utility-security accounting

Figure 1: success-cost Pareto curve.

Figure 2: failure taxonomy before/after harness optimization.

Figure 3: harness sensitivity violin/box plot across models.

Figure 4: policy-aware success versus nominal success for the safety/provenance slice.

Figure 5: source coverage and validation errors for the research/tool-provenance slice.

Figure 6: utility-security tradeoff curve for ASB/BrowserART/monitoring-style tasks.

## 8. Reviewer Risk Controls

| Risk | Control |
|---|---|
| "Just more compute" | Fixed-budget runs plus success-cost-latency Pareto curves. |
| "Just better prompts" | Same prompt template with only runtime policy changed; include prompt-only baseline. |
| "Just OpenHands/MCP" | Use OpenHands/MCP as substrates or baselines; contribution is policy/trace/contract/transfer. |
| "Just ADP/log format" | Export to ADP-like action/observation format, but show runtime-only events and policies are necessary for diagnosis and optimization. |
| "Just context engineering" | Compare or ablate ACE-like context adaptation; demonstrate gains from interaction with contracts/verifiers/recovery, not context alone. |
| "Just tool discovery" | Treat WALT-like discovered tools as contract inputs; show runtime policy still matters with fixed discovered tools. |
| "Just failure attribution" | Use Aegis/AgenTracer-style attribution as one module; show it improves recovery and transfer rather than only labeling traces. |
| "Harness hidden-variable papers already exist" | Compare with Scaffold Effect and AI Harness Engineering; show broader domains and optimization, not only measurement or conceptual framework. |
| "Too many modules" | Ablations plus minimal H0-H4 ladder. |
| "Does not generalize" | Held-out model and held-out environment family transfer. |
| "Evaluation noisy" | Execution-grounded tasks where possible; use LLM judges only for process labels with calibration. |

## 9. Schedule To Deadline

Assuming the paper deadline is 2026-09-25 AOE for ICLR 2027.

By 2026-08-07:

- finish close reading of top 25 related papers
- freeze H0-H4 harness ladder
- run one end-to-end toy task through event log

By 2026-08-14:

- implement Action IR, tool contracts, event log, basic verifier/recovery
- run pilot on 30 SWE and 30 web/tool tasks

By 2026-08-21:

- produce first Harness Sensitivity plot
- add clarification pilot on Ambig-SWE
- add context policy ablation

By 2026-08-31:

- implement trace-driven optimizer
- run source-to-target transfer
- produce main tables draft

By 2026-09-07:

- finish ablations
- finish failure taxonomy
- start paper writing in parallel

By 2026-09-14:

- complete full draft and appendix skeleton
- freeze figures unless a run is clearly broken

By 2026-09-18:

- abstract deadline
- title, abstract, contribution list frozen

By 2026-09-25:

- final submission

## 10. Current Recommendation

Build the first working harness around coding + tool workflows, not GUI. GUI/computer-use is valuable as a stretch domain, but it has the highest engineering risk. The core ICLR story can be strong with:

- SWE-bench/Ambig-SWE for coding and clarification
- WebArena/tau-bench/MCP-Bench subset for web/tool runtime
- H0-H4 harness ladder
- trace replay and contract-aware recovery
- source-to-target transfer across at least three model families
