# Workflow / Memory 近读与 Harness 设计边界

日期：2026-08-02

## 1. 为什么这组论文重要

这组论文会直接影响我们怎么定义贡献边界。现在 agent 方向至少有两条很热的近邻路线：

- workflow search：自动搜索 agent 的模块组合、prompt、control-flow、multi-agent graph。
- memory / context：让 agent 在长任务中压缩、折叠、检索、重建工作区，避免 append-only history 失控。

如果我们的论文写成“通用 runtime 里有 planning、reasoning、tool、memory”，会非常容易撞上 AFlow、AgentSquare、AgentFold、MEM1、IterResearch、ReasoningBank。更稳的边界是：

> 固定 workflow，把 context/memory、tool contract、verification、recovery、scheduler、安全等都视为 harness policy knobs，并研究它们的 sensitivity、transfer 和 trace-driven optimization。

## 2. Workflow Search 方向

### AFlow

AFlow 把 agentic workflow optimization 形式化成 code-represented workflow search。workflow 由 LLM-invoking nodes 和 edges 构成，用 Monte Carlo Tree Search 迭代修改代码、利用执行反馈提升表现。

对我们的启发：

- 它证明 workflow 本身确实是重要变量。
- 它已经覆盖“自动生成/优化 workflow”的核心叙事。
- 我们不应该把主贡献写成 workflow search。

我们的边界：

- AFlow 改 workflow graph。
- 我们固定 workflow graph，改 runtime policy。
- AFlow 的 evaluation feedback 是 workflow search 的反馈；我们的 trace feedback 是 runtime policy 的反馈。

### AgentSquare

AgentSquare 提出 Modularized LLM Agent Search，把 agent 设计空间抽象成 Planning、Reasoning、Tool Use、Memory 四类模块，并通过 module evolution / recombination 搜索更好的 agent 设计。它还用 performance predictor 跳过不 promising 的 agent designs。

对我们的启发：

- reviewer 可能会问：你们是不是 AgentSquare 的 runtime 版本？
- 它的模块空间正好覆盖 planning / reasoning / tool / memory，和“通用 agent framework”非常接近。

我们的边界：

- AgentSquare 搜索 agent architecture / module combination。
- 我们不改变 planning/reasoning/workflow 模块，只改变执行层策略。
- 我们的核心 metric 不是 best design search gain，而是 harness sensitivity 和 harness transfer。

### Agentic Predictor

Agentic Predictor 用 multi-view workflow encoders 预测 agentic workflow 的性能，输入包括 code architecture、prompts、interaction graph features，并用 cross-domain unsupervised pretraining 缓解 labeled workflow 稀缺。

对我们的启发：

- performance prediction 也是一个很强的近邻方向。
- 它说明“少跑 expensive evaluations”是 reviewer 认可的问题。

我们的边界：

- 它预测 workflow configuration 的性能。
- 我们可以预测或优化 harness configuration 的性能。
- 我们的特征不是 workflow code/prompt/graph，而是 replayable runtime trace 里的 failure、contract、context、verifier、recovery、budget、provenance features。

## 3. Memory / Context 方向

### AgentFold

AgentFold 认为 ReAct append-only history 会导致 context saturation，而固定逐步总结又会不可逆丢细节。它把 context 当 dynamic cognitive workspace，在每一步同时输出 folding directive 和 tool call，支持 granular condensation 与 deep consolidation。

对我们的启发：

- context 不能只是 summary buffer。
- context curation 应该是显式 runtime action。
- long-horizon web/search 任务中，context policy 本身能带来很大收益。

我们的设计吸收：

- H2 context compiler 要支持 multi-scale summaries、latest interaction、高保真片段保留。
- trace 要记录 fold event：折叠了什么、保留了什么、后来是否需要恢复。
- 指标要加 context efficiency、critical fact retention、fold-loss recovery。

### MEM1

MEM1 用 RL 让 agent 在每轮更新 compact internal state，把 reasoning 和 memory consolidation 合并，使 long-horizon task 接近常量 context。它强调 full-context prompting 会导致成本、OOD 长度泛化和遗忘问题。

对我们的启发：

- memory consolidation 可以是 policy，不只是外部模块。
- 但 MEM1 需要训练 agent，本质上和我们“frozen model 下优化 runtime”不同。

我们的边界：

- MEM1 学模型内部的 memory/reasoning policy。
- 我们在 frozen model 外部做 context compiler policy。
- MEM1 可作为 context policy 的 strong reference，但不是我们的主对手。

### IterResearch

IterResearch 针对 deep research 的 mono-contextual paradigm，提出 MDP-inspired iterative workspace reconstruction：状态由 question、evolving report、immediate context 构成，通过周期性 synthesis 和 strategic forgetting 避免 context suffocation / noise contamination。它还展示 interaction scaling 到很长交互深度。

