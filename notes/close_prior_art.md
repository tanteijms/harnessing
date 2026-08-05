# Close Prior Art Matrix

Date: 2026-08-02

This matrix is written for paper positioning. The goal is to answer reviewer questions before they arrive:

- Is this just a framework?
- Is this just workflow search?
- Is this just MCP?
- Is this just web-agent training?
- Is this just verification or memory?

## 1. Our Proposed Position

Our paper should claim:

> A harness is a model-agnostic runtime policy layer that mediates context, action representation, tool contracts, verification, recovery, scheduling, and budget. This layer is measurable, replayable, and optimizable.

So the novelty is not a single new agent algorithm. The novelty is the abstraction and measurement of the runtime layer itself.

## 2. Closest Prior Art Table

| Paper | What They Do | Why Close | Limitation Relative To Us | Our Required Differentiator |
|---|---|---|---|---|
| AgentSquare | Searches agent designs in a modular space of Planning, Reasoning, Tool Use, Memory. | Very close to automated agent design. | Optimizes high-level agent modules, not a runtime substrate with event replay, tool contracts, recovery, and scheduler policies. | Show harness policies are lower-level, model-agnostic, and transferable across model APIs and environments. |
| AFlow | Represents agentic workflows as code and searches them with MCTS. | Closest workflow-optimization baseline. | Workflow graph is the optimized object; trace/replay/contract/failure attribution are not the central object. | Compare against workflow search and show runtime policies improve fixed workflows or transfer across workflows. |
| WorkflowLLM | Trains models for workflow orchestration using large workflow data. | Strong workflow-orchestration work. | Model-side workflow generation, not runtime-side execution reliability. | Separate orchestration capability from runtime execution policy, verification, and recovery. |
| Benchmarking Agentic Workflow Generation | Evaluates generated workflows. | Direct evaluation neighbor. | Benchmarking workflow generation, not measuring harness effects across fixed models. | Define Harness Sensitivity and Harness Transfer as controlled metrics. |
| OpenHands | Open platform/runtime for software agents, with action/observation event stream and sandbox execution. | Very close as a software-agent runtime. | Platform contribution; does not primarily formalize and measure harness as hidden variable across models. | Use OpenHands as baseline/substrate, but study controlled harness variations and transfer. |
| AgentStudio | Toolkit/environment for general virtual agents with trajectory recording. | Platform/runtime neighbor. | Focuses on building/evaluating virtual agents, less on harness-effect isolation. | Show replayable traces as experimental evidence and optimization data. |
| In-the-Flow Agentic System Optimization | Optimizes a multi-module agentic system inside the live multi-turn loop. | Very close optimization paper. | Optimizes planner/system behavior for tool use; less about general harness abstraction across different environments/providers. | Position our optimizer over runtime policy knobs: context, verifier, retry, scheduler, contracts, not only planner. |
| Don't Just Fine-tune the Agent, Tune the Environment | Uses curriculum, environment augmentation, and fine-grained progress rewards for data-scarce multi-turn tool-use training. | Very close because it shifts improvement from model weights to the surrounding environment. | Training paradigm over augmented environments, not a general runtime disclosure/replay/transfer study for frozen models. | Separate environment-interface tuning from harness-policy tuning; run frozen-model experiments where environment remains fixed while harness varies. |
| Agentic Context Engineering | Evolves contexts as structured playbooks using Generator/Reflector/Curator, delta updates, and grow-and-refine. | Directly overlaps with context compiler and memory. | Context adaptation is the method; does not formalize full runtime policy including tool contracts, verification, recovery, scheduling, and transfer. | Treat ACE-style context evolution as one context policy baseline inside H2/H4, then ablate interactions with contracts/verifiers/recovery. |
| Agent Data Protocol | Standardizes diverse agent datasets into trajectory/action/observation schemas for SFT. | Close to our replay trace schema. | Training-data interlingua, not runtime event sourcing or controlled harness-effect measurement. | Make our trace ADP-compatible where possible but add policy provenance, contracts, state hashes, verifier/recovery events, and replay/branch semantics. |
| Aegis | Generates labeled multi-agent error trajectories by injecting context-aware faults into successful runs. | Close to failure taxonomy and attribution. | Focuses on multi-agent error attribution data, not runtime policies that prevent/recover from failures. | Use fault injection and attribution as evaluation tools for harness recovery; show attribution improves repair decisions. |
| AgenTracer | Builds failure-attribution datasets via counterfactual replay and programmed fault injection and trains a tracer. | Directly close to trace-level diagnosis and replay. | Attributor model for multi-agent failure localization, not a universal harness abstraction. | Add responsibility labels to traces and connect them to runtime recovery/optimization; compare against post-hoc tracing. |
| BOAD | Discovers hierarchical SWE agents via bandit optimization. | Shows bandits work for costly SWE agent design. | Focuses on sub-agent discovery for SWE. | Use bandit framing for harness knobs and show cross-domain transfer beyond SWE. |
| MCP-Bench | Benchmarks MCP tool-use across 28 servers and 250 tools. | Close to tool-runtime ecosystem. | Benchmark, not a runtime/harness method; MCP protocol itself is not enough. | Treat MCP as one backend; define tool contracts, postconditions, replay, and recovery above MCP. |
| Tool Decathlon | Realistic long-horizon benchmark with 32 apps, 604 tools, 108 tasks. | Strong benchmark realism reference. | Benchmark contribution, not harness optimization. | Use similar realism standards and show harness policies improve low-saturation tasks. |
| ShortcutsBench | Large-scale benchmark for API-based agents using real Apple Shortcuts APIs and human-annotated action sequences. | Close to tool contracts and clarification because it evaluates API selection, parameter filling, and whether agents request missing input. | Benchmark/evaluation paper, not a runtime contract method. | Use its failure dimensions to define contract and clarification metrics: missing preconditions, parameter provenance, user/system input requests. |
| MTU-Bench | Multi-granularity tool-use benchmark. | Useful tool-use decomposition. | Evaluation taxonomy, not runtime system. | Use its dimensions to evaluate retrieval, invocation, argument filling, and trajectory success inside our harness. |
| tau-bench | Tool-agent-user benchmark with domain policies and pass^k reliability. | Strong reliability/user-interaction reference. | Domain benchmark, not generic harness abstraction. | Add pass^k-style reliability to harness evaluation and show recovery/clarification policies improve it. |
| WebArena | Realistic reproducible web environment. | Canonical web-agent benchmark. | Environment/evaluation paper. | Use WebArena-style functional correctness to evaluate runtime policies. |
| WebRL | Online curriculum RL for open web agents. | Strong training-time web-agent improvement. | Trains model policy; not model-agnostic runtime policy. | Show harness optimization can improve frozen models and can complement training. |
| Web Agents with World Models | Uses learned world models to simulate web action outcomes. | Close to environment dynamics and planning. | Learns environment model for web agents specifically. | Generalize environment dynamics as one runtime module; evaluate whether lightweight in-context/world-state policies transfer beyond web. |
| ViMo | Builds a generative visual GUI world model for app agents and uses it for action outcome prediction. | Close to environment dynamics in GUI settings. | World model contribution, not runtime policy. | Treat world models as optional dynamics backends selected by cost/risk-aware harness policy. |
| WorldGym | Uses video world models as environments for policy evaluation. | Close to replay/simulation and lower-cost evaluation. | Focuses on robot policy evaluation, not LLM-agent runtime. | Consider simulated replay as an appendix/stretched evaluation backend, calibrated against real tool environments. |
| Test-Time Adaptation for LLM Agents | Uses deployment-time interaction for syntactic alignment and dynamics grounding. | Very close to adaptive runtime behavior. | Adapts model behavior/environment understanding, not a full harness decomposition. | Include test-time adaptation as one harness policy family, compare against our trace-driven policy optimizer. |
| Flash-Searcher | DAG-based parallel execution for faster web/search agents. | Close scheduler/runtime efficiency paper. | Optimizes a specific parallel web-search framework. | Make scheduling one pluggable harness policy and show cost-latency-success Pareto gains. |
| ReVeal | Multi-turn code-agent self-verification. | Close verification/recovery paper. | Verification is the central trained capability for code agents. | Treat verification as an explicit runtime contract and compare learned/self/environment verifiers. |
| WebArbiter | Builds a reasoning process reward model and benchmark for web-agent step preferences. | Close to verifier/process reward modules. | Learned reward model for web actions, not a full runtime. | Include learned PRMs as verifier policies; evaluate calibration, invocation frequency, and downstream recovery impact. |
| ProRe | Proactive GUI reward system with reasoner-actor state probing. | Close to active verification. | GUI-specific reward mechanism. | Generalize probing as a verifier policy and measure utility per probe/cost across non-GUI tasks too. |
| Process-Level Trajectory Eval | Diagnoses environment-configuration failures in SWE agents. | Close to trace-level evaluation. | Benchmark/diagnosis, not runtime optimization. | Use trajectory labels to drive harness repair/optimization, not just analyze failures. |
| Ambig-SWE | Studies underspecified SWE tasks and clarification behavior. | Close to ask-user/recovery policy. | Specific ambiguity benchmark. | Make clarification a runtime action with threshold policies and evaluate across tasks. |
| OrchestrationBench | Separates workflow planning from constraint-aware tool execution across 17 domains and nearly 100 tools. | Close evaluation decomposition for agent orchestration. | Benchmark does not optimize a runtime layer or compare harness transfer. | Use its planning/execution separation to report harness effects by subcomponent. |
| TRAJECT-Bench | Evaluates fine-grained tool-use trajectories with selection, arguments, dependencies, and ordering. | Close to trace-level tool evaluation. | Benchmarking paper, not a runtime policy or contract system. | Use trajectory-aware metrics inside our replay schema and show runtime policies change these metrics. |
| OSWorld-MCP | Evaluates hybrid GUI and MCP tool invocation in computer-use agents. | Close to action-interface and MCP evaluation. | Benchmark focuses on measuring tool invocation, not universal action IR or runtime optimization. | Provide adapters that normalize GUI/API/MCP actions and fairly compare execution paths. |
| AgentFold | Learns proactive context folding for long-horizon web agents. | Close to context policy. | Specialized web-agent method, not a general harness decomposition. | Treat folding/summarization/retrieval as pluggable context policies and test across domains. |
| Speculative Actions | Uses speculative execution to reduce agent latency with lossless commit checks. | Close to scheduler/runtime efficiency. | Focuses on action speculation rather than the full harness layer. | Include speculation as one scheduler policy with contracts, rollback, and verifier-gated commits. |
| Dynamic Speculative Agent Planning | Learns dynamic speculation depth with online RL for lossless agent acceleration under cost-latency tradeoffs. | Close to scheduler policy optimization. | Scheduler-only method. | Use as a scheduler baseline; our H4 searches scheduler together with context/verifier/recovery/contracts. |
| ResiliBench | Systematically injects tool failures and flawed workflow instructions. | Close to robustness under stochastic environments. | Benchmark, not a harness mechanism. | Use stochastic tool reliability as a primary evaluation dimension for recovery policies. |
| WALT | Discovers high-level website-provided tools with schemas, validation, URL promotion, and fallback execution. | Very close to tool abstraction and contract registry. | Web-specific tool discovery method; not model/harness sensitivity study. | Support discovered tools as contracts, but compare discovered-tools-only against contract-aware runtime policy and transfer. |
| LongHorizonUI | GUI agent framework with enhanced perception, reflection decider, compensatory executor, monitoring, and rollback. | Close because it bundles several harness modules in GUI domain. | Framework optimized for GUI long-horizon tasks, not a controlled cross-domain harness-effect paper. | If GUI is used, compare as a strong baseline; otherwise cite as evidence that recovery/executor policies matter. |
| VPI-Bench | Visual prompt injection benchmark for CUAs/BUAs with fine-grained behavior traces. | Close to runtime safety and instruction hierarchy. | Security benchmark, not harness mechanism. | Add observation provenance, trusted/untrusted instruction hierarchy, and permission events to the trace schema. |
| RedTeamCUA | Hybrid VM + web sandbox and RTC-Bench for indirect prompt injection in computer-use agents. | Close to security-aware environment/harness evaluation. | Adversarial benchmark/sandbox. | Use as stretch safety evaluation; main paper should at least expose permission/provenance hooks. |
| VitaBench | Real-world application benchmark with 66 tools, ambiguous instructions, multi-turn user intent, and sliding-window rubrics. | Close to tool-user interaction and clarification. | Benchmark contribution, not runtime system. | Use as external validity target for clarification and user-state policies after core SWE/tool pilot works. |
| WebDS | End-to-end web-based data science benchmark with live/dockerized websites and fine-grained evaluation. | Close to realistic cross-domain agent evaluation. | Benchmark, not harness optimization. | Consider as a third evaluation family for transfer once SWE and tool/web runtime are stable. |
| Gaia2 | Benchmarks LLM agents in dynamic and asynchronous environments with action-level write verifiers. | Very close to runtime because environment state evolves independently of model actions. | Benchmark/environment contribution, not a general harness-policy optimization study. | Add observation freshness, temporal verification, and asynchronous scheduler metrics; use a small slice as dynamic-environment validation. |
| Real-Time Reasoning Agents | Formulates real-time reasoning and proposes AgileThinker, combining reactive and planning threads. | Close to scheduler/runtime design under latency pressure. | Studies a real-time reasoning architecture rather than a general harness decomposition. | Treat reactive/planning scheduling as one runtime knob and measure success-cost-latency tradeoffs under fixed budget. |
| SimuHome | Smart-home simulator and benchmark with temporal effects, infeasible requests, and workflow scheduling. | Close to dynamics, scheduling, and action pre-validation. | Benchmark/simulator, not cross-model harness-policy transfer. | Use as optional temporal-policy validation; keep main paper on SWE/web/tool until runtime is stable. |
| NetArena | Dynamic benchmark generation for network automation with correctness, safety, and latency checks in emulators. | Close to high-stakes tool contracts and dynamic task generation. | Benchmark generation framework, not harness mechanism. | Use its state verifier and safety/latency framing to justify contract prechecks, rollback, and statistically reliable repeated runs. |
| ST-WebAgentBench | Adds safety/trust policies, Completion Under Policy, Risk Ratio, and modality challenge to web-agent evaluation. | Directly pressures our evaluation metrics. | Safety/trust benchmark, not a universal runtime. | Include policy-aware success and policy-compliance events in traces; run a small safety/provenance ablation if possible. |
| Decepticon / Dark Patterns | Shows dark UI patterns can steer web agents toward malicious outcomes. | Close to observation trust and adversarial environment handling. | Benchmark/threat study rather than runtime abstraction. | Treat web observations as untrusted; add provenance labels, consent gates, and side-effect verification. |
| Blind-ACT / Blind Goal-Directedness | Shows CUAs blindly pursue unsafe, infeasible, ambiguous, or contradictory goals. | Close to stop/refusal and clarification policy. | Safety benchmark for computer-use agents, not a harness optimizer. | Add uncertainty gates, infeasible-task detection, and verifier-gated side effects; use as stretch safety validation. |
| ROGA | Uses active world modeling, persistent symbolic memory, and dynamic tool/capability evolution for office agents. | Close because it bundles tool generation, memory, and dynamics. | Office-agent framework and tool-generation paradigm, not fixed-workflow harness sensitivity. | Treat generated tools as contract inputs and compare against runtime policies under fixed tools/workflow. |
| InfoMosaic-Bench | Evaluates multi-source information seeking over web plus domain-specific MCP tools. | Close to tool provenance and source composition. | Benchmark contribution, not runtime method. | Add source provenance, cross-source dependency events, and source-validation metrics; use as retrieval/tool stress test. |
| EHR-ChatQA | Benchmarks EHR database agents across clarification, value mismatch, SQL execution, and trace validation. | Close to clarification plus tool contracts in high-stakes structured data. | Domain-specific benchmark. | Use as optional high-stakes validation for clarification answerability, value-resolution tools, and execution-grounded verification. |
| WideSearch | Benchmarks broad, large-scale information collection with objectively verifiable atomic facts. | Close to research-agent reliability and source coverage. | Benchmark for information seeking, not harness optimization. | Use source validation and coverage metrics for the web/research slice; do not make broad search the whole paper. |
| Go-Browse | Collects web-agent data through structured graph exploration and trains smaller web agents. | Close to exploration and dynamics grounding. | Data-generation/training method, not frozen-model runtime. | Compare proactive probing as a harness dynamics policy while keeping model weights fixed. |
| IterResearch | Uses iterative workspace reconstruction and efficiency-aware policy optimization for long-horizon deep research. | Very close to context/compiler and research-agent runtime. | Trained paradigm for deep research, not general cross-domain harness policy. | Treat workspace reconstruction as a context-policy baseline and show transfer beyond research QA. |
| MEM1 | Trains agents to consolidate memory into near-constant context across long horizons. | Close to context efficiency and memory policy. | Model-side RL memory consolidation. | Compare against runtime-side context compiler under frozen models and report context efficiency. |
| REMem | Builds time-aware episodic memory graphs and agentic retrieval tools for memory reasoning. | Close to event-sourced trace memory. | Memory architecture, not full harness policy. | Use episodic graph retrieval as a context-memory baseline; keep verification/recovery/scheduler interactions central. |
| ReasoningBank | Distills reusable reasoning strategies from successful and failed experiences, with memory-aware test-time scaling. | Close to trace-derived self-improvement. | Memory/self-evolution method rather than controlled harness-effect measurement. | Separate trace memory from policy optimization and show cross-model/task transfer without changing model weights. |
| Look Back to Reason Forward | Adds callback/revisitable memory and dense rewards for long-context agents. | Close to context revisit/retrieval policy. | Long-context memory training method. | Treat callback retrieval as a context policy and compare to event-log replay/retrieval in H2/H4. |
| HiPRAG | Uses hierarchical process rewards to reduce over-search and under-search in agentic RAG. | Close to process-level verifier policy. | Training method for RAG search behavior. | Include over/under-search diagnostics and learned process rewards as verifier baselines, but optimize invocation/recovery at runtime. |
| Conductor | Trains a small model to orchestrate worker LLMs and communication topologies through RL. | Very close to workflow/orchestration optimization. | Optimizes multi-agent workflow/coordination, not the lower runtime layer. | Compare as a workflow-level baseline; show harness policies improve or stabilize fixed orchestration strategies. |
| Kimi-Dev | Uses agentless SWE training as a skill prior and adapts to SWE-agent trajectories. | Close to SWE-agent performance claims. | Model-side skill prior and training recipe, not harness runtime. | Keep fixed-model controls and report gains separately from model-specific SWE training. |
| Multi-View Agentic Workflow Predictor | Predicts workflow success from code, prompt, and interaction graph views. | Close to reducing the cost of agent-system optimization. | Predicts workflow quality, not runtime-policy transfer. | Use as inspiration for trace-derived policy predictors, but keep the optimized object as harness knobs. |
| General AgentBench | Builds a unified general-agent benchmark and studies sequential/parallel test-time scaling. | Close to fixed-budget, multi-domain evaluation. | Benchmark/scaling study, not harness abstraction. | Use as evidence that naive scaling is insufficient; report fixed-budget Pareto and verifier-gated scaling. |
| AgentEscapeBench | Evaluates tool-grounded reasoning through hidden state and long-range DAG dependencies. | Close to trace memory, dependency tracking, and deterministic tool verification. | Benchmark contribution. | Add dependency propagation and intermediate-result grounding to trace metrics. |
| FinMCP-Bench | Benchmarks financial LLM agents over real MCP tools in single-tool, multi-tool, and multi-turn tasks. | Close to MCP plus high-stakes tool-use evaluation. | Domain benchmark, not runtime method. | Use as external support for tool contracts, provenance, and policy compliance above MCP. |
| PolyWorkBench | Benchmarks multilingual long-horizon workplace workflows. | Close to transfer and robustness under language variation. | Benchmark contribution. | Treat multilinguality as a future transfer axis after core cross-model/task transfer. |
| UniClawBench | Capability-driven proactive-agent benchmark with executor, supervisor, and user simulator; reports framework choice can dominate model choice. | Very close support for harness hidden-variable claims. | Benchmark/evaluation study rather than a harness optimizer. | Cite as external evidence, then provide controlled harness-sensitivity and transfer experiments. |
| Odysseys | Benchmarks long-horizon live-web workflows with rubric grading and trajectory efficiency. | Close to realistic web-agent evaluation and efficiency metrics. | Benchmark contribution. | Use trajectory efficiency and rubric-based partial credit as web/research metrics, but keep runtime policy central. |
| Agent Security Bench | Formalizes attacks and defenses in LLM agents across prompts, tools, memory, and planning. | Directly close to runtime security and defense policy. | Benchmark/security evaluation paper, not harness optimization. | Add defense-policy events, trust labels, attack-stage labels, and utility-security metrics to the trace. |
| BrowserART | Red-teams browser agents and shows chat-level safety refusal does not transfer to browser execution. | Very close to browser/tool runtime safety. | Safety benchmark, not a general runtime method. | Enforce safety at runtime through permission gates, untrusted observations, refusal policy, and side-effect verification. |
| Reliable Weak-to-Strong Monitoring | Stress-tests monitor scaffoldings for covert misbehavior in tool-calling and CUA environments. | Close to monitoring/oversight module. | Monitoring-specific paper. | Treat monitor invocation, summarization, escalation, and thresholds as harness-policy knobs with TPR/FPR metrics. |
| Control-Flow Hijacking Defenses | Demonstrates multi-agent control-flow hijacking and proposes ControlValve with permitted control-flow graphs and least privilege. | Very close to runtime control-flow enforcement. | Security mechanism for multi-agent systems, not general harness study. | Add control-flow integrity and least-privilege policies to the runtime, especially for multi-agent or subagent workflows. |
| MCPMark | Stress-tests realistic MCP usage with CRUD operations, initial states, and programmatic verifiers. | Directly close to MCP/task evaluation. | Benchmark, not harness. | Use it to show MCP still needs contracts, verification, state tracking, and recovery above the protocol. |
| MCPX KIT | Builds a unified MCP exploit toolkit with 31 attack types and analyzes tool-description, shared-context, file-operation, and tool-return vulnerabilities. | Very close to MCP runtime safety. | Security analysis toolkit, not a general harness optimizer. | Add provenance, permission, isolation, monitoring, and unsafe-side-effect gates above MCP; report utility-security tradeoffs. |
| OSCAR | Uses state-aware reasoning, state-machine execution, and re-planning for OS/GUI control. | Close to GUI/OS runtime loops. | Agent framework focused on GUI/OS control. | Treat state machines and replanning as harness modules; cite as GUI/OS baseline if we include CUA tasks. |
| Interactive Speculative Planning | Improves agent efficiency through speculative planning and user interruption. | Close to scheduler and user-interaction policy. | Human-centered planning method, not full harness. | Include speculation/interruption as scheduler knobs and report latency plus user-burden tradeoffs. |
| Agent-Oriented Planning | Optimizes decomposition/allocation for multi-agent systems using solvability, completeness, and non-redundancy. | Close to workflow/orchestration. | Workflow-level method. | Compare as orchestration prior; keep our contribution at fixed-workflow runtime policy. |
| CycleQD Agent Skill Acquisition | Trains/merges models to acquire agent skills across AgentBench domains. | Close because it improves agent scores. | Model-side skill acquisition, not runtime. | Use frozen-model controls to separate model skill gains from harness gains. |
| ToolACE-MT | Generates multi-turn tool-agent dialogues with offline verification. | Close to trace/data generation. | Data-generation method. | Make runtime traces exportable to training data but preserve runtime-only fields: contracts, monitors, recovery, budgets, and policy decisions. |

