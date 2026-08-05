# ICLR Agent/Harness Survey Memo

Date: 2026-08-02

## 0. Status

- Curated catalog: `metadata/iclr_agent_runtime_papers.jsonl`
- Catalog size: 143 ICLR proceedings papers
  - ICLR 2024: 25 papers, 14 core and 11 extended
  - ICLR 2025: 45 papers, 30 core and 15 extended
  - ICLR 2026: 73 papers, 51 core and 22 extended
- Downloaded PDFs for all 143 cataloged ICLR papers
  - ICLR 2024: 25
  - ICLR 2025: 45
  - ICLR 2026: 73
  - NetArena uses an arXiv fallback because the proceedings PDF was unavailable.
- Additional near-prior arXiv PDFs: 16 under `papers/arxiv2026/`
  - 8 direct harness/scaffold near-prior papers
  - 6 external benchmark/runtime near-prior papers found via web search
  - 2 provider/security near-prior papers: DeepSeek-V4 and MCPX KIT.
- Extracted text: 159 files under `notes/pdf_text/`, covering all cataloged ICLR papers plus near-prior arXiv PDFs.
- Download source: official ICLR proceedings when stable; arXiv fallback when proceedings PDF download times out.
- Direct harness/scaffold near-prior catalog: `metadata/near_harness_prior_art.jsonl`
- Text extraction utility: `scripts/extract_pdf_text.py`
- DeepSeek public docs now expose coding-agent integrations for Claude Code, OpenCode, and OpenClaw with DeepSeek Anthropic-compatible endpoints and DeepSeek model bindings: https://api-docs.deepseek.com/guides/coding_agents/
- Proposal draft: `notes/paper_proposal_v1_zh.md`
- Runtime MVP spec: `notes/runtime_mvp_spec_v0.md`
- Experiment matrix: `notes/experiment_matrix_v0.md`

Important date correction: the 2026-09-25 paper deadline is for ICLR 2027, not ICLR 2026.

## 1. Current Thesis

The strongest version of the project is not "we built a general agent framework."

The strongest version is:

> Harness is a hidden but decisive runtime variable in LLM-agent performance. We formalize it, make it portable across models and environments, and show that optimizing harness policies improves success, cost, latency, reproducibility, and cross-model transfer.

Paper framing:

> Harness as Runtime: A Model-Agnostic Substrate for Controllable and Reproducible LLM Agents

Sharper framing:

> The Harness Effect: Disentangling Model Capability from Agent Runtime Design

The core scientific claim should be:

`observed agent score = f(model, workflow, environment, harness, task distribution, budget)`

Most existing papers evaluate model-plus-scaffold as one opaque unit. Our project should isolate and measure the harness term while holding workflow, environment, and budget fixed.

## 2. What ICLR Has Been Accepting

### 2024: benchmark and tool-use foundations

Representative accepted papers in the catalog:

- AgentBench
- WebArena
- ToolLLM
- MINT
- ToolChain*
- GAIA
- CRITIC
- MetaTool
- Large Language Models as Tool Makers
- Lemur
- Synapse
- ToRA
- Online Continual Learning for Interactive Instruction Following Agents
- Retroformer
- AgentVerse
- SOTOPIA
- CRAFT
- Tool-Augmented Reward Modeling
- Compressed Context Memory
- PromptAgent
- LoTa-Bench

Pattern: ICLR accepted early agent work when it made agent evaluation realistic, multi-step, tool-grounded, or interaction-based. The main lesson is that final-answer accuracy is too weak. Agent papers need environment interaction, tool calls, trajectories, and failure modes.

Implication for us: we should not evaluate only on a single coding benchmark. We need at least two or three environment families.

### 2025: workflow/search/toolkit systems become publishable

Representative accepted papers in the catalog:

- AgentSquare
- AFlow
- Benchmarking Agentic Workflow Generation
- Flow
- WorkflowLLM
- OpenHands
- AgentStudio
- tau-bench
- AndroidWorld
- OS-ATLAS
- Agent S
- AgentOccam
- SWE-Search
- MLE-bench
- ScienceAgentBench
- WebRL
- Web Agents with World Models
- MTU-Bench
- Learning Evolving Tools
- ShortcutsBench
- Automated Design of Agentic Systems
- ToolGen
- Tool-Planner
- From Exploration to Mastery
- AgentTrek
- Environmental Injection Attack
- AgentHarm
- Learning to Contextualize Web Pages
- Spider 2.0
- Proactive Agent

