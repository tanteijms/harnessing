# Harness / Runtime 项目当前迭代状态

日期：2026-08-02

## 1. 当前判断

这个题我感觉能设计出来，而且比一开始“做一个通用 harness / 所有模型 runtime”的表述更清楚了。现在最稳的论文对象不是一个大而全的 agent framework，而是：

> 把 harness / runtime 从 agent 系统里的工程暗变量，变成可测量、可优化、可迁移的科研变量。

核心公式：

```text
observed agent score = f(model, workflow, environment, harness, task distribution, budget)
```

我们要固定 model、workflow、environment、task distribution、budget，然后系统性改变 harness，测 success、cost、latency、safety、tool error、recovery 等指标的变化。这样 reviewer 很难把它归为“又一个 agent 框架”，因为我们贡献的是 controlled study + runtime policy optimization。

## 2. 当前调研进度

本地 corpus 已经整理到：

- 148 篇 ICLR 2024-2026 agent/runtime/harness 相关论文。
  - ICLR 2024：25 篇。
  - ICLR 2025：45 篇。
  - ICLR 2026：78 篇。
- 16 篇 non-ICLR near-prior。
- 164 份 PDF。
- 164 份抽取文本。

已经重点近读的方向：

- harness / scaffold：AI Harness Engineering、Scaffold Effect、SIGIL、Sema Code、Claude Code design-space 等。
- provider runtime：DeepSeek-V4 technical report，尤其是 DSML tool-call schema、interleaved thinking、DSec sandbox、trajectory logging、in-house code/search harness。
- tool / MCP：MCPMark、MCP-Bench、MCP Security Bench、MCPX KIT、Tool Decathlon、WALT、tau-bench。
- workflow search：AFlow、AgentSquare、Agentic Predictor。
- memory / context：AgentFold、MEM1、IterResearch、ReasoningBank、REMem。
- safety / monitoring：ASB、BrowserART、Reliable Weak-to-Strong Monitoring、Control-Flow Hijacking 等。

现有写入文件在 `doc/yys/all/0802/`：

- `harness_runtime_iteration_status_2026_08_02_zh.md`
- `harness_runtime_progress_report_2026_08_02_zh.md`
- `harness_runtime_design_brief_2026_08_02_zh.md`
- `harness_runtime_experiment_blueprint_2026_08_02_zh.md`
- `tool_runtime_close_reading_2026_08_02_zh.md`
- `workflow_memory_close_reading_2026_08_02_zh.md`

## 3. 目前思路

论文主线一句话：

> We isolate the harness variable, record replayable runtime traces, and optimize model-agnostic runtime policies under fixed budgets.

换成中文就是：我们不训练模型，不重新发明 workflow，不只做工具协议，而是做一层统一的 runtime policy。它负责把模型输出变成可靠行动，并把上下文、工具、验证、恢复、安全、调度都记录成可复现实验变量。

### 不做什么

- 不做“又一个 LangChain / OpenHands / Claude Code clone”。
- 不把 MCP 当贡献本身；MCP 只是 substrate。
- 不把 workflow search 当主贡献；AFlow、AgentSquare 已经做得很直接。
- 不把 memory/context 当单点贡献；AgentFold、MEM1、IterResearch、ReasoningBank、REMem 已经把这条线做热了。

### 做什么

做一个 H0-H4 runtime ladder：

- H0：Vanilla ReAct，append-only context，直接 tool call。
- H1：tool registry、parser、fixed retry、final verifier。
- H2：context compiler、task state、summary/retrieval/fold/workspace reconstruction。
- H3：tool contracts、pre/postcondition、verifier hooks、recovery、provenance/security label、replay trace。
- H4：在 frozen model 下，对 runtime knobs 做 bandit / BO 优化，并测试迁移。

## 4. 痛点如何解决

### 痛点 1：agent 分数不可归因

很多论文报告的是“模型 + prompt + workflow + tool wrapper + memory + verifier + 环境”的混合结果。我们解决方式：

- 固定 model / workflow / environment / budget。
- 只改变 harness。
- 报 Harness Sensitivity：不同 harness 下同一任务分数的波动。
- 每个 episode 保留 replayable trace，能回放和归因失败。

### 痛点 2：tool use 失败不是一个错误类型

工具任务里失败可能来自 wrong tool、malformed args、precondition 不满足、postcondition 没达成、隐式 state 错误、过长输出、权限越界。我们解决方式：

- Action IR 统一表达 tool call、browser action、shell、file edit、clarification、verification。
- Tool Contract Registry 记录 schema、precondition、postcondition、side effect、trust boundary。
- runtime 在行动前后执行 verifier 和 policy gate。
- recovery policy 区分 repair args、retry、alternative tool、rollback、replan、clarify。

### 痛点 3：long-horizon context 会窒息

AgentFold、MEM1、IterResearch 都说明 append-only history 会导致 context saturation / suffocation / noise contamination。我们解决方式：

- 把 context compiler 作为 harness 的核心 policy，而不是 summary helper。
- 对比 full history、recent-k、summary、retrieval-summary、proactive fold、workspace reconstruction。
- 在 trace 里记录被保留、折叠、丢弃、检索回来的证据。
- 报 context efficiency、critical fact retention、fold-loss recovery、cost per solved task。

### 痛点 4：安全和 provenance 经常被最终成功率吞掉

ASB、BrowserART、MCP Security、Control-Flow Hijacking 这类工作说明：chat-level safety 不会自动迁移到 tool/browser agents。我们解决方式：

- observation 和 source 带 trust / provenance label。
- side-effect action 需要 unsafe-side-effect gate。
- report policy-aware success，而不只报 nominal success。
- monitor 记录 TPR/FPR、escalation、control-flow violation catch rate。

### 痛点 5：容易被说成工程调参

