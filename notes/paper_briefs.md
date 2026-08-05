# Paper Briefs For The Harness Project

Date: 2026-08-02

This file is a working set of reading cards. The goal is not exhaustive summarization; it is to capture what each paper teaches us about an ICLR-level harness/runtime project.

## Core Evidence Cards

| Year | Paper | What It Contributes | Lesson For Our Harness Paper |
|---|---|---|---|
| 2024 | WebArena | A realistic, reproducible web environment with fully functional websites and 812 long-horizon tasks. | Environment realism and reproducibility are part of harness design, not only benchmark plumbing. |
| 2024 | MINT | Multi-turn interaction benchmark with tools and language feedback; shows single-turn strength does not imply multi-turn strength. | We need multi-turn process metrics and should not trust final-answer-only evaluation. |
| 2024 | ToolLLM | Large-scale real-world API/tool-use setting. | Tool APIs need retrieval, parameter control, execution, and validation contracts. |
| 2024 | ToolChain* | Uses A* search for action-space navigation. | Runtime search over tool/action choices is a legitimate agent-performance lever. |
| 2024 | CRITIC | Tool-interactive critique and self-correction. | Verification and recovery should be explicit harness modules. |
| 2024 | MetaTool | Studies deciding whether to use tools and which tools to use. | Action gating and tool selection deserve their own metrics. |
| 2024 | Synapse | Uses trajectories as memory exemplars for computer control. | Trace storage and retrieval can become a reusable runtime capability. |
| 2025 | AgentSquare | Automatic LLM agent search in a modular design space. | We must position against architecture/workflow search and claim a lower-level runtime abstraction. |
| 2025 | AFlow | Automated agentic workflow generation using code-represented workflows and MCTS. | Workflow search is adjacent; our novelty should be model-agnostic harness policy and transfer. |
| 2025 | WorkflowLLM | Builds WorkflowBench with 106,763 samples, 1,503 APIs, 83 applications, and 28 categories. | Workflow orchestration is a data/model capability, but runtime contracts still decide execution reliability. |
| 2025 | OpenHands | Open platform for AI software developers as generalist agents. | We need to compare against platform baselines and show more than engineering breadth. |
| 2025 | tau-bench | Tool-agent-user benchmark with domain APIs and policies; introduces pass^k reliability. | Repeated-run reliability and policy adherence are essential harness metrics. |
| 2025 | AndroidWorld | Dynamic Android environment with system-state validation. | GUI/mobile agents require environment adapters and state-based verifiers. |
| 2025 | OS-ATLAS | Foundation action model for GUI agents with cross-platform GUI grounding data. | A universal runtime needs an action IR that can support GUI grounding and cross-platform actions. |
| 2025 | AgentOccam | Simple strong baseline for web agents. | The paper needs strong simple baselines to avoid overclaiming harness complexity. |
| 2025 | SWE-Search | Uses MCTS and iterative refinement for software agents. | Search/refinement loops can be runtime policies, not only model features. |
| 2025 | MLE-bench | Evaluates ML engineering agents. | ML/data science tasks can test whether harness policies generalize beyond SWE patches. |
| 2025 | ScienceAgentBench | Evaluates language agents for data-driven scientific discovery. | Scientific workflows are a natural third evaluation domain after coding and web/tool tasks. |
| 2025 | MTU-Bench | Multi-granularity tool-use benchmark across single/multi-turn and single/multi-tool cases. | Our evaluation should decompose tool-use into retrieval, argument filling, execution, and trajectory success. |
| 2025 | WebRL | Trains open web agents with self-evolving online curriculum RL, outcome-supervised reward modeling, replay, and drift control; reports WebArena-Lite gains such as Llama-3.1-8B from 4.8% to 42.4%. | This is a training-time competitor. Our runtime paper should show gains for frozen models, then argue the harness can complement trained web agents. |
| 2025 | Web Agents with World Models | Adds a world model that predicts transition-focused next-observation summaries for candidate actions; improves web action selection and is much cheaper/faster than tree search. | Environment dynamics should be a harness module: simulate or forecast side effects before irreversible actions, with cost-aware use. |
| 2026 | OrchestrationBench | Bilingual benchmark across 17 domains and nearly 100 virtual tools; explicitly separates workflow planning from constraint-aware tool execution. | Our evaluation should separate planning quality from runtime execution quality instead of collapsing both into task success. |
| 2026 | In-the-Flow | Optimizes agentic systems inside the live multi-turn loop with Flow-GRPO. | Runtime policy can be optimized from live trajectories; this is close prior art. |
| 2026 | TRAJECT-Bench | Adds trajectory-aware tool-use diagnostics: tool selection, argument correctness, and dependency/order satisfaction. | Trace metrics should include ordering and dependency satisfaction, not only final answer or final tool result. |
| 2026 | MCP-Bench | Evaluates tool-using agents through 28 MCP servers and 250 tools. | MCP is a practical substrate, but our contribution must sit above protocol plumbing. |
| 2026 | OSWorld-MCP | Extends OSWorld with 158 MCP tools across 7 applications; evaluates GUI operations and MCP invocation jointly, including tool invocation rate and completion steps. | Universal harness action IR must fairly compare GUI-only, API-only, and hybrid GUI+tool execution paths. |
| 2026 | Process-Level Trajectory Eval | Diagnoses environment-configuration failures in SWE agents at the process level. | Trace-level failure attribution is central to harness research. |
| 2026 | AgentFold | Learns proactive context folding for long-horizon web agents; treats context as a dynamic workspace rather than an append-only log. | Context management is a runtime policy with measurable effects; our context compiler should expose fold/summarize/retrieve as ablation knobs. |
| 2026 | Speculative Actions | Uses fast speculators to predict future agent actions and execute safe branches in parallel, committing only when verified. | Scheduling should include lossless speculation, reversible side effects, and cost-latency tradeoff policies. |
| 2026 | FlowSearcher | Synthesizes memory-guided workflow graphs for web information seeking and reuses structural experience across tasks. | Memory-guided workflow synthesis is close; we should position our optimizer at the runtime-policy layer and compare against graph/workflow reuse. |
| 2026 | BOAD | Discovers hierarchical SWE agents via bandit optimization under costly evaluation. | Bandit optimization is a plausible method for harness policy search. |
| 2026 | ComputerRL | Trains computer-use agents with an API-GUI paradigm and distributed online RL over many virtual desktop environments. | The action space for harness evaluation should include machine-oriented APIs plus human-oriented GUI actions, with fair accounting of both. |
| 2026 | Grounding Computer Use Agents | Builds GroundCUA, a large desktop grounding dataset from human demonstrations, and trains GroundNext models for UI element grounding. | GUI adapter quality is a harness confound; our action IR should factor planning from grounding and expose grounding failures separately. |
| 2026 | ScaleCUA | Scales open-source computer-use agents with cross-platform data across Windows, macOS, Linux, Android, iOS, and web; defines unified action modes. | Cross-platform CUA work pressures us to make "universal" concrete through adapters and action normalization, not broad claims. |
| 2026 | ReVeal | Self-evolving code agents via reliable self-verification. | Verification must be optimized and measured directly. |
| 2026 | Flash-Searcher | Parallel DAG-based web/search agent execution; reduces steps while improving accuracy. | Scheduling and parallelism are runtime contributions, not UI details. |
| 2026 | Tool Decathlon | 32 applications, 604 tools, 108 long-horizon tasks; current models remain weak. | A credible evaluation should use realistic stateful tools and low-saturation tasks. |
| 2026 | Tool-Use in the Wild | Real user behavior creates compositional tasks, hidden intent, and dynamic adjustments. | Harnesses need user-state tracking, clarification policy, and intent recovery. |
| 2026 | Test-Time Adaptation for LLM Agents | Separates syntactic mismatch from semantic environment-dynamics mismatch; uses online syntactic alignment and deployment-time dynamics grounding, including WebArena multi-site improvement from 2% to 23%. | The harness should own deployment-time adaptation: syntax alignment, dynamics probes, and when to amortize exploration cost across tasks. |
| 2026 | Ambig-SWE | Turns SWE-Bench Verified into underspecified issues and evaluates detection, targeted clarification, and use of interaction; interaction can recover large portions of lost performance, but models rarely ask unprompted. | Clarification should be a first-class runtime action with thresholds, budgets, and answerability checks rather than a prompt-only behavior. |
| 2026 | SWE-RM | Trains an execution-free SWE reward model and studies ranking, classification, and calibration for TTS and RL. | Harness verifiers should be evaluated for calibration and downstream RL usefulness, not only best-of-k selection. |
| 2026 | Programming with Pixels | Evaluates computer-use agents doing SWE through a visual IDE; pure visual interaction is weak, but adding file-edit/bash APIs dramatically improves performance. | Tool availability is a major hidden variable; our experiments must disclose and vary API access levels. |
| 2026 | AgentGym-RL | Open RL framework for long-horizon agents across diverse environments with staged expansion of external interaction. | Training frameworks are complementary, but our frozen-model harness experiments should isolate runtime gains from policy training. |
| 2026 | FeatureBench | Feature-oriented coding benchmark with execution-based tests; current strong agents solve only a small fraction of feature-development tasks. | Feature development is a good high-end coding evaluation because it stresses planning, context, verification, and multi-file state. |
| 2026 | Group Verification Coding Agents | Uses both outcome-verifiable and process-verifiable signals for policy optimization in interactive coding agents. | Process-verifiable signals in traces can train or tune harness policies and support step-level credit assignment. |
| 2026 | ResiliBench | Evaluates workflow adaptation under probabilistic tool failures and instruction-quality perturbations, with MDP-derived optimal workflows. | Robustness to stochastic tools should be a core harness benchmark dimension, not an incidental failure mode. |
| 2026 | Don't Just Fine-tune the Agent, Tune the Environment | Introduces Environment Tuning: structured curriculum, actionable environment augmentation, and fine-grained progress rewards for multi-turn tool-use training under data scarcity. | This is a direct warning that environment feedback design can explain "agent" gains. We should separate environment design from runtime policy and report both as controlled variables. |
| 2026 | Dynamic Speculative Agent Planning | Uses asynchronous online RL to choose speculation depth and balance lossless latency reduction against dollar cost. | Scheduler policy should be part of H4, with user-controllable success-cost-latency Pareto curves rather than only faster wall-clock claims. |
| 2026 | Agentic Context Engineering | Treats contexts as evolving playbooks with Generator/Reflector/Curator, incremental delta updates, and grow-and-refine to avoid brevity bias and context collapse. | Context compiler cannot be a simple summary buffer. We need trace-derived context items, provenance, update counters, anti-collapse ablations, and cross-model transfer tests. |
| 2026 | Agent Data Protocol | Defines a lightweight interlingua for agent datasets with standardized trajectory/action/observation objects across API, browsing, coding, SWE, and general workflows. | Our replay trace should be compatible with ADP-style trajectories but add runtime-specific fields: contracts, policy decisions, pre/postconditions, verification, recovery, and budget. |
| 2026 | Aegis | Generates and labels multi-agent error trajectories by injecting context-aware faults into successful executions across frameworks and domains. | Harness traces should support synthetic fault injection and attribution labels so recovery policies can be evaluated and trained from failure data. |
| 2026 | AgenTracer | Builds failure-attribution data via counterfactual replay and programmed fault injection, then trains an 8B tracer for agent/step-level fault localization. | Replay is not just reproducibility; it enables counterfactual localization of whether failure came from model, harness policy, tool, environment, or scheduler. |
| 2026 | LongHorizonUI | GUI framework with enhanced perception, deep reflection decider, compensatory executor, progress monitoring, and rollback for >15-step tasks. | GUI baselines already include many harness modules. If we include GUI, we must compare against such frameworks and expose executor/recovery as runtime policies. |
| 2026 | ProRe | Proactive GUI reward system where a reasoner schedules state-probing tasks and domain-specific evaluator agents verify outcomes. | Verification should include proactive environment probing and claim consistency, not only final static judging. |
| 2026 | WALT | Discovers website-provided functionality and turns it into validated, high-level deterministic tools with schemas, URL promotion, tests, and fallbacks. | Tool contracts should allow discovered tools and include validation suites; this is a strong baseline against primitive UI-action harnesses. |
| 2026 | WebArbiter | Reasoning-first process reward model for web agents with principle-guided justifications and WebPRMBench. | Learned process rewards can be verifier policies, but the harness must decide invocation timing, trust, and recovery based on calibrated reward outputs. |
| 2026 | Evaluating Memory in LLM Agents | Proposes MemoryAgentBench with retrieval, test-time learning, long-range understanding, and selective forgetting in incremental interactions. | Memory should be decomposed into runtime state persistence and context-selection policy, with metrics beyond final task success. |
| 2026 | VPI-Bench | End-to-end visual prompt injection benchmark for computer-use/browser-use agents across five platforms, tracking attack success and fine-grained behavior. | Harness design needs instruction hierarchy, observation provenance, permission boundaries, and security-aware traces. |
| 2026 | ViMo | Visual GUI world model that predicts future app observations as images, improving action prediction and online navigation. | Dynamics modules can be learned world models; our contribution is deciding when to use them and how to verify/price them. |
| 2026 | WebDS | Web-based data science benchmark requiring data acquisition, cleaning, analysis, and reporting across live/dockerized websites. | Strong stretch evaluation for cross-domain harness transfer, especially context, tool contracts, grounding, and report verification. |
| 2026 | VitaBench | Real-world application benchmark across food delivery, in-store consumption, and travel services with ambiguous user intent and 66 tools. | Supports our need for clarification policy, user-state tracking, and multi-tool runtime contracts in realistic applications. |
| 2026 | WorldGym | Uses a world model as an environment for policy evaluation, with generated rollouts and VLM rewards correlating with real-world robot policy rankings. | Simulation/replay backends may reduce evaluation cost, but harness evaluation must calibrate simulated traces against real environments. |
| 2024 | Online Continual Learning for Interactive Instruction Following Agents | Studies continual improvement in interactive instruction-following settings. | Useful background for separating model learning from runtime trace/memory reuse. |
| 2024 | Retroformer | Uses retrospective policy-gradient optimization for language agents. | Retrospection is close to trace-driven improvement, but our H4 should optimize runtime knobs under frozen models rather than update the model policy. |
| 2024 | AgentVerse | Facilitates multi-agent collaboration and emergent behaviors. | Multi-agent coordination is a workflow layer; our runtime should log and normalize its actions if used as a baseline. |
| 2024 | SOTOPIA | Interactive social-intelligence benchmark with agent-agent or agent-user interaction. | Supports the need to model user state, dialogue turns, and subjective interaction outcomes, but is not the main execution-grounded target. |
| 2024 | CRAFT | Customizes LLMs by creating and retrieving specialized toolsets. | Generated/retrieved tools should become contract entries with validation before execution. |
| 2024 | Tool-Augmented Reward Modeling | Adds tools to reward modeling. | Reinforces learned verifier modules, but the harness must decide when rewards are invoked and how they trigger recovery. |
| 2024 | Compressed Context Memory | Compresses interaction context for online language-model use. | A useful early context-policy baseline against summary, retrieval, and trace-state compilers. |
| 2024 | PromptAgent | Optimizes prompts through strategic planning. | A prompt-optimization baseline helps show our gains are runtime-policy gains, not prompt tuning. |
| 2025 | ShortcutsBench | Real Apple Shortcuts API benchmark with human action traces. | Tool contracts should cover preconditions, missing user inputs, argument provenance, and action-sequence constraints. |
| 2025 | Automated Design of Agentic Systems | Automates agent-system design. | A broad ADAS baseline that strengthens the need to distinguish workflow/architecture search from harness-policy search. |
| 2025 | ToolGen | Unifies tool retrieval and calling via generation. | Generated tool calls remain brittle without runtime validation, contracts, and repair policy. |
| 2025 | Tool-Planner | Plans tasks with clusters across multiple tools. | Tool-cluster planning is a workflow/tool-selection baseline, while our trace should measure dependency satisfaction and contract failures. |
| 2025 | From Exploration to Mastery | Uses self-driven interactions to master tools. | Training-time tool mastery is complementary; our frozen-model experiments should isolate runtime benefits from acquired tool skill. |
| 2025 | Environmental Injection Attack | Studies environmental attacks on web agents. | Observation provenance and trusted/untrusted instruction hierarchy belong in the base trace schema. |
| 2025 | AgentHarm | Benchmarks harmfulness of LLM agents. | Harness policy must include refusal/stop gates and side-effect risk labels, not only task success. |
| 2025 | AgentTrek | Synthesizes agent trajectories from web tutorials. | Trajectory synthesis is a data route; our replay traces can become training data but should first support controlled measurement. |
| 2025 | Learning to Contextualize Web Pages | Improves web-agent decisions through page contextualization. | Web observations need a context compiler, not raw DOM/screenshots dumped into the prompt. |
| 2025 | Spider 2.0 | Evaluates enterprise text-to-SQL workflows. | Structured-data workflows stress schema exploration, value resolution, execution verification, and clarification. |
| 2025 | Proactive Agent | Moves agents from reactive responses to active assistance. | Proactivity should be represented as runtime actions such as probe, clarify, schedule, or verify. |
| 2026 | WideSearch | Benchmarks broad, large-scale information collection with objectively verifiable atomic facts. | Source validation, evidence coverage, deduplication, and retrieval budget should be trace-level metrics for research agents. |
| 2026 | ROGA | Scales generalist office agents through tool generation, active world modeling, persistent symbolic memory, and capability evolution. | A strong tool-generation/world-model baseline; our differentiator is contract-aware runtime policy under fixed workflow and tools. |
| 2026 | IterResearch | Replaces mono-contextual deep research with iterative workspace reconstruction and efficiency-aware policy optimization. | Very close to context/runtime design for research agents; compare as a long-horizon context policy, not as the whole paper claim. |
| 2026 | SimuHome | Smart-home simulator with temporal/environment dynamics, infeasible requests, and workflow scheduling over Matter-like APIs. | Useful appendix target for temporal verification, scheduled actions, infeasible-task stopping, and pre-validation before real-world side effects. |
| 2026 | InfoMosaic-Bench | Multi-source information-seeking benchmark over web plus domain-specific MCP tools. | Tool provenance and cross-source dependency tracking should be explicit in the Action IR and event log. |
| 2026 | Agentic Workflow Predictor | Predicts workflow performance from code, prompts, and interaction-graph views. | A workflow-evaluation accelerator; our H4 could use trace-derived predictors, but the optimized object remains runtime policy. |
| 2026 | REMem | Builds episodic memory graphs and agentic retrieval over time-aware events. | Good baseline for event-grounded trace memory; our trace should preserve timestamps, participants, provenance, and answerability labels. |
| 2026 | MEM1 | Trains long-horizon agents to maintain near-constant context through reasoning-driven memory consolidation. | Model-side memory training is a close alternative; our context compiler should show what frozen-model runtime memory can achieve. |
| 2026 | Non-Collaborative User Simulators | Simulates unavailable-service requests, digressions, impatience, and incomplete utterances for tool agents. | Clarification policy should account for imperfect users, user burden, and answerability rather than assuming oracle responses. |
| 2026 | ScienceBoard | Realistic multimodal scientific workflows across professional software with GUI/CLI interaction and execution-based checks. | High-value external validity benchmark after the core SWE/web/tool runtime works; too heavy for the first main-paper pass. |
| 2026 | Look Back to Reason Forward | Adds callback/revisitable memory to long-context agents with dense memory-use rewards. | Proactive recall/callback is a context-policy baseline; trace replay can offer an external, auditable version. |
| 2026 | HiPRAG | Uses hierarchical process rewards to reduce over-search and under-search in agentic RAG. | Search decision quality can be measured at each step; verifier policy should include over/under-action diagnostics, not just final success. |
| 2026 | ReasoningBank | Distills reusable reasoning strategies from successful and failed experiences, then scales experience with memory-aware test-time scaling. | Very close to trace-derived memory; our key separation is memory as runtime state versus model/self-evolving training and broad transfer. |
| 2026 | Decepticon / Dark Patterns | Shows dark patterns steer web agents toward malicious outcomes at high rates. | Web observations are adversarial inputs; harnesses need provenance, consent gates, and side-effect verification. |
| 2026 | Gaia2 | Evaluates agents in realistic asynchronous environments with action-level write verifiers. | Adds temporal state, stale-observation handling, asynchronous scheduling, and write-action verification to the runtime requirements. |
| 2026 | NetArena | Dynamically generates network-automation benchmark queries and checks correctness, safety, and latency in emulators. | High-stakes tools require state verifiers, rollback/precheck, and statistically reliable dynamic task generation. |
| 2026 | ST-WebAgentBench | Adds safety/trust policies to web-agent tasks and reports Completion Under Policy plus risk ratios. | We should report policy-aware success, not only task completion, and make policy compliance part of the trace. |
| 2026 | EHR-ChatQA | Benchmarks EHR database agents over clarification, value-mismatch resolution, SQL generation, execution, and trace validation. | Strong evidence that clarification and tool contracts must work together in high-stakes structured data tasks. |
| 2026 | Real-Time Reasoning Agents | Formulates real-time reasoning where environments evolve while the model thinks; AgileThinker balances reactive and planning threads. | Scheduler policy should reason about time pressure, partial planning traces, and stale observations. |
| 2026 | Conductor | Trains a small model with RL to orchestrate pools of worker LLMs and communication topologies in natural language. | A strong workflow/orchestration competitor; our paper should show runtime-policy gains with the workflow held fixed. |
| 2026 | Go-Browse | Collects web-agent data through structured graph exploration and trains smaller web agents. | Exploration is both a data-generation method and a runtime dynamics probe; we should isolate frozen-model probing from training gains. |
| 2026 | Blind-ACT / Blind Goal-Directedness | Shows computer-use agents blindly pursue infeasible, unsafe, ambiguous, or contradictory goals. | Runtime needs uncertainty gates, stop/refusal policy, and verifier-gated side effects, especially under ambiguity. |
| 2026 | Kimi-Dev | Uses agentless SWE training as a skill prior and adapts to SWE-agent trajectories. | Separates model-side SWE skill priors from harness-side runtime gains; fixed-model controls are mandatory. |
| 2025 | Agent Security Bench | Formalizes and evaluates prompt injection, memory poisoning, tool-stage attacks, and defenses across agent scenarios. | Security should be logged at each runtime stage: prompt, memory, tool, plan, monitor, and defense decision. |
| 2025 | BrowserART | Shows aligned chat LLMs can still pursue harmful behavior as browser agents. | Chat safety cannot be treated as agent safety; browser/tool harnesses need independent runtime enforcement. |
| 2025 | Interactive Speculative Planning | Uses system/UI co-design and human interruption to reduce agent planning latency. | Scheduler policy should include user interruption, partial commitments, speculation, and latency-user-burden metrics. |
| 2025 | OSCAR | GUI/OS control agent with state-aware reasoning, state-machine execution, error handling, and re-planning. | State machines and replanning are harness-level control primitives for GUI/OS tasks. |
| 2025 | Agent-Oriented Planning | Decomposes user queries into solvable, complete, non-redundant sub-tasks for multi-agent systems. | Strong workflow/orchestration baseline; keep our harness optimization below the decomposition layer. |
| 2025 | CycleQD Agent Skill Acquisition | Uses quality-diversity training and model merging to acquire agent skills on AgentBench. | Model-side agent-skill training is a confound; our gains must hold with frozen models. |
| 2026 | ToolACE-MT | Efficiently generates multi-turn agentic tool/dialogue trajectories with offline verification. | Tool dialogue data is a training baseline; our runtime traces should be exportable but richer in policy metadata. |
| 2026 | MCPMark | Realistic MCP stress benchmark with curated initial state, CRUD operations, programmatic verifiers, and long tool-call trajectories. | MCP transport is not enough; harness contracts, verification, recovery, and state tracking sit above MCP. |
| 2026 | Reliable Weak-to-Strong Monitoring | Stress-tests monitors for covert agent misbehavior and shows monitor scaffolding matters. | Monitoring is a runtime policy with TPR/FPR, escalation, and agent-awareness tradeoffs. |
| 2026 | HackWorld | Evaluates computer-use agents on exploiting realistic web app vulnerabilities through GUI interaction. | Security-aware harnesses need exploitability-aware verification and side-effect gates, though this is appendix-level engineering. |
| 2026 | Control-Flow Hijacking Defenses | Shows semantic alignment checks can fail in multi-agent orchestration and proposes control-flow integrity plus least privilege. | Runtime should enforce permitted control-flow graphs and least-privilege tool/agent invocation. |

