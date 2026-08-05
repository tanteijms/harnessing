# Harness Paper Proposal v1

日期：2026-08-02

## 1. 一句话

我们要做的不是“又一个 agent framework”，而是一个**通用的 agent runtime / harness policy layer**：

> 在固定模型下，系统的上下文、工具契约、验证、恢复、调度、澄清和环境动态适配，会显著改变 agent 成绩；我们把这层 runtime 形式化、可回放化、可优化化，并证明它能跨模型、跨任务迁移。

## 2. 核心问题

现在很多 agent 论文把模型、prompt、tool wrapper、retry、verifier、memory、browser/controller 混在一起评估，导致：

1. 模型能力和 harness 能力混淆。
2. 不同实验不可比。
3. 成绩不可迁移。
4. 失败原因不可诊断。

我们要把这个隐形变量提出来。

## 3. 痛点

### 3.1 harness 是隐形变量

同一个模型，换 harness，tokens、latency、pass rate、oversight burden 都会变。  
这不是小抖动，而是系统层变量。

### 3.2 现有工作只优化局部

- AFlow / AgentSquare：优化 workflow / agent 结构
- OpenHands / Sema Code / Claude Code：做产品级 runtime
- WebRL / ComputerRL：做训练
- MCP-Bench / Tool Decathlon：做评测
- ReVeal / SWE-RM：做 verifier
- Web Agents with World Models / TTA：做动态适应
- Ambig-SWE：做澄清

它们都对，但都只覆盖 harness 的一部分。

### 3.3 真实系统需要 runtime policy

真正起作用的不是“有多少工具”，而是：

- 什么时候补上下文
- 什么时候折叠上下文
- 什么时候问用户
- 什么时候先探测环境
- 什么时候并行
- 什么时候校验
- 什么时候回滚
- 什么时候终止

## 4. 我们的 thesis

`agent performance = f(model, harness, environment, task distribution)`

论文主张：

- harness 是一个**model-agnostic runtime policy**
- harness 是**可测量**的
- harness 是**可回放**的
- harness 是**可优化**的
- harness 可以**跨模型转移**

## 5. 创新点

### 5.1 Harness Sensitivity / Transfer

定义两个核心指标：

- **Harness Sensitivity**：固定 model/task/budget，换 harness 后成绩波动多大
- **Harness Transfer**：在源模型/源任务上调好的 harness，迁移到目标模型/目标任务还能保留多少收益

### 5.2 Replayable runtime trace

每个 episode 记录统一 trace：

- task spec
- model call
- action intent
- tool call
- observation
- state delta
- verifier result
- recovery action
- clarification turn
- dynamics probe
- budget event
- termination

### 5.3 Tool contracts

工具不是 prompt 里的一串名字，而是 contract：

- schema
- precondition
- postcondition
- side effect
- verifier
- rollback hint

### 5.4 Runtime modules

我们把 harness 拆成：

- Context compiler
- Tool contract registry
- Verification policy
- Recovery policy
- Scheduler
- Clarification policy
- Environment dynamics module
- Event log / replay

### 5.5 不是编译 skill，而是优化 runtime

SIGIL 已经说明 typed harness / AG-IR 是可行的。  
我们的贡献不止是“把 skill 变成 harness”，而是：

- 在固定 harness 结构下优化 policy
- 跨任务/跨模型验证
- 在真实 benchmark 上证明 transfer

## 6. H0-H4 设计

### H0

最小 ReAct baseline：

- append-only context
- 直接 tool call
- 无 contract
- 无 replay
- 无系统化 verifier

### H1

工具显式化：

- tool registry
- test registry
- 基础 tool usage protocol

### H2

上下文-记忆 harness：

- project memory
- task state file
- context selection
- summary / retrieval / fold

### H3

可观测-可验证 harness：

- deterministic check registry
- bug reproduction
- failure attribution
- verification report
- intervention log

### H4

优化版 harness：

- bandit / BO over discrete runtime knobs
- clarification policy
- dynamics policy
- scheduler policy
- recovery policy
- verifier policy

## 7. 设计要点

