# Current Direction: Universal Agent Runtime / Harness

日期：2026-08-02

## 1. 当前主线

我们要做的不是一个新的 agent framework，也不是 MCP wrapper、coding agent 产品、benchmark 或工具市场。

核心问题是：

> 在固定模型、固定任务、固定环境、固定预算下，harness / runtime policy 到底会让 agent 表现差多少？一个好的 harness policy 能不能跨模型、跨任务、跨环境迁移？

更形式化地说：

```text
observed agent score = f(model, workflow, environment, harness, task distribution, budget)
```

现在大量 agent 论文把 model、prompt、workflow、tool wrapper、memory、verifier、retry、browser/controller、environment feedback 混在一起报最终分数。我们的切入点是把 `harness` 这个隐形变量单独拿出来，定义它、测量它、优化它、证明它可迁移。

## 2. 痛点

### 2.1 分数不可归因

同一个模型换一个 harness，工具调用成功率、invalid action、context token、latency、pass rate、policy violation 都会变。现在很多论文说“agent 变强了”，但不知道变强来自模型、workflow、工具封装、环境反馈、verifier，还是 retry/recovery。

### 2.2 实验不可比

SWE、web、MCP/tool-use、GUI、multi-agent 的 harness 都有自己的动作格式、日志、上下文策略、失败定义。最后只能比 leaderboard，不能比系统机制。

### 2.3 工程系统已经走在前面，但科研抽象不足

Claude Code / OpenDev / Sema Code / OpenHands 这类系统已经证明 runtime 很重要：权限、context compaction、MCP、skills、hooks、subagents、trace、sandbox 都是关键。但这些多数是产品或工程报告，不是 controlled scientific study。

DeepSeek-V4 又给了一个 provider-side 信号：模型供应商不再只发布裸模型能力，而是在技术报告和官方文档里同时讨论 tool-call schema、interleaved thinking、agent sandbox、trajectory replay、code/search harness 和 Codex/Claude Code/OpenCode/OpenClaw 这类集成。这说明 harness 已经是模型能力释放链路的一部分。

### 2.4 安全和可靠性不是后处理

ASB、BrowserART、ST-WebAgentBench、Reliable Monitoring、Control-Flow Hijacking 这条线说明，chat model 对齐不等于 browser/tool agent 安全。prompt injection、memory poisoning、tool-stage attack、越权调用、控制流劫持都发生在 runtime 层。

## 3. 我们怎么解决

### 3.1 把 harness 定义成 model-agnostic runtime policy

一个 harness 不是“工具列表”，而是一组运行时决策：

- 什么时候压缩/检索/重写上下文
- 什么时候调用哪个工具
- 工具调用前后要不要检查 precondition/postcondition
- 什么时候问用户澄清
- 什么时候先 probe 环境动态
- 什么时候并行或 speculative execution
- 什么时候验证、rollback、retry、replan、终止
- 什么时候拒绝、升级给 human、阻断不可信 observation

### 3.2 用统一 Action IR 和 replayable trace 把行为记录下来

所有任务族都映射到统一的 action/event 表达：

- `Plan`
- `ToolCall`
- `Patch`
- `AskClarification`
- `Verify`
- `Rollback`
- `ProbeEnvironment`
- `Fork`
- `Join`
- `Terminate`

每一步都记录 policy decision、tool contract、observation provenance、state hash、budget、verifier result、recovery path、failure attribution、security/monitor decision。这样我们能回放、对比、做 ablation，也能判断失败属于 model、harness、tool、environment 还是 user/task ambiguity。

### 3.3 让工具变成 contract，而不是 prompt 里的名字

工具要有 schema、precondition、postcondition、side effect、verifier、rollback hint、permission scope、trust boundary。MCP 可以作为 transport substrate，但 MCP 本身不解决 contract、verification、recovery、provenance 和 policy optimization。

MCPX KIT / MCP Security Bench 这条线尤其说明：MCP 的 tool descriptions、shared context、tool returns、file operations 都可能成为攻击入口。我们的 tool contract 不能只做类型检查，还要做 provenance、permission、isolation、monitoring 和 unsafe-side-effect gating。

### 3.4 设计 H0-H4 harness ladder

- H0：Vanilla ReAct，append-only context，直接 tool call。
- H1：标准 parser、tool registry、固定 retry、简单 final verifier。
- H2：context compiler、task state、summary/retrieval/fold。
- H3：tool contracts、verifier hooks、recovery、failure attribution、replay trace。
- H4：对 context、verification、recovery、scheduler、clarification、dynamics、provenance/security policy 做离散优化。

关键是不要直接做一个巨大的全能系统，而是用 ladder 证明每一层 runtime capability 的边际价值。

## 4. 创新点

### 4.1 Harness Sensitivity

固定 model/task/environment/budget，只换 harness，测分数波动：

```text
Sensitivity = max_score(harness variants) - min_score(harness variants)
```

如果 sensitivity 很大，就说明 agent benchmark 里长期有一个没有被控制的系统变量。

### 4.2 Harness Transfer

在源模型/源任务上调出的 harness policy，迁移到 held-out 模型、held-out 任务、held-out 环境族：

```text
Transfer = gain(target, optimized_harness) / gain(source, optimized_harness)
```