Pattern: ICLR started accepting agentic workflow generation, architecture search, software-agent platforms, GUI agents, and realistic tool-agent-user evaluation.

Implication for us: "general runtime" is plausible as an ICLR topic only if we present it as a measurable variable and optimization problem, not as a software toolkit.

### 2026: runtime, trajectory, MCP, verification, and adaptation explode

First downloaded/read batch:

- `papers/iclr2026/in_the_flow_agentic_system_optimization.pdf`
- `papers/iclr2026/mcp_bench.pdf`
- `papers/iclr2026/process_level_trajectory_eval_env_config.pdf`
- `papers/iclr2026/flash_searcher.pdf`
- `papers/iclr2026/reveal_self_evolving_code_agents.pdf`
- `papers/iclr2026/boad.pdf`
- `papers/iclr2026/tool_decathlon.pdf`
- `papers/iclr2026/tool_use_in_the_wild.pdf`

Key signals from downloaded 2026 papers:

- In-the-Flow: optimizes an agentic system inside the multi-turn loop; frames planning/tool-use optimization as a live interaction problem.
- OrchestrationBench: separates workflow planning from constraint-aware tool execution across 17 domains and nearly 100 tools.
- TRAJECT-Bench: evaluates tool selection, argument correctness, dependency satisfaction, and trajectory ordering.
- MCP-Bench: real MCP servers, cross-tool coordination, fuzzy instructions, trajectory-level planning and task completion.
- OSWorld-MCP: hybrid GUI+MCP evaluation is needed because tool-enabled CUAs cannot be compared fairly with GUI-only agents.
- Process-Level Trajectory Eval: software agents need process-level diagnosis, not only final build/test success.
- AgentFold: context folding is a learned runtime/context policy rather than static summarization.
- Speculative Actions: action-level speculation can provide lossless latency improvements when backed by commit checks and rollback envelopes.
- FlowSearcher: workflow graphs and memory-guided structural reuse are strong adjacent baselines for web research agents.
- ComputerRL/ScaleCUA/GroundCUA: computer-use agents are converging on unified API+GUI action spaces, grounding adapters, and cross-platform data.
- Flash-Searcher: runtime parallelism and DAG scheduling can reduce execution steps/latency while improving performance.
- ReVeal: verification-driven multi-turn code agents show that self-verification and tool feedback are central.
- BOAD: agent design can be formulated as bandit optimization under costly long-horizon SWE evaluation.
- Tool Decathlon: realistic MCP-like tools, initial environment states, long-horizon tasks, and low absolute success rates are now accepted as serious evaluation.
- Tool-Use in the Wild: real user behavior introduces compositional tasks, implicit intent across turns, and dynamic policy adjustment.
- Test-Time Adaptation and Web Agents with World Models: environment syntax and dynamics are now explicit agent failure modes, so our harness needs a deployment-time adaptation/dynamics module.
- Ambig-SWE: clarification should be evaluated as detect -> ask -> use, not treated as an optional prompt habit.
- SWE-RM and Group Verification: verifier quality must include calibration and process-level credit assignment, not only final pass/fail.
- Programming with Pixels and FeatureBench: coding evaluation is moving beyond bug patches toward GUI-mediated SWE and feature development.
- ResiliBench: stochastic tool failures and flawed workflow prompts should be first-class robustness tests.

Direct harness/scaffold near-prior signals:

- AI Harness Engineering already formalizes harness responsibilities for software agents.
- The Scaffold Effect in Coding Agents directly measures harness choice as a hidden variable.
- LLM-as-Code argues deterministic program control should own long-horizon control flow.
- Code as Agent Harness surveys code as an executable and verifiable harness substrate.
- OpenDev's terminal-agent report documents practical harness mechanisms such as model routing, safety layers, lazy MCP discovery, context compaction, memory, and reminders.
- SIGIL introduces AG-IR and compiles prose skills into typed executable harnesses, making "typed harness" a direct prior-art phrase.
- Sema Code frames coding agents as embeddable, programmable infrastructure with engine/client separation, permissions, context compression, and ecosystem integration.
- Dive into Claude Code shows that production coding agents are mostly runtime systems around a simple loop: permissions, compaction, extensibility, subagents, and persistence.
- DeepSeek’s public docs show that model providers are already distributing harness integrations as first-class product surfaces, not just model APIs.
- DeepSeek-V4's technical report goes further: the model line is evaluated through in-house code/search/white-collar harnesses, a DSML tool-call schema, interleaved thinking across tool rounds, and a production sandbox with trajectory logging and deterministic replay.

