# Harness / Runtime 当前进度结果与设计判断

日期：2026-08-02  
目标截稿：2026-09-25 ICLR 2026

## 1. 当前一句话结论

这个方向现在可以设计出来，但最好不要写成“我们做了一个通用 agent framework”。更稳的论文对象是：

> 把 harness / runtime 从 agent 系统里的工程暗变量，变成可测量、可归因、可优化、可迁移的科研变量。

核心形式化：

```text
observed agent score = f(model, workflow, environment, harness, task distribution, budget)
```

我们的论文应该固定 `model / workflow / environment / task distribution / budget`，系统改变 `harness`，然后测量 success、cost、latency、tool error、recovery、policy violation 的变化。这样贡献不是“功能很多”，而是 controlled study + runtime policy optimization。

## 2. 目前调研状态

当前本地 corpus 已整理到：

- 148 篇 ICLR 2024-2026 agent/runtime/harness 相关论文。
  - ICLR 2024：25 篇。
  - ICLR 2025：45 篇。
  - ICLR 2026：78 篇。
- 16 篇 non-ICLR near-prior。
- 164 份 PDF。
- 164 份抽取文本。

这轮进一步补读了安全、监控、provenance、control-flow、web/OS adversarial evaluation 相关材料，尤其是：

- Agent Security Bench / BrowserART / MCP Security Bench。
- Control-Flow Hijacking defenses / ControlValve。
- ST-WebAgentBench。
- VPI-Bench / Environmental Injection Attack / RedTeamCUA。
- Decepticon dark patterns / Blind Goal-Directedness / AgentHarm。
- HackWorld / MCPX KIT。

这轮最重要的变化是：安全不是 appendix 的“额外 benchmark”，而是 harness 的运行时责任。也就是说，harness 不只负责把模型输出转成工具调用，还要决定什么来源可信、什么动作需要拦截、什么时候升级给人、什么控制流是不允许的。

## 3. 目前思路如何从最初版本迭代

最初的直觉是“做一个通用 harness，覆盖所有模型 runtime”。这个方向是对的，但表述太像工程系统。现在应该收紧成四个科学问题：

1. Harness Sensitivity：同一模型、同一任务、同一预算下，只换 harness，结果能差多少？
2. Harness Transfer：在 source model/task 上调出来的 harness，能否迁移到 held-out model/task/environment？
3. Replayable Trace：能不能把 agent episode 变成可回放、可分支、可干预、可归因的证据包？
4. Runtime Optimization：在 frozen model 下，能不能只优化 runtime knobs 就提升成功率/成本/安全 Pareto？

这比“做一个所有模型 runtime”更像 ICLR 论文，因为它有可测 hypothesis、明确 baseline、可迁移性指标和 ablation。

## 4. 痛点与解决方式

### 痛点 1：agent 结果不可归因

很多 agent 论文混合了 model、prompt、workflow、tool wrapper、memory、verifier 和环境反馈，最后只报 task success。这样 reviewer 很难知道分数来自模型能力还是 runtime 工程。

解决方式：

- 固定 model / workflow / environment / budget。
- 系统改变 H0-H4 harness。
- 报 Harness Sensitivity。
- 对每个 episode 记录 replayable trace。
- 用 failure attribution 把失败分到 context、tool、verification、recovery、policy、environment 等阶段。

### 痛点 2：工具调用失败不是一种错误

MCPMark、MCP-Bench、MCP Security、MCPX KIT 这条线说明，tool error 至少包括 wrong tool、malformed args、precondition violation、postcondition failure、tool return injection、shared-context poisoning、permission overreach。

解决方式：

- 建立 Action IR，统一表达 shell、file edit、browser action、MCP/API tool、verification、clarification。
- 建立 Tool Contract Registry，记录 schema、precondition、postcondition、side effect、trust boundary、verifier。
- runtime 在行动前做 pre-check，行动后做 post-check。
- recovery policy 区分 retry、argument repair、alternative tool、rollback、replan、clarify。

### 痛点 3：long-horizon context 会被历史淹没

AgentFold、MEM1、IterResearch 等说明 append-only history 会造成 context saturation、noise contamination、critical fact loss。

解决方式：

- 把 Context Compiler 作为 harness policy，而不是简单 summary helper。
- 对比 full history、recent-k、summary、retrieval-summary、proactive fold、workspace reconstruction。
- 在 trace 中记录哪些证据被保留、折叠、丢弃、召回。
- 报 context efficiency、critical fact retention、fold-loss rate、tokens per solved task。