## 3. Direct Harness Prior Art Outside ICLR

These are not ICLR proceedings papers, but they are dangerous because they use the same vocabulary.

| Paper | What They Do | Why Dangerous | Our Required Differentiator |
|---|---|---|---|
| AI Harness Engineering | Formalizes a software-agent harness with responsibilities such as context selection, tool access, task state, observability, failure attribution, verification, permissions, entropy auditing, and intervention recording. | It already claims harness as a research object. | Move from framework/protocol to measured runtime policy: cross-model, cross-domain, optimization, Action IR, tool contracts, and transfer experiments. |
| Scaffold Effect in Coding Agents | Holds model fixed and varies Goose/OpenCode/OpenHands-SDK on Terminal-Bench Pro; reports large efficiency gaps and replicated failure fingerprints. | It directly validates "harness is a hidden variable." | Generalize beyond coding leaderboards; introduce formal metrics, replayable traces, contracts, and trace-driven policy optimization. |
| LLM-as-Code | Argues the program should own deterministic control flow while LLMs are callable components. | It challenges any LLM-led runtime loop. | Agree where appropriate: our harness owns control flow, but exposes tunable runtime policies and works over diverse tools/environments. |
| Code as Agent Harness | Survey view of code as executable, verifiable, stateful agent infrastructure. | It may make "code/harness" seem already surveyed. | Our contribution is empirical and operational: benchmarks, metrics, traces, and optimizer. |
| OpenDev terminal harness report | Describes a terminal-native coding agent with model routing, safety layers, lazy MCP tool discovery, context compaction, memory, and reminders. | It captures much of the engineering design space. | Avoid engineering-report framing; use OpenDev-like systems as inspiration/baselines, not as the paper claim. |
| SIGIL | Compiles prose skills into typed harnesses via AG-IR and reports stronger step execution than prose. | Very close to typed harness / IR framing. | We need runtime-policy optimization and transfer, not only compilation of skill specs into executable harnesses. |
| Sema Code | Decouples the coding agent engine from clients into embeddable infrastructure with multi-tenant isolation, adaptive context compression, scheduling, permissions, and ecosystem integration. | Strong product-grade harness platform prior art. | Focus on scientific measurement and policy optimization, not another embeddable engine architecture. |
| Dive into Claude Code | Source-level analysis of Claude Code’s while-loop, permission system, compaction, MCP/plugins/skills/hooks, and subagents. | Shows that industrial harnesses already occupy most of the system complexity. | Make the paper about controlled runtime variables and transfer, not design archaeology of one product. |
| DeepSeek-V4 | Technical report for a provider model line with 1M-token context, DSML tool-call schema, interleaved thinking, DSec sandbox infrastructure, trajectory logging/replay, and in-house code/search/white-collar harnesses. | It shows model providers now co-design model, context, tools, sandbox, and harness evaluation. | Model technical report, not a controlled harness paper. | Use as motivation and model-family target; our contribution is measuring harness sensitivity/transfer under fixed models and fixed budgets. |