Second expansion batch added on 2026-08-02:

- Don't Just Fine-tune the Agent, Tune the Environment
- Dynamic Speculative Agent Planning
- Agentic Context Engineering
- Agent Data Protocol
- Aegis: Automated Error Generation and Attribution for Multi-Agent Systems
- AgenTracer
- LongHorizonUI
- ProRe
- WALT
- WebArbiter
- Evaluating Memory in LLM Agents via Incremental Multi-Turn Interactions
- VPI-Bench
- ViMo
- WebDS
- VitaBench
- WorldGym

New signals from the expansion:

- Environment Tuning: some "agent improvement" should be attributed to environment augmentation, curriculum, and feedback design, not only model or harness. We must separate environment-interface knobs from runtime-policy knobs.
- ACE: context engineering is becoming an optimization field of its own; our Context Compiler must be evaluated as a policy with anti-collapse, retrieval, delta-update, and transfer behavior.
- ADP: trajectory representation is standardizing for training; our trace schema must add runtime observability, contracts, policy choices, and replay semantics beyond SFT-friendly action/observation data.
- Aegis and AgenTracer: failure attribution is becoming an explicit agent subproblem. Our traces should support attribution labels and recovery decisions, not merely logging.
- DSP and Speculative Actions: scheduling and latency-cost control are publishable runtime contributions. Our H4 optimizer should include scheduler policy and Pareto evaluation.
- WALT: high-level tool extraction from websites is a strong counterpoint to primitive GUI/browser actions. Our Tool Contract Registry should support discovered tools, validation tests, and deterministic executors.
- WebArbiter and ProRe: verifier/reward models are shifting toward process-level, proactive, state-probing evaluation. Our verifier module should expose when to invoke learned/process/probing verifiers and how to price them.
- LongHorizonUI, ViMo, VPI-Bench, RedTeamCUA: GUI/computer-use is a rich validation direction, but also a high engineering-risk path. Main experiments should remain SWE + web/tool first, with GUI/security as stretch.
- WebDS and VitaBench: benchmarks are moving toward cross-application, multi-step, ambiguous, user-interactive tasks. These are valuable external validity targets once the runtime pilot works.

Third expansion batch added/extracted on 2026-08-02:

- WideSearch
- ROGA
- IterResearch
- SimuHome
- InfoMosaic-Bench
- Multi-View Encoders for Performance Prediction in LLM-Based Agentic Workflows
- REMem
- MEM1
- Non-Collaborative User Simulators for Tool Agents
- ScienceBoard
- Look Back to Reason Forward
- HiPRAG
- ReasoningBank
- How Dark Patterns Manipulate Web Agents / Decepticon
- Gaia2
- NetArena
- ST-WebAgentBench
- From Conversation to Query Execution / EHR-ChatQA
- Real-Time Reasoning Agents in Evolving Environments
- Conductor
- Go-Browse
- Blind Goal-Directedness / Blind-ACT
- Kimi-Dev

New wave-3 signals:

- Gaia2, Real-Time Reasoning Agents, SimuHome, and NetArena make asynchronous state drift, deadlines, and temporal verification a first-class runtime problem.
- ST-WebAgentBench, Decepticon, Blind-ACT, VPI-Bench, RedTeamCUA, AgentHarm, and MCP Security Bench imply that task success must be paired with policy compliance, consent, provenance, and unsafe-side-effect metrics.
- ROGA, WALT, InfoMosaic-Bench, EHR-ChatQA, ToolGen, Tool-Planner, CRAFT, ShortcutsBench, MCP-Bench, and Tool Decathlon show that tools need validation, provenance, state tracking, and rollback, not only schemas.
- ACE, AgentFold, MEM1, REMem, ReasoningBank, Look Back to Reason Forward, IterResearch, Compressed Context Memory, AgentTrek, and Synapse make context/memory a major close-prior cluster. Our context compiler needs strong baselines and should not be described as a summary buffer.
- AFlow, AgentSquare, BOAD, In-the-Flow, Conductor, ROGA, IterResearch, and the Agentic Workflow Predictor are the strongest workflow-optimization pressure. We must keep the claim at the fixed-workflow runtime-policy layer.
- Kimi-Dev highlights a model-side skill-prior route for SWE agents. Our experiments need frozen-model controls so harness gains are not confused with SWE-specific training.