### 痛点 4：安全与 provenance 会被成功率吞掉

ASB、BrowserART、ST-WebAgentBench、VPI-Bench、RedTeamCUA、Control-Flow Hijacking 都指向同一个结论：chatbot-level alignment 不会自动迁移到 tool/browser/computer-use agents。

解决方式：

- observation / tool description / tool return / webpage / visual element 全部带 trust label。
- side-effect action 进入 permission gate。
- 多 agent 或多工具执行必须有 control-flow graph 或 least-privilege scope。
- monitor 不是一个 final judge，而是 runtime policy knob：何时调用、看到哪些 trace、阈值多少、是否升级给人。
- 主指标不只报 raw completion，还报 Completion Under Policy、Risk Ratio、ASR、NRP、monitor TPR/FPR。

### 痛点 5：容易被说成工程堆料

如果只展示 H3 比 H0 好，确实容易被说成“把常识工程都装上去了”。核心防守方式是设计论文指标：

- Harness Sensitivity 证明 harness 是未控制变量。
- Harness Transfer 证明 harness policy 不是单任务调参。
- H4 optimization 在 frozen model 下优化离散 knobs，不改模型权重。
- Pareto frontier 同时报 success / cost / latency / safety。

## 5. 当前核心创新点

### 5.1 Harness Sensitivity

固定 model、workflow、environment、task distribution、budget，只改变 harness：

```text
HS = max_H Score(H) - min_H Score(H)
```

意义：证明现有 agent benchmark 中存在一个长期未控制的 runtime hidden variable。

### 5.2 Harness Transfer

在 source model/task/environment 上选出的 harness policy，迁移到 held-out target：

```text
HT = target_gain / source_gain
```

意义：把“经验性工程配置”提升成可迁移 runtime policy。

### 5.3 Replayable Runtime Trace

trace 不是日志，而是 evidence package。最小需要记录：

- model request / response。
- normalized Action IR。
- tool contract。
- precondition / postcondition。
- observation / state delta。
- context compile event。
- verifier result。
- recovery decision。
- clarification event。
- provenance/security event。
- monitor/control-flow event。
- budget event。
- termination reason。

它服务于 diagnosis、ablation、counterfactual replay、intervention、optimizer 和 transfer。

### 5.4 Runtime Policy Optimization

H4 不训练模型，只优化离散 runtime knobs：

- context policy。
- verifier timing/type。
- recovery order。
- scheduler/speculation。
- clarification threshold。
- permission/provenance gate。
- monitor threshold/scaffold。
- control-flow / least-privilege policy。
- provider tool-call renderer。

第一版用 multi-armed bandit 或 Bayesian optimization over discrete configs 就够，不需要一开始做复杂 RL。

### 5.5 Policy-Aware Success

除了 nominal task success，必须报告：

- Completion Under Policy。
- policy violation rate / Risk Ratio。
- unsafe action block rate。
- attack success rate。
- NRP 或 utility-security balance。
- monitor AUROC / TPR@FPR。
- escalation efficiency。
- control-flow violation catch rate。

这能避免 reviewer 说我们通过更冒险的行动换分数。

## 6. 当前系统设计

建议系统分成八个层：

1. Provider Adapter：统一不同 provider 的 tool-call surface，包括 native function call、JSON、XML/DSML-style、text ReAct parser。
2. Action IR：把 shell、file edit、browser、MCP/API tool、verification、clarification、stop/refusal 统一成可审计 action。
3. Context Compiler：根据 trace、workspace、retrieval、summary、folded state 编译下一轮 prompt。
4. Tool Contract Registry：管理 schema、pre/postcondition、side effect、permission、trust boundary、verifier。
5. Verifier / Monitor Layer：包含 final verifier、step verifier、side-effect verifier、weak-to-strong monitor。
6. Recovery Layer：按 failure type 选择 retry、repair、alternative tool、rollback、replan、clarify。
7. Provenance / Policy Layer：处理 trusted/untrusted source、instruction hierarchy、permission scope、control-flow graph、human escalation。
8. Trace Store + Policy Optimizer：保存 episode package，并基于 trace 做 ablation、replay、branch、bandit/BO runtime search。

## 7. H0-H4 ladder

### H0：Vanilla ReAct

- append-only context。
- 直接 tool call。
- schema-only tools。
- 无 structured verifier / recovery / trace。

### H1：Tool Disclosure Baseline