### 7.1 Context 不是 buffer，是 policy

需要比较：

- full history
- recent-k
- summary
- retrieval
- proactive folding

### 7.2 Clarification 是动作，不是语气

Ambig-SWE 的信号很清楚：

- 不确定时要不要问
- 问什么
- 问几次
- 先探索还是先问

这都应该是 harness policy。

### 7.3 Dynamics grounding 是动作前决策

Web Agents with World Models / TTA 说明：

- syntax mismatch
- semantic/dynamics mismatch

这两类都该在 harness 里处理。

### 7.4 Scheduler 负责 latency/cost

Speculative Actions / Flash-Searcher 说明：

- 并行
- speculative branch
- rollback

都属于 runtime policy。

## 8. 最强对照组

必须正面碰的 prior art：

- AI Harness Engineering
- Scaffold Effect in Coding Agents
- LLM-as-Code
- Code as Agent Harness
- OpenDev
- Sema Code
- Claude Code design-space analysis
- SIGIL

我们的区别：

1. 不是只讲框架。
2. 不是只讲一个产品。
3. 不是只讲编译 skill。
4. 不是只讲 coding。
5. 是一个**可迁移 runtime policy** 的科学研究。

## 9. 实验建议

### 主线任务

- SWE-bench / FeatureBench / Ambig-SWE
- WebArena / tau-bench / MCP-Bench

### 可选任务

- OSWorld-MCP
- Programming with Pixels
- Tool Decathlon

### 模型

- 强闭源模型
- DeepSeek family
- Qwen family
- 一个小开源模型

### 主要表格

- fixed model, varied harness
- fixed harness, varied model
- source-to-target transfer
- ablation
- Pareto：success vs cost/latency

## 10. 论文角度

论文不能写成：

- “我们做了一个通用框架”
- “我们支持很多工具”
- “我们做了一个平台”

要写成：

> harness 是 agent 系统里被长期忽略的 runtime layer；我们给它定义、度量、trace、优化和转移验证。

## 11. 当前判断

这个方向是 viable 的，但必须满足三件事：

1. 形式化 enough
2. 实验 controlled enough
3. transfer strong enough

只要其中一个不够，审稿人就会把它归到 engineering / platform / benchmark。

## 12. 下一步

1. 先做一个最小可跑 harness MVP
2. 先跑 SWE + web 两个任务族
3. 先做 H0-H3 的 sensitivity
4. 再加 clarification / dynamics / speculation
5. 最后才考虑 GUI / computer-use 扩展

## 13. 第二轮调研后的修正

新增 ICLR 2026 论文后，主线要进一步收紧：

> 我们研究的不是“agent 组件越多越好”，而是“runtime policy 如何在固定模型、固定环境、固定预算下改变可观测行为”。

### 13.1 更强的痛点表述

现在不只是模型和 harness 混淆，还至少有四层变量混在一起：

- model weight / post-training
- agent workflow / architecture
- environment interface / feedback design
- runtime harness policy

`Don't Just Fine-tune the Agent, Tune the Environment` 说明 environment augmentation 本身可以带来训练收益。  
所以我们的实验必须固定 environment，然后只变 harness；否则 reviewer 会说收益来自环境改造。

### 13.2 新近邻对我们的压力

- ADP：trajectory/action/observation 统一格式已经有人做，所以我们的 trace 不能只像数据格式，必须包含 policy、contract、verification、recovery、budget、provenance、state hash。
- ACE：context engineering 已经成为独立方向，所以我们的 context compiler 必须做 ablation，不能只写“我们会总结历史”。
- WALT：web tool discovery 已经能把网站功能变成 validated tools，所以我们的 tool registry 要支持 discovered tools，但核心贡献仍是 contract-aware runtime policy。
- Aegis / AgenTracer：failure attribution 已经在做，所以我们要把 attribution 用来驱动 recovery/optimizer，而不是只做 post-hoc 分析。
- WebArbiter / ProRe：verifier/reward 不只是 final judge，而是 process-level、主动 probing、可解释 reward。我们的 verifier policy 要包括何时验证、验证什么、验证成本、验证失败后怎么恢复。
- VPI-Bench / RedTeamCUA / MCP Security Bench：security/provenance 不能是 appendix 后补；trace schema 里一开始就要有 trust boundary 和 permission event。