## 4. Positioning Sentence By Cluster

### Against workflow search

AgentSquare and AFlow optimize how an agent is composed. We optimize how an agent is run.

Workflow search changes the agent architecture or workflow graph. Harness optimization changes runtime policies that mediate model outputs, tool contracts, context, verification, recovery, and scheduling. A workflow can run inside our harness; our claim is that changing the harness while holding the workflow fixed materially changes outcomes.

### Against platforms

OpenHands and AgentStudio show that runtime abstractions are useful. But a platform paper asks "can we build a useful environment for agents?" Our paper asks "how much of agent performance comes from this hidden runtime layer, and can we optimize it in a model-agnostic way?"

### Against MCP/tool benchmarks

MCP-Bench and Tool Decathlon show that real tool ecosystems are complex. They do not solve the question of how a runtime should select tools, validate arguments, manage postconditions, recover after tool failures, and replay traces across models.

### Against web-agent training

WebRL trains open LLMs to become stronger web agents. Our runtime should improve frozen models and also be compatible with trained models. This distinction matters experimentally: fixed model, fixed budget, varied harness.

### Against world models/test-time adaptation

World-model and test-time-adaptation papers address environment dynamics. We should include this as one module of the harness, but our scope is broader: syntax adaptation, context compilation, contracts, verification, recovery, scheduling, and budget.