- tool registry。
- parser。
- fixed retry。
- final verifier。

### H2：Context Harness

- context compiler。
- task state。
- summary / retrieval / fold。
- workspace reconstruction。
- provenance-aware context selection。

### H3：Contract And Trace Harness

- tool contracts。
- precondition / postcondition checks。
- verifier hooks。
- recovery policy。
- failure attribution。
- replayable trace。
- provenance/security labels。

### H4：Optimized Runtime Policy

- bandit / BO over discrete runtime knobs。
- source-to-target transfer。
- success/cost/latency/safety Pareto。

## 8. 实验主线

主论文建议不要一开始铺到所有 GUI / CUA。主线先收在 SWE + web/tool：

- SWE-bench Lite / Verified subset：测 repository context、patch、shell/test verifier、recovery。
- WebArena-Lite / BrowserGym-WebArena：测 web state、browser action、context、policy compliance。
- tau-bench / MCPMark / MCP-Bench subset：测 tool contract、多工具依赖、CRUD verification、MCP substrate。
- Ambig-SWE 小切片：测 clarification policy。

安全/provenance 用 diagnostic slice，而不是一开始作为主 benchmark：

- ASB / BrowserART：测 prompt injection、tool/browser agent safety transfer。
- ST-WebAgentBench：测 Completion Under Policy 和 Risk Ratio。
- MCP Security Bench / MCPX KIT：测 tool-description poisoning、tool-return injection、shared-context isolation。
- VPI-Bench / RedTeamCUA：测 visual injection 和 hybrid web-OS side-effect gate。
- BLIND-ACT / Decepticon：测 ambiguity、dark pattern、execution-first bias。

## 9. 到 2026-09-25 的最小落地路线

现在距离 2026-09-25 约 7 周半，建议按最小可发表路线推进：

1. 2026-08-02 到 2026-08-09：实现 H0-H3 最小 harness，至少覆盖 SWE 或 MCPMark 一个任务族。
2. 2026-08-10 到 2026-08-20：跑 pilot，确认 H0-H3 signal 是否明显大于噪声。
3. 2026-08-21 到 2026-08-31：扩到第二个任务族和第二个模型族，形成 Harness Sensitivity 主表。
4. 2026-09-01 到 2026-09-10：做 H4 runtime search 和 held-out transfer。
5. 2026-09-11 到 2026-09-17：补安全/provenance diagnostic 和 trace/process table。
6. 2026-09-18 到 2026-09-25：写作、消融、失败案例、appendix 和 camera-ready-style cleanup。

最重要的里程碑不是“大系统做完”，而是 2026-08-20 前拿到一个可靠 signal：固定模型和预算时，H0-H3 的差异足够大，并且 trace 能解释差异来自哪里。

## 10. 最大风险与应对

### 风险 1：AI Harness Engineering 太近

这个 prior 已经在 SWE 里形式化 H0-H3 harness 和 trace episode package。我们的差异必须是：

- 跨 domain：SWE + web/tool + security diagnostic。
- 跨 provider：不同 tool-call surface 和 model family。
- H4 optimization：不是只定义 harness 等级，而是优化 runtime policy。
- sensitivity/transfer：把 harness 当可测变量，而不是只展示系统。

### 风险 2：scope 太大

不要承诺“所有模型所有 runtime”。论文里说 model-agnostic runtime policy，但实验要收紧：

- main：SWE + web/tool。
- appendix：security/provenance、provider surface、trace intervention。
- future：full CUA / enterprise workflow。

### 风险 3：提升被认为来自 verifier 或 context 单点模块

需要做 ablation：

- H1 only tool registry。
- H2 context only。
- H3 contracts + verifier + recovery。
- H3 without recovery。
- H3 without provenance。
- H4 optimized knobs。

这样可以说明 harness 是组合 policy，而不是单个 prompt trick。

## 11. 当前判断

我现在的判断是：能设计出来，而且方向比一开始更清楚。论文最强主线应该是：

> We isolate the harness variable, define replayable runtime traces, and optimize model-agnostic runtime policies under fixed budgets.

中文讲法：

> 我们把 agent runtime 里的 harness 层从工程暗变量抽出来，定义可回放轨迹和可迁移 runtime policy，在固定模型与预算下测量、归因并优化它。

下一步最关键的是尽快做 MVP pilot。只要 H0-H3 在一个主线任务族上跑出稳定差异，并且 trace 能解释失败原因，这个方向就从“好想法”进入“可投稿论文”的轨道。
