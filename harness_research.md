# Harness Research Notes

Assumption: "dpsk" means DeepSeek.

## 1. DeepSeek public signals

- DeepSeek docs already integrate with terminal coding tools like Claude Code, OpenCode, and OpenClaw: [DeepSeek Coding Agents](https://api-docs.deepseek.com/guides/coding_agents/)
- DeepSeek hiring publicly lists `Agent Harness` and `Agent Infra` roles: [DeepSeek Talent](https://talent.deepseek.com/)
- My read: DeepSeek is moving toward a model-plus-runtime stack, not just a model endpoint.

## 2. Historical spine

- [SWE-agent](https://arxiv.org/abs/2405.15793) frames the agent-computer interface as a software-engineering problem.
- [The OpenHands Software Agent SDK: A Composable and Extensible Foundation for Production Agents](https://arxiv.org/abs/2511.03690) describes a composable, model-agnostic, event-sourced agent runtime.
- OpenAI engineering posts make harness design feel like first-class product architecture:
  - [Harness engineering: Leveraging Codex in an agent-first world](https://openai.com/index/harness-engineering/)
  - [Unlocking the Codex harness](https://openai.com/index/unlocking-the-codex-harness/)
  - [Unrolling the Codex agent loop](https://openai.com/index/unrolling-the-codex-agent-loop/)

## 3. Definitions and framing

- [What makes a harness a harness: necessary and sufficient conditions for an agent harness](https://arxiv.org/abs/2606.10106) gives the cleanest boundary claim I found.
- [Agent harness for large language model agents: a survey](https://www.preprints.org/manuscript/202604.0428/v3) is the most direct survey-level definition.
- [Harness engineering for language agents: The harness layer as control, agency, and runtime](https://www.preprints.org/manuscript/202603.1756) treats harness as the control layer, not just glue code.
- [Natural-Language Agent Harnesses](https://arxiv.org/abs/2603.25723) externalizes harness policy into editable natural language executed by a shared runtime.
- [From Question Answering to Task Completion: A Survey on Agent System and Harness Design](https://arxiv.org/html/2606.20683v1) is the broadest recent map of the whole stack.

## 4. Runtime / substrate papers

- [Code as Agent Harness Toward Executable, Verifiable, and Stateful LLM Agents](https://arxiv.org/abs/2605.18747) treats code itself as the harness substrate for state, verification, and coordination.
- [MUSE: A Unified Agentic Harness for MLLMs](https://arxiv.org/abs/2606.03005) is close to your "universal runtime" intuition.
- [A Composable, Adaptive, and Evolvable Agent Harness Foundry (HarnessX)](https://arxiv.org/abs/2606.14249) pushes the runtime toward a foundry-like substrate.
- [Architectural Design Decisions in AI Agent Harnesses](https://arxiv.org/abs/2604.18071) is useful for mapping recurring non-LLM engineering decisions.
- [Agentic Routing: The Harness-Native Data Flywheel](https://arxiv.org/abs/2607.11399) reframes routing as a harness-conditioned model-selection problem.
- [From Model Scaling to System Scaling: Scaling the Harness in Agentic AI](https://arxiv.org/abs/2605.26112) argues that system scaling is the next bottleneck.
- [CLI-Anything: Towards Agent-Native Computer Use](https://arxiv.org/abs/2606.03854) argues for stateful CLI contracts that delegate truth to the real application.

## 5. Harness optimization, repair, and evolution

- [Adaptive Auto-Harness: Sustained Self-Improvement for Agentic System Deployment on Open-Ended Task Streams](https://arxiv.org/abs/2606.01770) is the best match for deployment-time adaptation and solve-time routing.
- [AutoHarness: Improving LLM Agents by Automatically Synthesizing a Code Harness](https://arxiv.org/abs/2603.14908) turns harness synthesis into an optimization problem.
- [Meta-Harness: End-to-End Optimization of Model Harnesses](https://arxiv.org/abs/2603.28052) searches over harness code itself.
- [Agentic Harness Engineering: Observability-Driven Automatic Evolution of Coding-Agent Harnesses](https://arxiv.org/abs/2604.25850) shows observability-driven harness evolution can improve coding agents.
- [HarnessFix: From Failed Trajectories to Reliable LLM Agents: Diagnosing and Repairing Harness Flaws](https://arxiv.org/abs/2606.06324) focuses on repair.
- [MemoHarness: Agent Harnesses That Learn from Experience](https://arxiv.org/abs/2607.14159) learns from prior executions.
- [Self-Harness: Harnesses That Improve Themselves](https://arxiv.org/abs/2606.09498) is a direct self-improvement line.
- [Co-Harness: Co-Evolving Harnesses and Model Weights for LLM Agents](https://arxiv.org/abs/2607.22688) suggests joint evolution of policy and harness.
- [Living-Harness: An Interactive-Agent Evolver](https://arxiv.org/abs/2607.26598) treats harnesses as live editable systems.
- [Self-Evolving Agent Harnesses via Gated Semantic Quality-Diversity](https://arxiv.org/abs/2607.13683) is the cleanest quality-diversity line I found.

## 6. Evaluation and methodology

- [Don't Blame the Large Language Model: How Agent Harness Evolution Shapes Coding Agent Quality](https://arxiv.org/abs/2607.03691) isolates fixed-model / varied-harness effects across 35 sequential releases.
- [The Scaffold Effect in Coding Agents: Harness Choice as a Hidden Variable in Coding-Agent Evaluation](https://arxiv.org/abs/2607.22585) is the key evaluation warning.
- [Stop Comparing LLM Agents Without Disclosing the Harness](https://arxiv.org/abs/2606.29472) makes the disclosure argument directly.
- [Measuring Harness Effects across Models in Realistic Agent Workflows](https://arxiv.org/abs/2607.22145) is the closest thing to a harness-effects benchmark paper.
- [From Prompts to Contracts: Harness Engineering for Auditable Enterprise LLM Agents](https://arxiv.org/abs/2607.08028) shows how code-owned constraints can replace prompt-only control.
- [A Control-Theoretic View of Harness Policies for Frozen LLM Agents](https://arxiv.org/abs/2605.13357) gives a clean formal lens.

## 7. What seems true now

- Harness is a first-class runtime object.
- The important axes are tools, context, state, lifecycle, verification, permissions, tracing, and recovery.
- Final task success is not enough; cost, latency, retries, and failure shape matter.
- Harness choice is a hidden variable in agent evaluation.
- A model-agnostic runtime is still an open research problem, not a solved engineering detail.

## 8. Best thesis direction for your project

Your idea is strongest if framed as:

> A universal agent runtime / harness layer that isolates model choice from execution policy, state, verification, and recovery.

That gives you a clean research claim:

- same model, different harness -> large behavior changes
- same harness, different model -> smoother transfer
- learned or declarative harness policies can beat hand-written ones

This is much stronger than "we built a general wrapper".

## 9. Likely contributions

- A formal runtime abstraction for agent harnesses.
- A portable harness implementation across multiple model providers.
- A trace format for replay, diagnosis, and repair.
- A benchmark showing harness choice materially changes cost and success.
- A learned or search-based method for adapting harness policy from execution traces.

## 10. Suggested reading order

1. `What makes a harness a harness`
2. `Agent harness for large language model agents: a survey`
3. `Natural-Language Agent Harnesses`
4. `Harness engineering for language agents`
5. `Code as Agent Harness`
6. `Don't Blame the Large Language Model`
7. `The Scaffold Effect in Coding Agents`
8. `MUSE`
9. `A Composable, Adaptive, and Evolvable Agent Harness Foundry`
10. `AutoHarness`
11. `Meta-Harness`
12. `Agentic Harness Engineering`
13. `Adaptive Auto-Harness`
14. `Co-Harness`
15. `HarnessFix`