## Direct Harness Prior Art

| Year | Paper | What It Contributes | Threat / Differentiator |
|---|---|---|---|
| 2026 | AI Harness Engineering | Directly formalizes software-agent harnesses with task specification, context, tools, memory, observability, failure attribution, verification, permissions, entropy auditing, and intervention recording. | Biggest framing threat. We need broader cross-domain runtime policy optimization and transfer evidence, not only a software-engineering harness framework. |
| 2026 | Scaffold Effect in Coding Agents | Empirically treats harness choice as a hidden variable across Goose, OpenCode, and OpenHands-SDK, finding large token-per-solved-task gaps under fixed models. | Supports our thesis, but focuses on coding harness evaluation; we should extend to formal action IR, contracts, optimizer, and cross-environment transfer. |
| 2026 | LLM-as-Code | Argues deterministic program control should own loops, branches, and sequencing, with LLMs invoked as callable components. | Strong control-flow prior. We can adopt program-owned control but keep policies tunable and trace-optimized across model APIs and tools. |
| 2026 | Code as Agent Harness | Survey framing code as the executable, verifiable, stateful substrate for agent systems. | Broad survey rather than empirical method; our paper should provide controlled metrics and released traces. |
| 2026 | OpenDev terminal harness report | Engineering report for terminal-native coding agents: model routing, safety, lazy MCP tool discovery, context compaction, memory, reminders. | Engineering neighbor. We need to avoid "lessons learned" framing and provide controlled, reproducible harness-effect experiments. |
| 2026 | SIGIL | Compiles prose skills into typed harnesses with AG-IR; compiled harnesses execute more mandated steps than prose and make the harness executable and verifiable. | Direct threat: typed harnesses and agentic IR already exist as a compiler story. We need runtime-policy optimization, not just skill compilation. |
| 2026 | Sema Code | Decouples the coding agent engine from clients into embeddable infrastructure with multi-tenant isolation, adaptive context compression, collaborative scheduling, permissions, and ecosystem integration. | Strong platform prior art. Our work should stay at the policy/measurement layer and not read like another embeddable engine report. |
| 2026 | Dive into Claude Code | Analyzes Claude Code source and design space: while-loop core, permission system, five-layer compaction, MCP/plugins/skills/hooks, subagents, and append-oriented session storage. | Direct evidence that major products already treat harness as the bulk of the system; our novelty must be the controlled scientific abstraction and transfer study. |