External non-ICLR near-priors added after the ICLR corpus refresh:

- General AgentBench: unified general-agent benchmark over search, coding, reasoning, and tool use; directly pressures our test-time scaling and fixed-budget story.
- AgentEscapeBench: escape-room-style tool-grounded reasoning with hidden state and long-range dependency graphs; useful for testing trace memory and dependency propagation.
- FinMCP-Bench: financial MCP benchmark with real tools, multi-tool and multi-turn tasks; useful for high-stakes tool contracts and source provenance.
- PolyWorkBench: multilingual long-horizon workplace workflows; useful for harness-transfer evaluation under language variation.
- UniClawBench: proactive-agent benchmark with cross-framework comparisons showing framework choice can dominate model choice.
- Odysseys: long-horizon live-web benchmark with rubric grading and trajectory efficiency; useful for context efficiency and source validation.
- DeepSeek-V4: provider-side evidence that long-context models, tool-call formats, sandbox infrastructure, and agent harnesses are now co-designed rather than separable product layers.
- MCPX KIT: MCP's shared-context and tool-description mechanisms create attacks that require permissioning, provenance, isolation, and monitoring above the protocol.

Fourth gap-scan batch added/extracted on 2026-08-02:

- Agent Security Bench (ASB)
- Aligned LLMs Are Not Aligned Browser Agents / BrowserART
- Interactive Speculative Planning
- OSCAR
- Agent-Oriented Planning
- Agent Skill Acquisition via CycleQD
- ToolACE-MT
- MCPMark
- Reliable Weak-to-Strong Monitoring of LLM Agents
- HackWorld
- Breaking and Fixing Defenses Against Control Flow Hijacking in Multi-Agent Systems

New gap-scan signals:

- ASB and BrowserART make the safety point sharper: chat-level refusal/alignment does not transfer automatically to tool-using and browser-using agents.
- Reliable Weak-to-Strong Monitoring shows monitor scaffolding itself is a harness variable, with TPR/FPR and escalation tradeoffs.
- Control-flow hijacking work shows that multi-agent orchestration needs control-flow integrity and least privilege, not only semantic alignment checks.
- MCPMark strengthens the "MCP is not the harness" claim: realistic MCP use needs curated initial state, CRUD interactions, programmatic verification, and many tool calls.
- OSCAR and Interactive Speculative Planning reinforce state-machine execution, re-planning, user interruption, and latency-aware scheduling as runtime concerns.
- CycleQD is a useful model-side skill-acquisition counterpoint; fixed-model controls must separate training gains from harness gains.

Implication: the paper cannot stop at "harness matters." The ICLR-level version must show a general runtime policy abstraction, controlled metrics, trace replay, contracts, optimization, and transfer across models and environment families.

Implication for us: 2026 papers are already close to harness. We must differentiate by making harness itself the object of study:

- not one new workflow optimizer
- not one benchmark
- not one tool protocol
- not one coding-agent scaffold
- but a model-agnostic runtime abstraction plus controlled evidence of the harness effect

## 3. Pain Points We Should Solve

### Pain point A: hidden harness variables make agent comparisons unfair

Current papers often report model or agent performance, but the harness is mixed into:

- context construction
- tool schemas
- action parser
- retries
- reflection
- verification
- environment reset
- budget policy
- stop condition
- memory/retrieval

Our solution:

- define a harness decomposition
- log every run as a replayable episode
- measure fixed-model, varied-harness performance deltas
- require harness disclosure in evaluation

Candidate metric:

`Harness Sensitivity(M, D) = max_H Score(M,H,D) - min_H Score(M,H,D)`

or normalized variance across harnesses.

### Pain point B: harnesses do not transfer cleanly across models

Every provider has different tool calling, context semantics, JSON strictness, and error modes. This makes "agent framework" results brittle.

Our solution:

- model adapters map provider outputs into a canonical Action IR
- runtime policy consumes Action IR, not vendor-specific messages
- evaluation includes cross-model transfer: train/tune harness policy on model family A, test on model family B

Candidate metric:

`Harness Transfer = Score(M_test, H_tuned_on_other_models) - Score(M_test, H_baseline)`

### Pain point C: long-horizon failures are not diagnosable

MCP-Bench, Tool Decathlon, and Process-Level Trajectory Eval all point to the same issue: final success/failure hides tool selection errors, argument errors, state drift, invalid assumptions, context loss, and bad recovery.

Our solution:

- event-sourced trace format
- typed failure taxonomy
- verifier events and recovery events
- replay/branch capability

Core event types:

- `TaskSpec`
- `ModelCall`
- `ActionIntent`
- `ToolCall`
- `Observation`
- `StateDelta`
- `VerifierResult`
- `RecoveryAction`
- `BudgetEvent`
- `Termination`

### Pain point D: tool calling is still too shallow

MCP-Bench and Tool Decathlon show that real tools need cross-tool dependency chains, fuzzy tool retrieval, precise parameter control, and stateful environment setup.

Our solution:

- Tool Contract Registry:
  - schema
  - precondition
  - postcondition
  - side-effect declaration
  - permission boundary
  - rollback hint
  - verifier

This turns tools from "functions in a prompt" into runtime-managed contracts.

### Pain point E: cost/latency are under-modeled

Flash-Searcher makes a good point: many agent gains come with long sequential loops. Agent runtime has a scheduling problem.

Our solution:

- budget-aware runtime policy
- optional speculative/parallel execution
- cost-latency-success Pareto curves

Primary score should not be only success:

`Score = success - lambda * cost - mu * latency - nu * invalid_actions`

## 4. Proposed System Design v0

### Layer 1: Model Adapter

Adapters normalize OpenAI/Anthropic/DeepSeek/Qwen/local-model APIs into one interface:

- input: compiled context and allowed action schema
- output: candidate Action IR objects plus raw model metadata

### Layer 2: Action IR

Canonical action types:

- `Plan`
- `ToolCall`
- `Patch`
- `AskClarification`
- `Verify`
- `Rollback`
- `Summarize`
- `Terminate`

The model can be wrong, malformed, or uncertain. The runtime owns validation and recovery.

### Layer 3: Tool Contract Registry

Each tool is registered with:

- schema
- permissions
- preconditions
- postconditions
- verifier
- side-effect metadata
- rollback/retry policy

MCP can be one backend, not the whole research contribution.

### Layer 4: Event Log / Replay Engine

Everything becomes a structured episode. This is where our paper can be very strong:

- replay exact run
- branch from any event
- compare same model with different runtime policy
- derive failure labels
- train or tune policy from traces

### Layer 5: Context Compiler

Compiles event log and environment state into model context:

- task state
- relevant history
- tool outputs
- summaries
- retrieved memories
- active constraints
- verifier feedback

This is where AgentFold/Synapse-style ideas plug in.

### Layer 6: Runtime Control Policy

Policy knobs:

- ReAct vs plan-then-execute
- verifier frequency
- retry count
- context budget
- tool retrieval threshold
- parallel branch count
- ask-user threshold
- termination threshold
- model routing
- recovery strategy

### Layer 7: Harness Optimizer

Optimize runtime policy from traces:

- offline trace mining proposes candidate policies
- bandit or Bayesian optimization evaluates policies under budget
- held-out tasks and held-out models test transfer

This is where BOAD/AFlow/AgentSquare are related, but our unit of optimization is the harness runtime policy, not only a workflow graph or multi-agent role design.

## 5. Concrete Innovation Points

### Contribution 1: Harness formalization

Define harness as a stateful runtime policy that mediates between model, tools, environment, and task.

Minimum formal objects:

- model `M`
- environment `E`
- task distribution `D`
- harness `H = (A, C, T, V, R, B)`
  - `A`: action IR and parser
  - `C`: context compiler
  - `T`: tool contract registry
  - `V`: verification policy
  - `R`: recovery policy
  - `B`: budget and termination policy

### Contribution 2: Harness Effect measurement

Controlled experiments:

- same model, same task, different harness policies
- same harness, different models
- tuned harness on source tasks/models, tested on target tasks/models

Claim to prove:

Harness choice materially changes success/cost/latency and can dominate nominal model differences in some settings.

### Contribution 3: Portable runtime implementation

Build a small but real runtime:

- model adapters
- tool contracts
- event log
- context compiler
- verifier/recovery policies
- replay tool

Do not oversell it as production infra. In the paper, it is an experimental instrument for studying harness effects.

### Contribution 4: Trace-driven harness optimization

Given failed/successful traces, tune runtime knobs:

- when to verify
- when to retry
- when to summarize
- when to parallelize
- when to ask clarification
- which tool retrieval threshold to use

This can start with bandit optimization, because ICLR 2026 BOAD shows bandit framing is accepted for costly agent evaluation.

### Contribution 5: Failure taxonomy and trace diagnostics