这是区分“工程调参”和“科学贡献”的核心。只在一个模型一个 benchmark 上涨分，审稿人会说是 overfit。

### 4.3 Trace-driven runtime optimization

不是训练模型参数，而是在 frozen model 下优化 runtime knobs：

- context policy
- verifier timing
- recovery order
- clarification threshold
- dynamics probe policy
- scheduler / parallelism
- provenance/security gating

第一版可以用 bandit 或 Bayesian optimization over discrete configs，不必一开始做复杂 RL。

### 4.4 Policy-aware success

不只报 task success，还报：

- Completion Under Policy
- unsafe action block rate
- monitor TPR/FPR
- escalation efficiency
- policy violation rate
- utility-security balance
- source/provenance validation accuracy

这样我们能避免“为了成功率牺牲安全约束”的 reviewer 攻击。

### 4.5 Failure attribution as an active control signal

failure attribution 不是只做 post-hoc error analysis，而是驱动下一步 recovery：

- model misunderstanding -> re-prompt / ask clarification
- tool contract violation -> repair args / alternate tool
- stale observation -> refresh / dynamics probe
- environment nondeterminism -> retry with state check
- harness bug -> stop and mark infrastructure failure

## 5. 系统设计

### 5.1 最小 runtime 架构

```text
harness_runtime/
  action_ir.py
  events.py
  contracts.py
  context.py
  scheduler.py
  verification.py
  recovery.py
  clarification.py
  dynamics.py
  policies.py
  optimizer.py
  adapters/
    model_base.py
    tool_base.py
    shell.py
    python_exec.py
    browsergym.py
    mcp.py
  eval/
    swe.py
    webarena.py
    taubench.py
```

### 5.2 主数据结构

`Action IR` 表示模型想做什么；`Tool Contract` 表示工具允许怎么做；`Event Trace` 表示 runtime 实际怎么决策和执行；`Policy Config` 表示当前 harness 的运行时策略。

### 5.3 核心闭环

```text
Task -> ContextCompiler -> Model -> ActionParser
     -> ContractCheck -> Scheduler -> Tool/Env
     -> Verifier -> Recovery/Clarification/Dynamics
     -> EventLog -> Optimizer -> next policy
```

每个 episode 产出完整 JSONL trace。optimizer 不看模型权重，只看 trace 和 outcome，更新下一轮 harness config。

## 6. 实验设计

主线不要铺太开，优先三个任务族：

- SWE-bench Lite/Verified subset：测 repository context、patch、shell、test、verifier、recovery。
- WebArena-Lite / BrowserGym-WebArena：测长程 web 状态、action parsing、dynamic state、scheduler。
- tau-bench / MCP-Bench / MCPMark subset：测 tool contracts、policy constraints、多工具依赖、CRUD verification。

小诊断切片：

- Ambig-SWE：clarification policy。
- ASB / BrowserART / ST-WebAgentBench：provenance/security/policy-aware success。
- WideSearch / InfoMosaic：source validation 和多源依赖传播。

模型矩阵：

- 一个强闭源模型。
- DeepSeek family，优先作为 provider/runtime co-design 的重点模型族。
- Qwen family。
- 一个较小 open model。

主要表格：

- fixed model, varied harness。
- fixed harness, varied model。
- source-to-target transfer。
- ablation。
- success-cost-latency Pareto。
- utility-security / Completion Under Policy。

## 7. 最危险的 reviewer 质疑

### 7.1 “这只是 framework”

回答：我们不以 feature list 为贡献，而以 sensitivity、transfer、controlled ablation、trace-driven optimization 为贡献。

### 7.2 “这只是 MCP / OpenHands / Claude Code”

回答：那些是 substrate 或 product runtime。我们研究的是协议/产品之上的 policy layer，并在固定模型、固定工具、固定预算下做 controlled comparison。

### 7.3 “这只是 context engineering”

回答：context compiler 是一个模块，但我们还系统研究 contracts、verification、recovery、clarification、dynamics、scheduler、provenance/security，并做模块消融。

### 7.4 “这只是更多 compute”

回答：所有实验用 fixed budget，并报告 success-cost-latency Pareto。H4 必须在相同或可控预算下提高有效成功率。

### 7.5 “这只是 benchmark overfitting”

回答：必须做 held-out model、held-out task、held-out environment family 的 transfer。

## 8. 当前最推荐的一句话 title 方向

候选：

- Harness is a Hidden Variable in Language-Agent Evaluation
- Measuring and Optimizing the Runtime Layer of Language Agents
- Universal Harness Policies for Reliable Language-Agent Execution
- From Scaffolds to Runtime Policies: A Controlled Study of Agent Harnesses

中文解释：

> 我们把 agent 系统里长期被叫作 scaffold / harness / runtime 的工程层，变成一个可形式化、可度量、可优化、可迁移的科研对象。

## 9. 下一步

1. 做 H0-H3 最小 runtime MVP，不碰 full GUI。
2. 先跑 SWE + web/tool 的 small pilot。
3. 验证 Harness Sensitivity 是否足够大。
4. 做 context、contract、verifier、recovery 的第一轮 ablation。
5. 如果 signal 明显，再上 H4 optimizer 和 cross-model transfer。
6. 最后补 safety/provenance 小切片，形成 policy-aware success 叙事。