对我们的启发：

- workspace reconstruction 是非常重要的 runtime design。
- 不是所有历史都应该进 prompt；状态应该是可重建的。
- interaction scaling 的收益取决于 context policy，不只是多调用模型。

我们的设计吸收：

- H2/H4 context knob 加 workspace reconstruction。
- trace schema 记录 report state、source evidence、staleness、state delta。
- 在 WebArena / BrowseComp-like slice 上测 maximum interaction steps 与 context policy 的交互。

### ReasoningBank

ReasoningBank 从成功和失败经验中蒸馏可复用 reasoning strategies，并在 test time 检索这些 memory 来指导新任务；M ATTS 进一步把 memory 和 test-time scaling 结合。

对我们的启发：

- 失败经验不能只作为 error log，应该变成未来 runtime policy 的信号。
- memory 不一定是 raw trajectory，可以是抽象后的 strategy / warning。

我们的边界：

- ReasoningBank 研究跨任务经验记忆和 self-evolving。
- 我们的主贡献仍然是 per-episode runtime trace 与 harness policy。
- 可以在 H4 或 appendix 里做 trace-to-policy-memory：从失败 trace 生成 recovery rule 或 warning memory。

### REMem

REMem 强调 episodic memory，而不是去时空化的 semantic memory。它把经历转成 time-aware gists 和 facts，再用 agentic retrieval 在 memory graph 上做 episodic recollection / reasoning。

对我们的启发：

- trace 里的 observation_time、state_time、provenance 不是装饰字段，是 future diagnosis 和 temporal reasoning 的基础。
- 对长期 agent/runtime 来说，事件、时间、参与方、地点、状态变迁应该显式建模。

我们的设计吸收：

- trace schema 里保留 temporal/provenance/state delta 字段。
- source/evidence slice 可以测 temporal refresh、staleness detection、event dependency propagation。

## 4. 对我们论文边界的最终影响

最重要的结论：

> Workflow search 和 memory/context 都已经很强，所以我们不要和它们抢“agent architecture design”。我们要把它们降到 runtime policy knobs，并通过 controlled experiments 证明 harness 变量本身。

可写进论文 related work 的边界：

- 与 AFlow / AgentSquare / Agentic Predictor 相比：我们不搜索 workflow architecture，而是在固定 workflow 下优化 runtime policy。
- 与 AgentFold / MEM1 / IterResearch 相比：我们不提出单一 context algorithm，而是把 context handling 作为 harness policy family，并研究它和 verification、recovery、tool contracts、scheduler、安全之间的组合效应。
- 与 ReasoningBank / REMem 相比：我们不主打 lifelong/self-evolving memory，而是用 replayable runtime trace 支持 episode-level attribution、ablation 和 policy optimization。

## 5. 实验上要加的 baseline

### Workflow baselines

- 固定 ReAct workflow。
- AFlow / AgentSquare-style optimized workflow 作为 upper/orthogonal baseline，若工程量大可放 appendix。
- Agentic Predictor 作为相关工作引用，说明 performance predictor 可用于 workflow；我们预测 runtime policy。

### Context / memory baselines

- append-only full history。
- recent-k。
- periodic summary。
- retrieval-summary。
- AgentFold-style proactive fold。
- IterResearch-style workspace reconstruction。
- ReasoningBank-style reusable strategy memory，作为 stretch。

## 6. 实验上要加的指标

Context / memory-specific metrics：

- context tokens per solved task。
- compression ratio。
- critical fact retention。
- stale evidence rate。
- source grounding coverage。
- dependency propagation accuracy。
- fold-loss rate。
- recovery from fold-loss。
- answer support sufficiency。
- interaction scaling curve。

Harness-level analysis：

- context policy 和 verifier timing 的交互。
- context policy 和 recovery success 的交互。
- context policy 和 tool dependency propagation 的交互。
- context policy 和 policy-aware success 的交互。

## 7. 给当前设计的建议

第一版 H2 不要只写 summary/retrieval，建议明确叫：

> Context Compiler with Folding and Workspace Reconstruction

它至少支持：

- full-history baseline。
- recent-k baseline。
- summary baseline。
- retrieval-summary baseline。
- proactive folding。
- reconstructed workspace。

但主论文不要把最复杂 context policy 训练出来。更稳的是：

1. 先证明不同 context policies 造成显著 harness sensitivity。
2. 再证明 context policy 和 contract/verifier/recovery 组合后有额外收益。
3. 最后用 H4 在 discrete configs 上选择组合。

这会让我们避开“你只是做了 AgentFold/MEM1 的变体”的攻击。