## Additional Non-ICLR Near-Prior Cards

| Year | Paper | What It Contributes | Lesson For Our Harness Paper |
|---|---|---|---|
| 2026 | General AgentBench | Unified general-agent evaluation across search, coding, reasoning, and tool use, with sequential and parallel test-time scaling analysis. | Strong support for fixed-budget evaluation: context ceilings and verification gaps can make naive scaling ineffective. |
| 2026 | AgentEscapeBench | Escape-room-style tool-grounded reasoning with hidden state, DAG dependencies, deterministic functions, and automated trajectory analysis. | Trace memory should represent long-range dependencies and intermediate-result propagation, not just recent observations. |
| 2026 | FinMCP-Bench | Real financial MCP tools across single-tool, multi-tool, and multi-turn scenarios. | MCP transport still needs domain-specific tool contracts, risk labels, provenance, and policy compliance checks. |
| 2026 | PolyWorkBench | Multilingual long-horizon workplace workflows with structural, executable, and semantic grading. | Harness transfer should eventually include language variation because multilinguality compounds planning and tool-use errors. |
| 2026 | UniClawBench | Capability-driven proactive-agent benchmark with executor, supervisor, and user simulator in real-world settings. | Its model-versus-framework comparison directly reinforces the harness-effect thesis. |
| 2026 | Odysseys | Long-horizon live-web tasks with rubric grading and trajectory efficiency. | Good external target for context efficiency, source validation, and "succeed efficiently, not eventually" metrics. |
| 2026 | DeepSeek-V4 | Provider technical report with 1M context, DSML tool-call schema, interleaved thinking, DSec sandbox, trajectory logging/replay, and in-house agent harnesses for code/search/white-collar tasks. | Model providers are co-designing models with runtime surfaces; our paper can turn that industry fact into controlled harness sensitivity and transfer experiments. |
| 2026 | MC-Search | Multimodal agentic search benchmark with step-wise annotated reasoning chains, hop-wise evidence attribution, and process metrics for planning/retrieval. | Search/research slices need trace-level evidence, source, modality, and budget accounting rather than final answer only. |
| 2026 | Multi-Agent Design / MASS | Optimizes multi-agent prompts and topologies through staged prompt and topology search. | Workflow/topology optimization is an orthogonal baseline; our main experiments should fix topology when isolating harness policy. |
| 2026 | DoVer | Intervention-driven debugging for LLM multi-agent systems, validating attribution hypotheses through targeted edits and reruns. | Runtime traces should support branch, intervention, counterfactual rerun, and milestone progress metrics. |
| 2026 | Stop Wasting Your Tokens | Runtime supervisor for multi-agent systems that reduces token waste through adaptive filtering, observation purification, and proactive guidance. | Budget/routing/supervision are runtime knobs; report fixed-success token reduction and success-cost Pareto, not success alone. |
| 2026 | MAS^2 | Self-generative, self-configuring, self-rectifying multi-agent systems via generator/implementor/rectifier meta-agents. | Self-configuring MAS is a system-design neighbor; position our optimizer below or orthogonal to agent generation. |
| 2025 | MCPX KIT | Implements and analyzes 31 MCP attack methods across direct tool injection, indirect tool injection, malicious user attacks, and LLM-inherent attacks. | MCP is not a trust boundary; runtime contracts need provenance, permission, context isolation, monitoring, and unsafe-side-effect gates. |