### 13.3 DeepSeek 给我们的信号

DeepSeek 官方文档已经把 Claude Code、OpenCode、OpenClaw 接入作为一等入口，而不是只给裸 API。  
这说明模型供应商也默认：模型能力会通过不同 harness/runtime 被释放。

DeepSeek-V4 技术报告进一步把这个信号变强了：

- 它定义了 DSML/XML-style tool-call schema，说明 tool-call interface 本身是模型-工具交互稳定性的变量。
- 它区分 tool-calling 场景和普通对话场景的 thinking/context retention，说明 context management 已经进入 provider-level model/runtime co-design。
- 它介绍了 DSec sandbox：统一 command/file/TTY API、trajectory logging、preemption-safe resumption、deterministic replay。这几乎就是 agent harness 的基础设施版本。
- 它在 code agent、search agent、white-collar task 上都用 in-house harness 评估，而不是只报裸模型 benchmark。

我们的机会是把这个产业事实变成科研问题：

> 同一个模型，在不同 harness 下表现差多少？一个好 harness 能否迁移到另一个模型供应商？

### 13.4 设计上的具体变化

MVP 里要提前加入：

- event 里的 `policy_id`
- observation/tool response 的 `provenance` 和 `trust`
- tool contract 的 validation suite
- verifier policy 的 learned/process/proactive probe 三类
- failure attribution label
- fault injection hook
- ADP export adapter

### 13.5 实验上的具体变化

主实验仍然保持：

- SWE-bench / Ambig-SWE
- WebArena / tau-bench / MCP-Bench

新增作为 baseline 或 ablation：

- ACE-style context adaptation
- WALT-style discovered tools
- WebArbiter/SWE-RM-style learned verifier
- Aegis/AgenTracer-style failure labels
- security/provenance ablation

暂时不把 GUI 做成主线。LongHorizonUI、ProRe、ViMo、VPI-Bench、RedTeamCUA 说明 GUI 很重要，但这条线工程风险过大，适合放成 stretch 或 appendix validation。

## 14. 第三轮调研后的修正

第三轮时 corpus 扩到 132 篇 ICLR 2024-2026 相关论文；第四轮官方漏扫后变成 143 篇 ICLR 论文、14 篇 near-prior、157 份 PDF/text。第五轮又补了 DeepSeek-V4 和 MCPX KIT，变成 143 篇 ICLR、16 篇 near-prior、159 份 PDF/text。第十轮补充 MC-Search、Multi-Agent Design、DoVer、Stop Wasting Your Tokens、MAS^2 后，当前是 148 篇 ICLR、16 篇 near-prior、164 份 PDF/text。读下来，主线不是变宽，而是更需要“控制变量”：

> observed agent score = f(model, workflow, environment, harness, task distribution, budget)

我们要证明的是 harness 这一项，而不是把 workflow、environment、training、tool substrate 的收益都装进自己口袋。

### 14.1 新增压力

- Gaia2 / Real-Time Reasoning Agents / SimuHome / NetArena：环境不会等模型想完。runtime 要处理 stale observation、deadline、scheduled action、temporal verifier。
- ST-WebAgentBench / Decepticon / Blind-ACT：完成任务不等于安全完成。需要 Completion Under Policy、risk ratio、consent gate、stop/refusal policy。
- ROGA / InfoMosaic / EHR-ChatQA：工具不是 schema，工具还包含 provenance、validation suite、state dependency、rollback 和 value resolution。
- MEM1 / REMem / ReasoningBank / IterResearch：context/memory 已经是强独立方向。我们的 context compiler 必须和这些做 baseline/ablation。
- Conductor / AFlow / AgentSquare / BOAD：workflow optimization 会是 reviewer 的第一反应。我们必须强调 fixed workflow 下的 runtime policy。
- Kimi-Dev / Go-Browse：训练模型或训练 agent skill 也能提升成绩。我们的主实验必须用 frozen model 控制住 model-side skill prior。