### Against verification-only papers

ReVeal shows verification is powerful. Our question is when, how, and with what cost a runtime should invoke verification, and how verification results should trigger recovery.

## 5. Must-Have Controlled Experiments

### Experiment 1: Fixed model, varied harness

Purpose: prove the harness is a hidden variable.

Control:

- same model
- same tasks
- same budget
- same tool backend

Vary:

- context policy
- verification policy
- recovery policy
- scheduler
- clarification policy

Report:

- success
- pass^k reliability
- cost
- latency
- invalid actions
- tool failures
- recovery success
- failure type distribution

### Experiment 2: Fixed harness, varied model

Purpose: prove model-agnostic runtime transfer.

Use:

- GPT/Claude-like frontier model
- DeepSeek model
- Qwen/open model
- smaller open model

Claim:

The same harness policy stabilizes behavior across models and reduces provider-specific tool/runtime brittleness.

### Experiment 3: Optimize on source, test on target

Purpose: prove harness transfer.

Train/tune:

- on source tasks
- with source model

Test:

- held-out tasks
- held-out model
- held-out environment family

Compare:

- hand-written harness
- AFlow/AgentSquare-style optimized workflow if feasible
- our trace-optimized harness

### Experiment 4: Runtime policy ablation

Purpose: show the gains are not a bag of tricks.