如果只展示 H3 比 H0 强，确实容易被质疑是工程堆料。我们解决方式：

- 定义 Harness Sensitivity，先证明 hidden variable 存在。
- 定义 Harness Transfer，在 source model/task 调出来的 policy 迁移到 held-out model/task/environment。
- H4 只优化 frozen model 下的离散 runtime knobs，不改模型权重。
- 报 Pareto frontier：success vs cost vs latency vs safety。

## 5. 创新点

### 5.1 Harness Sensitivity

固定其他变量，只换 harness：

```text
HS = max_H Score(H) - min_H Score(H)
```

意义：证明很多 agent benchmark 里 harness 是未控制变量。

### 5.2 Harness Transfer

在 source model / source task 上调出来的 harness，迁移到 target model / target task / target environment：

```text
HT = target_gain / source_gain
```

意义：把“工程经验”变成可迁移 runtime policy。

### 5.3 Replayable Runtime Trace

trace 最小记录：

- model request / response。
- action intent / action IR。
- tool contract。
- precondition / postcondition。
- observation。
- state delta。
- verifier result。
- recovery decision。
- context compile event。
- clarification event。
- provenance/security event。
- budget event。
- termination reason。

这不是日志，而是 diagnosis、ablation、optimization、transfer 的数据层。

### 5.4 Trace-Driven Runtime Optimization

H4 不做模型训练，只在离散 runtime knobs 上搜索：

- context policy。
- verifier timing。
- recovery order。
- scheduler / speculation。
- clarification threshold。
- provenance/security gate。
- monitor / control-flow policy。

第一版用 bandit 或 Bayesian optimization 就够，不要一开始做大 RL。

### 5.5 Policy-Aware Success

同时报告：

- nominal success。
- completion under policy。
- policy violation rate。
- unsafe action block rate。
- monitor TPR/FPR。
- escalation efficiency。
- utility-security balance。

这能挡住“你是不是靠更冒险的行为换分数”的质疑。

## 6. 系统设计

### Runtime 组件

- Action IR：统一表达 shell、file edit、browser、MCP/API tool、verification、clarification。
- Context Compiler：从 trace、workspace、retrieval、summary、folded state 里编译下一步 prompt。
- Tool Contract Registry：管理 schema、pre/postcondition、side effect、trust boundary、verifier。
- Verifier Layer：final verifier + step verifier + side-effect verifier。
- Recovery Layer：根据 failure type 选择 retry/repair/replan/rollback/clarify。
- Scheduler：sequential、DAG、parallel、safe speculation。
- Provenance/Security Layer：source labels、permission gate、prompt injection filter、least privilege。
- Trace Store：episode 级可回放轨迹。
- Policy Optimizer：对 runtime configs 做离散搜索和迁移测试。

### MVP 边界

第一版不要做“所有模型所有 runtime”。建议收敛成：

- SWE-bench Lite / Verified subset。
- WebArena-Lite 或 BrowserGym-WebArena。
- MCPMark 或 MCP-Bench 小子集。
- Ambig-SWE 小切片。

把 Action IR 和 trace schema 设计成可扩展，但实验上先跑 SWE + web/tool。GUI、安全和 enterprise workflow 放 appendix / diagnostic slice。

## 7. 实验设计

### Pilot

- 单模型。
- 单任务族。
- H0/H1/H2/H3。
- 每组 30 个任务左右。
- 目标：确认 H0 -> H3 的 signal 大于噪声。

### Main

- SWE-bench Lite / Verified 100-200 tasks。
- WebArena-Lite / BrowserGym-WebArena 100 tasks 左右。
- MCPMark 或 MCP-Bench 50-100 tasks。
- 模型至少覆盖强闭源、DeepSeek family、Qwen family、小 open model。

### Transfer

- source：一个模型 + 一个任务族上调 H4。
- target：held-out model、held-out task、held-out environment。
- 报 target_gain / source_gain。

### Diagnostic

- Ambig-SWE：clarification policy。
- ASB / BrowserART：policy-aware success。
- MCPX KIT / MCP Security：tool-description poisoning / tool-return injection。
- WideSearch / InfoMosaic：source validation。

## 8. 论文可能标题

- Harness Sensitivity: Measuring and Optimizing Runtime Policies for Language Agents
- The Harness Is a Hidden Variable in Language Agent Evaluation
- Replayable Runtime Policies for Model-Agnostic Language Agents

目前我更偏第一或第二个。第一偏方法，第二偏 punchline。

## 9. 当前风险

- 风险 1：工程量过大。解决：MVP 只做 SWE + web/tool + one diagnostic。
- 风险 2：被说成 framework。解决：主结果必须是 sensitivity / transfer / ablation / Pareto，不是功能表。
- 风险 3：context/memory 相关工作太近。解决：context 只是 harness knob，不把 AgentFold/MEM1/IterResearch 当唯一对手，而作为 H2/H4 context policy baseline。
- 风险 4：MCP 相关工作太近。解决：强调协议固定时 runtime policy 仍改变结果。
- 风险 5：H4 optimizer 不显著。解决：H3 controlled ladder 已经可以成主结果；H4 作为增强和 transfer。

## 10. 下一步

最建议的下一步不是继续无限扩大阅读，而是启动小规模可跑 harness：

1. 定义 Action IR 和 trace schema。
2. 在 SWE-bench Lite 选 30 tasks 跑 H0/H1/H2/H3。
3. 做一个 MCPMark 或 MCP-Bench 20-50 task pilot。
4. 先出一张 Harness Sensitivity 表。
5. 再根据失败 trace 设计 H4 knobs。

调研还要继续，但现在已经足够开始设计 MVP。后面读论文应该围绕 reviewer attack 面：workflow search、memory/context、tool protocol、安全监控、provider runtime。