Typed failure labels:

- tool retrieval failure
- invalid action
- wrong argument
- missing precondition
- hallucinated observation
- context omission
- verifier false positive
- recovery failure
- premature termination
- budget exhaustion
- environment drift

This aligns with Process-Level Trajectory Eval and TRAJECT-Bench-style thinking.

## 6. Experimental Plan

### Model families

Use at least four model families:

- one strong closed model family
- one DeepSeek model family
- one Qwen/open Chinese-friendly family
- one smaller open-weight model family

Avoid relying on one provider. The paper's claim is model-agnostic runtime transfer.

### Task families

Do not over-expand. Use three families:

1. Software engineering
   - SWE-bench Lite/Verified
   - MLE-bench or FeatureBench-style tasks if accessible

2. Web/tool agents
   - WebArena/BrowserGym
   - tau-bench
   - MCP-Bench/Tool Decathlon style tasks if artifacts are available

3. Scientific/data tasks
   - ScienceAgentBench or a small reproducible data-analysis subset

### Baselines

Need strong simple baselines:

- ReAct
- Plan-then-execute
- fixed verification every N steps
- fixed context summarization
- OpenHands/SWE-agent-style coding baseline
- AgentOccam/Agent S style web/GUI baseline where applicable
- AFlow/AgentSquare/BOAD-style optimization baseline if feasible

### Main tables

Table 1: fixed model, varied harness

- success
- cost
- latency
- steps
- invalid actions
- verifier hits
- recovery success

Table 2: fixed harness, varied model

- transfer and robustness across model families

Table 3: harness optimizer

- hand-written runtime policy vs trace-optimized policy
- train tasks vs held-out tasks
- source model vs target model

Table 4: ablations

- no trace replay
- no verifier
- no recovery
- no context compiler
- no tool contracts
- no optimizer

Table 5: failure taxonomy

- distribution of failures before/after harness optimization

## 7. How To Reach ICLR Height

ICLR-level framing requires:

1. A precise problem statement
   - "Harness is a hidden variable in agent evaluation and a transferable runtime object."

2. A formal decomposition
   - Not just architecture diagrams. Define runtime components and metrics.

3. Controlled experiments
   - Fixed model, varied harness.
   - Fixed harness, varied model.
   - Held-out tasks.
   - Cost/latency/reliability.

4. Strong baselines
   - Include simple baselines and popular scaffolds.

5. Ablations that answer reviewer objections
   - Is it just better prompts?
   - Is it just more tool calls?
   - Is it just stronger model?
   - Is it just more budget?
   - Does it transfer?

6. Released artifacts
   - catalog
   - runtime code
   - traces
   - evaluation scripts
   - paper appendix with harness disclosure checklist

What not to do:

- do not pitch it as "LangChain but general"
- do not rely only on case studies
- do not evaluate only on one coding task
- do not claim model improvement when the gain comes from budget or retries
- do not make MCP the entire novelty

## 8. Positioning Against DeepSeek / dpsk Signals

Public signals from DeepSeek documentation and hiring suggest agent infrastructure and coding-agent integrations matter:

- DeepSeek Coding Agents docs: https://api-docs.deepseek.com/guides/coding_agents/
- DeepSeek Talent page: https://talent.deepseek.com/

Interpretation: DeepSeek and other frontier labs are moving from model-only competition toward model-plus-runtime stacks. We should not claim inside information. The useful research angle is:

> If labs are converging on harness/runtime engineering, the academic gap is to formalize, measure, and optimize this layer in a model-agnostic way.

## 9. Paper Design v0

Possible title:

> The Harness Effect: Measuring and Optimizing Model-Agnostic Runtimes for LLM Agents

Abstract skeleton:

- LLM-agent progress is usually attributed to models, but agent behavior depends heavily on the surrounding harness.
- We formalize the harness as a stateful runtime policy mediating context, tools, verification, recovery, and budget.
- We introduce a portable runtime and replayable trace format.
- We define Harness Sensitivity and Harness Transfer.
- Across coding, web/tool, and data tasks, controlled experiments show that harness choice significantly affects success/cost/latency and that trace-optimized harness policies transfer across models better than hand-written scaffolds.

Main contribution list:

1. Formal model of agent harnesses as runtime policies.
2. Replayable trace schema and model-agnostic runtime implementation.
3. Metrics for harness sensitivity, transfer, and process-level failure attribution.
4. Trace-driven policy optimization method.
5. Multi-domain evaluation showing gains and clearer diagnosis.