## Emerging Paper Gap

The adjacent papers cover:

- benchmark realism
- tool/API scale
- workflow generation
- platform/toolkit construction
- GUI grounding
- trajectory evaluation
- verification
- scheduling
- bandit/workflow optimization
- environment dynamics and test-time adaptation
- clarification under underspecified tasks

The gap left for us:

> A unified, model-agnostic runtime abstraction that makes these pieces comparable, replayable, and optimizable across models and environments.

## Reviewer Objections To Prepare For

- "Is this just a framework?"  
  Answer with controlled harness-effect experiments and formal metrics.

- "Is this just AFlow/AgentSquare?"  
  Answer that they optimize workflows/agent architectures; we isolate runtime policies and test transfer across models and environment families.

- "Is this just MCP?"  
  Answer that MCP is one tool transport layer; we define contracts, verification, state, replay, and recovery above it.

- "Are gains just more compute?"  
  Answer with success-cost-latency Pareto curves and fixed-budget comparisons.

- "Does it generalize?"  
  Answer with held-out models, held-out tasks, and cross-domain evaluation.

## Immediate Reading Priorities

1. Security/monitoring/control-flow: ASB, BrowserART, Reliable Weak-to-Strong Monitoring, Control-Flow Hijacking, MCP Security Bench, ST-WebAgentBench, Decepticon, Blind-ACT, and RedTeamCUA.
2. Runtime/tool evaluation baselines: MCPMark, MCP-Bench, Tool Decathlon, tau-bench, MTU-Bench, ShortcutsBench, InfoMosaic-Bench, WALT, and EHR-ChatQA.
3. Closest optimization baselines: AFlow, AgentSquare, Multi-Agent Design/MASS, MAS^2, BOAD, In-the-Flow, Conductor, ROGA, IterResearch, Multi-View Agentic Workflow Predictor, Agent-Oriented Planning, and Interactive Speculative Planning.
4. Context/memory baselines: Agentic Context Engineering, AgentFold, MEM1, REMem, ReasoningBank, Look Back to Reason Forward, Compressed Context Memory, and AgentTrek.
5. Verification/dynamics/GUI validation: ReVeal, WebArbiter, ProRe, Process-Level Trajectory Eval, Gaia2, Real-Time Reasoning Agents, SimuHome, NetArena, OSCAR, HackWorld, and ScienceBoard.