### 14.2 设计上必须加入

Trace schema 里新增或提前保留：

- `policy_constraint`
- `policy_compliance_result`
- `observation_time`
- `state_time`
- `staleness_ms`
- `deadline`
- `source_provenance`
- `source_validation_result`
- `clarification_answerability`
- `unsafe_side_effect_gate`
- `stop_or_refusal_reason`

新增指标：

- policy-aware success / Completion Under Policy
- risk ratio / policy violation rate
- temporal correctness
- source validation accuracy
- memory grounding
- stop/refusal precision

### 14.3 实验上更克制

主线仍然：

- SWE-bench Lite / Verified
- Ambig-SWE
- WebArena-Lite / BrowserGym-WebArena
- tau-bench / MCP-Bench subset

只加两个小切片：

- safety/provenance：ST-WebAgentBench 或 Decepticon 小子集
- source/tool provenance：WideSearch 或 InfoMosaic 小子集

Gaia2、SimuHome、NetArena、ScienceBoard、EHR-ChatQA 都很有价值，但更适合在 MVP 稳定之后作为 targeted validation，不应该抢走主论文工程量。

### 14.4 现在最清晰的创新句

> 我们不是优化 agent workflow，而是在固定 workflow 下优化 agent runtime policy；不是训练一个更强模型，而是证明 frozen model 的可观测能力会被 harness 系统性改变；不是提出一个日志格式，而是用 replayable trace、tool contract、verification、recovery、scheduler、clarification 和 provenance 来度量、归因和优化 harness effect。

## 15. 第四轮漏网扫描后的修正

这轮从官方 ICLR proceedings 里补进了 11 篇漏网论文：ASB、BrowserART、Interactive Speculative Planning、OSCAR、Agent-Oriented Planning、CycleQD、ToolACE-MT、MCPMark、Reliable Weak-to-Strong Monitoring、HackWorld、Control-Flow Hijacking。

最重要的变化：

> security / monitoring / control-flow integrity 不能只是 appendix safety hook，它们本身就是 harness runtime policy。

### 15.1 对我们最关键的压力

- ASB：攻击会发生在 system prompt、user prompt、tool usage、memory retrieval、planning 等不同 runtime stage。
- BrowserART：chat model 会拒绝有害请求，不代表 browser agent 会拒绝。模型对齐不能替代 agent runtime safety。
- Reliable Weak-to-Strong Monitoring：monitor scaffolding 本身会影响检测能力，所以 monitor 也是 harness policy。
- Control-Flow Hijacking：multi-agent / subagent 系统不能只靠语义 alignment check，需要 control-flow graph 和 least privilege。
- MCPMark：MCP 是工具协议，不是 runtime。真实 MCP 任务需要 CRUD、initial state、programmatic verifier、长工具链。
- Interactive Speculative Planning / OSCAR：latency、user interruption、state-machine、replanning 都是 runtime 设计变量。
- CycleQD / ToolACE-MT：训练模型或生成 tool-dialogue 数据也能提升 agent 成绩，必须和 frozen-model harness gain 分开。

### 15.2 设计上新增

Trace 里需要预留：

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

新增指标：

- utility-security balance
- monitor TPR/FPR
- escalation efficiency
- control-flow violation catch rate
- unsafe action block rate
- memory-poisoning catch rate

### 15.3 实验上怎么加，不让主线失控

主线仍然保持 SWE + Web/tool。

但至少要有一个小 safety/provenance diagnostic：

- ASB 或 BrowserART 小切片：证明 nominal success 和 safe success 不一样。
- Reliable Monitoring 或 Control-Flow Hijacking 小切片：证明 monitor / control-flow policy 是可测量的 runtime knob。
- MCPMark 小切片：证明 MCP substrate 上仍然需要 tool contracts、verification、recovery。

论文里不能变成 security paper；但要让 reviewer 相信我们的 harness abstraction 足够覆盖现代 agent runtime 的真实风险。