## 10. Timeline To 2026-09-25

Assuming ICLR 2027 paper deadline is 2026-09-25 AOE.

By 2026-08-07:

- finish 2024/2025 PDF downloads
- read top 20 papers
- freeze paper thesis and contribution list

By 2026-08-14:

- implement minimal runtime:
  - Action IR
  - event log
  - tool contracts
  - context compiler
  - verifier/recovery hooks

By 2026-08-21:

- pilot experiments on one coding benchmark and one web/tool benchmark
- produce first Harness Sensitivity plot

By 2026-08-31:

- cross-model experiments
- trace-driven optimization v1
- failure taxonomy annotation

By 2026-09-07:

- full main tables
- ablations
- begin writing

By 2026-09-14:

- complete first paper draft
- all figures and appendix outline

By 2026-09-18:

- abstract deadline
- freeze title and abstract

By 2026-09-25:

- paper deadline
- final experiments, limitations, and artifact checklist

## 11. Immediate Next Reading Order

Read these downloaded 2026 papers first:

1. In-the-Flow Agentic System Optimization
2. MCP-Bench
3. Tool Decathlon
4. Process-Level Trajectory Evaluation
5. BOAD
6. ReVeal
7. Flash-Searcher
8. Tool-Use in the Wild

Then download/read 2025:

1. AgentSquare
2. AFlow
3. Benchmarking Agentic Workflow Generation
4. OpenHands
5. tau-bench
6. AgentOccam
7. MLE-bench
8. ScienceAgentBench

Then 2024:

1. AgentBench
2. WebArena
3. ToolLLM
4. MINT
5. CRITIC
6. GAIA

## 12. Current Verdict

This is a viable ICLR-level direction if we make the object of study precise:

> Harness is not glue code. It is a measurable, optimizable, transferable runtime layer.

The paper should win by showing a clean separation:

- model capability
- runtime policy
- environment/tool contract
- trace/recovery/evaluation

## 13. Downloaded Evidence So Far

Downloaded PDFs so far: 40

### 2024

- `papers/iclr2024/toollm.pdf`
- `papers/iclr2024/mint.pdf`
- `papers/iclr2024/toolchain_star.pdf`
- `papers/iclr2024/gaia_general_ai_assistants.pdf`
- `papers/iclr2024/critic.pdf`
- `papers/iclr2024/metatool.pdf`
- `papers/iclr2024/llms_as_tool_makers.pdf`
- `papers/iclr2024/lemur_language_agents.pdf`
- `papers/iclr2024/real_world_webagent.pdf`
- `papers/iclr2024/synapse.pdf`
- `papers/iclr2024/tora.pdf`
- `papers/iclr2024/webarena.pdf`

Takeaway: 2024 already established the basic agent loop primitives we care about: tool retrieval, multi-turn tool use, planning, trajectory memory, and critique.

### 2025

- `papers/iclr2025/agentsquare.pdf`
- `papers/iclr2025/aflow.pdf`
- `papers/iclr2025/benchmarking_agentic_workflow_generation.pdf`
- `papers/iclr2025/flow_modularized_workflow.pdf`
- `papers/iclr2025/workflowllm.pdf`
- `papers/iclr2025/webrl.pdf`
- `papers/iclr2025/web_agents_with_world_models.pdf`
- `papers/iclr2025/openhands.pdf`
- `papers/iclr2025/agentstudio.pdf`
- `papers/iclr2025/tau_bench.pdf`
- `papers/iclr2025/androidworld.pdf`
- `papers/iclr2025/os_atlas.pdf`
- `papers/iclr2025/agentoccam.pdf`
- `papers/iclr2025/swe_search.pdf`
- `papers/iclr2025/mle_bench.pdf`
- `papers/iclr2025/scienceagentbench.pdf`
- `papers/iclr2025/mtu_bench.pdf`
- `papers/iclr2025/learning_evolving_tools.pdf`

Takeaway: 2025 is where workflow synthesis, platform/toolkits, and realistic agent benchmarks become mainstream ICLR content.

### 2026

- `papers/iclr2026/in_the_flow_agentic_system_optimization.pdf`
- `papers/iclr2026/mcp_bench.pdf`
- `papers/iclr2026/process_level_trajectory_eval_env_config.pdf`
- `papers/iclr2026/flash_searcher.pdf`
- `papers/iclr2026/reveal_self_evolving_code_agents.pdf`
- `papers/iclr2026/boad.pdf`
- `papers/iclr2026/test_time_adaptation_llm_agents.pdf`
- `papers/iclr2026/ambig_swe.pdf`
- `papers/iclr2026/tool_decathlon.pdf`
- `papers/iclr2026/tool_use_in_the_wild.pdf`