Ablate:

- no tool contracts
- no verifier
- no recovery
- no context compiler
- no replay memory
- no scheduler
- no clarification policy

### Experiment 5: Pareto comparison

Purpose: answer "is it just more compute?"

Plot:

- success vs cost
- success vs latency
- success vs number of tool calls
- reliability vs cost

## 6. What Would Be Weak

Weak version:

- "We built a general agent framework."
- "It supports many tools."
- "It works on some demos."
- "It has better prompts."

Strong version:

- "We isolate the harness variable."
- "We define replayable runtime traces."
- "We measure harness sensitivity and transfer."
- "We optimize runtime policies from traces."
- "We show gains under fixed budget and held-out models/tasks."

## 7. Reviewer Risk Register

| Risk | Likely Reviewer Objection | Preemptive Response |
|---|---|---|
| Too engineering-heavy | This is just a system. | Formalize harness, define metrics, run controlled experiments, release traces. |
| Not novel vs AFlow/AgentSquare | Workflow search already exists. | Compare directly; emphasize runtime policy vs workflow graph and fixed-workflow harness ablations. |
| Not novel vs OpenHands | Agent runtime platforms exist. | Use platform as baseline/substrate; show hidden-variable measurement and transfer. |
| Not novel vs MCP | Tool protocols exist. | MCP is backend; contracts/replay/recovery/scheduling are above protocol. |
| Not novel vs harness/scaffold papers | Harness hidden-variable framing already exists. | Show cross-domain runtime-policy optimization and transfer, not only coding harness evaluation or conceptual decomposition. |
| Gains from more compute | More retries/tools improve success. | Fixed-budget experiments and Pareto curves. |
| Overfitting to one benchmark | Harness tuned to SWE/Web. | Use at least three task families and held-out tasks. |
| Model-specific tuning | Works only for one model. | Cross-model transfer and source-model to target-model experiments. |
| Evaluation unreliable | LLM judge issues. | Prefer execution-grounded verifiers; use LLM judge only for process labels with calibration. |

## 8. Suggested Paper Title Variants

- The Harness Effect: Measuring and Optimizing Runtime Policies for LLM Agents
- Harness as Runtime: A Model-Agnostic Substrate for Reliable LLM Agents
- Stop Hiding the Harness: Disentangling Model Capability from Agent Runtime Design
- Runtime Matters: Trace-Driven Harness Optimization for LLM Agents

## 9. Short Abstract Draft

LLM-agent performance is commonly attributed to model capability, but practical agents depend on an external harness that controls context construction, tool invocation, verification, recovery, scheduling, and budget. This harness is rarely disclosed or varied systematically, making agent comparisons difficult to interpret. We formalize the harness as a model-agnostic runtime policy layer and introduce replayable execution traces, tool contracts, and metrics for harness sensitivity and harness transfer. We then optimize harness policies from traces under fixed model and budget constraints. Across software engineering, web navigation, and tool-agent-user tasks, controlled experiments show that harness choice substantially changes success, cost, latency, and failure modes, and that trace-optimized harness policies transfer across model families and task distributions. Our results suggest that harness design should be treated as a first-class scientific variable in agent research.