Takeaway: 2026 makes the harness story very explicit. Optimization, verification, trajectory diagnosis, and real-world tool ecosystems are now first-class scientific claims.

### Pending large files

Still worth downloading later, but currently skipped or not yet fetched because they are larger:

- AgentBench
- Agent S
- ComputerRL
- Grounding Computer Use Agents
- ScaleCUA

These are important, but they are not blocking the current paper design.

## 14. Concrete Signals From The Text

The downloaded papers make the same point in different ways:

- `In-the-Flow` says monolithic full-context policies do not scale well for long horizons and diverse tools, and proposes a live multi-turn agentic system with four modules plus Flow-GRPO.
- `MCP-Bench` grounds agents on 28 live MCP servers and 250 tools, with fuzzy instructions, multi-hop planning, and trajectory-level evaluation.
- `Tool Decathlon` spans 32 applications, 604 tools, and 108 tasks; the best model still only reaches 38.6% success, which is a useful reality check on current agent strength.
- `Flash-Searcher` shows the runtime story can be about parallelization and DAG scheduling, not just smarter prompts; it reports 67.7 on BrowseComp, 83.0 on xbench-DeepSearch, 44.0 on HLE, and a 35% step reduction on GAIA.
- `WorkflowLLM` is a data-centric workflow orchestration paper: 106,763 samples, 1,503 APIs, 83 applications, 28 categories, and explicit evidence that even GPT-4o struggles with workflow generation.
- `AgentSquare` abstracts LLM agent designs into Planning, Reasoning, Tool Use, and Memory modules and reports a 17.2% average gain over best-known human designs. This is the cleanest "agent design search" baseline.
- `AFlow` makes the workflow-search view explicit: represent workflows as code, search them with MCTS, and test transfer across models; its own model-agnostic experiments matter for our positioning.
- `BOAD` explicitly says SWE agent evaluation is long-horizon, multi-turn, and costly, so success/failure is too coarse and noisy for design search.
- `ReVeal` argues self-verification must be optimized directly; outcome reward alone does not produce reliable verification.
- `MINT` shows better single-turn performance does not imply better multi-turn performance, and SIFT/RLHF can even hurt multi-turn interaction.
- `tau-bench` stresses user interaction plus domain policies; even stronger models such as GPT-4o succeed on less than 50% of tasks and have pass^8 below 25%, so reliability must be measured across repeated runs.
- `OS-ATLAS` shows GUI agents depend on action grounding across mobile, desktop, and web; action representation is therefore a runtime interface problem, not only a model problem.
- `Tool-Use in the Wild` says real user behavior introduces compositional tasks, hidden intent, and policy adjustment across turns.
- `WebArena` shows why a realistic, reproducible environment matters: 4 fully functional websites, 812 long-horizon tasks, and a best GPT-4-based agent that still only reaches 78.24% end-to-end success.
- `WebRL` shows training-time improvement in online web environments via self-evolving curriculum RL; it is a training-side counterpart to our runtime-side claim.
- `Web Agents with World Models` shows web agents benefit from simulating action outcomes with transition-focused observation abstraction; this should be treated as one possible environment-dynamics module in a harness.
- `Test-Time Adaptation for LLM Agents` separates syntactic mismatch from semantic/dynamics mismatch and improves WebArena multi-site success from 2% to 23% through dynamics grounding; this is a very close adaptive-runtime baseline.
- `Ambig-SWE` shows underspecified software tasks require detecting missing information, asking clarification questions, and using interaction productively; clarification should be a first-class runtime action.
- `OpenHands` explicitly uses an event stream of actions and observations plus an agent runtime with shell, browser, and notebook execution. This validates the runtime abstraction but also raises the bar: our paper must add measurement, transfer, and optimization.
- `AgentStudio` reinforces the same platform/runtime view through trajectory-level recording, compositional GUI tasks, and environment interaction.

Design implication:

> The research gap is not another agent wrapper. It is a runtime that makes context, tools, verification, recovery, and scheduling first-class, measurable policy objects.

The risky version is a big framework. The strong version is a controlled science paper about the harness effect, backed by a real runtime and multi-domain experiments.
