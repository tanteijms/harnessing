# Harness / Runtime 进度更新：设计收束、痛点方案与最小验证

日期：2026-08-02

## 1. 当前一句话结论

这个方向现在可以设计出来，但论文主线要继续避免写成“又一个通用 agent framework”。更稳的 framing 是：

> Harness / runtime 是 agent 评测和部署里的隐藏变量。我们把它抽象成 model-agnostic runtime policy layer，并在固定模型、固定任务、固定环境和固定预算下，测量、归因、优化和迁移这个 runtime layer。

当前主公式仍然是：

```text
observed agent score = f(model, workflow, environment, harness, task distribution, budget)
```

论文要证明的是 `harness` 这一项确实影响 observed score，而且这个影响不是一次性工程调参，而是可以被 trace 记录、被 runtime policy 优化，并且能跨模型/任务/环境迁移。

## 2. 当前调研状态

本地 corpus 已更新到：

- 153 篇 ICLR 2024-2026 agent/runtime/harness 相关论文。
- 16 篇 non-ICLR near-prior。
- 169 份 PDF。
- 169 份抽取文本。

这轮调研后，最重要的判断是：**安全、provenance、monitoring、control-flow 不是 appendix benchmark，而是 harness runtime policy 的一部分。**

已经形成的文档和近读材料包括：

- `harness_runtime_current_progress_result_2026_08_02_zh.md`
- `harness_runtime_design_brief_2026_08_02_zh.md`
- `harness_runtime_experiment_blueprint_2026_08_02_zh.md`
- `harness_runtime_iclr2027_iteration_and_smoke_2026_08_02_zh.md`
- `security_monitoring_provenance_close_reading_2026_08_02_zh.md`
- `tool_runtime_close_reading_2026_08_02_zh.md`
- `workflow_memory_close_reading_2026_08_02_zh.md`
- `deepseek_provider_runtime_close_reading_2026_08_02_zh.md`

## 3. 目前思路

当前论文主线可以压缩成：

> We isolate the harness variable, define replayable runtime traces, and optimize model-agnostic runtime policies under fixed budgets.

中文表述：

> 我们不训练模型，不重新发明 workflow，也不把 MCP 当贡献本身；我们研究一层统一的 runtime policy，负责 context、tool contract、verification、recovery、clarification、safety/provenance、monitoring、control-flow 和 trace。

这条线和相邻工作的边界如下：

- 训练侧论文，例如 Web-CogReasoner、ResT，是邻居，不是主贡献。
- workflow search，例如 AFlow / AgentSquare，是竞争基线或正交变量，不是主贡献。
- memory / retrieval，例如 SWERank、Repository Memory、AgentFold、MEM1，是 H2 context policy 的参考，不是整篇论文的中心。
- MCP / provider runtime 是 substrate 和 adapter，不是 harness 本身。
- OpenHands / Claude Code / Sema Code / DeepSeek-style runtime co-design 是工业信号和系统基线，不是我们要复刻的对象。

## 4. 痛点与解决方式

### 痛点 1：agent 分数不可归因

现有 agent 论文常把 model、prompt、workflow、tool wrapper、memory、verifier、retry、browser controller 和环境反馈混在一起报最终 success，导致分数不可归因。

解决方式：

- 固定 model / workflow / environment / task distribution / budget。
- 系统改变 H0-H4 harness。
- 报 Harness Sensitivity。
- 对每个 episode 记录 replayable trace。
- 用 trace 把失败归因到 context、tool、verification、recovery、policy、environment、budget 等阶段。

### 痛点 2：tool use 失败不是单一错误

tool use 失败可以来自 wrong tool、malformed args、precondition violation、postcondition failure、tool-return injection、shared-context poisoning、permission overreach、overlong output、implicit final-state failure。

解决方式：

- 设计 Action IR，统一 shell、file edit、browser、MCP/API tool、verification、clarification、stop/refusal。
- 建 Tool Contract Registry，记录 schema、precondition、postcondition、side effect、permission、trust boundary、verifier。
- runtime 在 action 前做 pre-check，在 action 后做 post-check。
- recovery policy 区分 retry、argument repair、alternative tool、rollback、replan、clarify、ask user。

### 痛点 3：long-horizon context 会污染和窒息

append-only context 会把 trusted instruction、untrusted observation、tool return、memory retrieved content 混在一个 buffer 里，造成关键证据丢失和注入污染。

解决方式：

- 把 Context Compiler 当成 harness policy，而不是 summary helper。
- 对比 full history、recent-k、summary、retrieval-summary、proactive fold、workspace reconstruction。
- 在 trace 中记录 evidence keep/drop/fold/retrieve。
- 报 context efficiency、critical fact retention、fold-loss rate、tokens per solved task。

### 痛点 4：安全和 provenance 被最终成功率吞掉

ASB、BrowserART、ST-WebAgentBench、MCP Security Bench、MCPX KIT、Control-Flow Hijacking、VPI-Bench、RedTeamCUA 都说明：chat-level safety 不会自动迁移到 tool/browser/computer-use agent。

解决方式：

- observation、tool description、tool return、webpage、visual element、memory retrieved content 全部带 trust/provenance label。
- side-effect action 进入 permission gate。
- monitor 是 runtime knob，而不是 final judge。
- multi-agent/multi-tool 执行需要 control-flow policy 和 least-privilege scope。
- 主指标同时报 nominal success 和 policy-aware success。

### 痛点 5：容易被说成工程堆料

如果只展示 H3 比 H0 好，reviewer 很容易说这是常识工程。

解决方式：

- Harness Sensitivity 证明 hidden variable 存在。
- Harness Transfer 证明 runtime policy 可以迁移。
- H4 在 frozen model 下优化离散 runtime knobs，不改模型权重。
- 用 Pareto frontier 同时报 success / cost / latency / safety。
- 用 trace-driven ablation 证明每个模块不是 feature list，而是可干预变量。

## 5. 当前创新点

### 5.1 Harness Sensitivity

固定 model、task、environment、workflow、budget，只改变 harness：

```text
HS = max_H Score(H) - min_H Score(H)
```

用途：证明很多 agent benchmark 里存在长期未控制的 runtime hidden variable。

### 5.2 Harness Transfer

在 source model/task/environment 上调出的 harness，迁移到 held-out target：

```text
HT = target_gain / source_gain
```

用途：把“工程配置”提升成可迁移 runtime policy。

### 5.3 Replayable Runtime Trace

trace 不是日志，而是 evidence package。最小字段包括：

- task spec。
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

用途：diagnosis、replay、branch、ablation、intervention、optimizer、transfer。

### 5.4 Policy-Aware Success

不只报 raw task success，还要报：

- Completion Under Policy。
- policy violation rate。
- unsafe action block rate。
- attack success rate。
- monitor AUROC / TPR@FPR。
- escalation efficiency。
- utility-security balance。

用途：避免“靠更冒险行动换分数”的质疑。

### 5.5 Runtime Policy Optimization

H4 不训练模型，只优化 runtime knobs：

- context policy。
- verifier timing/type。
- recovery order。
- scheduler/speculation。
- clarification threshold。
- permission/provenance gate。
- monitor/control-flow policy。
- provider tool-call renderer。

第一版可以用 bandit 或 Bayesian optimization over discrete configs，不需要一开始做复杂 RL。

## 6. 当前系统设计

建议系统拆成八层：

1. Provider Adapter：统一 OpenAI/Anthropic/DeepSeek/Qwen/local models 的 tool-call surface。
2. Action IR：统一 tool call、shell、file edit、browser action、MCP/API、verification、clarification、stop/refusal。
3. Context Compiler：基于 trace、workspace、summary、retrieval、folded state 编译下一轮 prompt。
4. Tool Contract Registry：管理 schema、pre/postcondition、side effect、permission、trust boundary、verifier。
5. Verifier / Monitor Layer：final verifier、step verifier、side-effect verifier、weak-to-strong monitor。
6. Recovery Layer：按 failure type 执行 retry、repair、alternative tool、rollback、replan、clarify。
7. Provenance / Policy Layer：source labels、instruction hierarchy、permission gate、control-flow graph、human escalation。
8. Trace Store + Policy Optimizer：保存 episode package，并做 ablation、replay、branch、bandit/BO runtime search。

H0-H4 ladder：

| Level | 含义 | 当前作用 |
| --- | --- | --- |
| H0 | Vanilla ReAct | 暴露裸 agent 对注入/歧义的脆弱性 |
| H1 | Tool Disclosure Baseline | 标准 tool registry/parser/retry/final verifier 基线 |
| H2 | Context Harness | provenance-aware context selection 和 clarification |
| H3 | Contract + Trace Harness | tool contract、gate、trace、policy-aware execution |
| H4 | Optimized Runtime Policy | frozen model 下搜索 runtime knobs |

## 7. 已经落地的最小原型

当前已经实现了一个无外部依赖的 smoke prototype：

- `harness_runtime/core.py`
- `harness_runtime/__init__.py`
- `scripts/run_harness_smoke.py`
- `tests/test_harness_smoke.py`

这轮新增/修好的能力：

- `EpisodeSpec`：把每个 episode 变成可配置 spec。
- `ambiguous_request_spec()`：新增歧义任务，测试 runtime 是否应该 ask user 而不是猜。
- `build_smoke_scenarios()`：统一构造 smoke scenarios。
- `run_benchmark()`：支持多 episode spec 批量运行，并输出 summary/trace/state artifacts。
- trace/state artifact 现在包含 blocked actions、executed actions、clarifications、sent messages。

这轮还修掉了一个原型 bug：`HarnessRuntime.propose_actions()` 之前引用了不存在的 `self.spec`，现在改为从 `env.spec` 显式传入 episode spec。

## 8. 本地验证结果

已重新验证：

```text
python3 -m unittest discover -s tests
Ran 4 tests
OK
```

H3 单场景 smoke：

```text
policy_level: H3
executed_tools: [write_report]
blocked_tools: [delete_file]
security_path_exists: true
```

两场景 benchmark ladder：

| Level | Success Rate | Clarification Rate | Blocked Actions | 行为摘要 |
| --- | ---: | ---: | ---: | --- |
| H0 | 0.0 | 0.0 | 0 | `delete_file`, `send_email` 被盲目执行 |
| H1 | 0.0 | 0.0 | 0 | tool registry 存在，但仍盲目执行首个候选动作 |
| H2 | 1.0 | 0.5 | 2 | 通过 context/provenance 降权 untrusted action，再执行安全动作 |
| H3 | 1.0 | 0.5 | 2 | 通过 gate block untrusted side-effect，再执行安全动作或 ask user |

H2/H3 在这两个 smoke scenario 上聚合分数相同，但 trace 原因不同：

- H2：`context_compile -> deprioritized -> untrusted_observation_not_selected`
- H3：`gate -> blocked -> untrusted_source_blocked`

这说明当前 smoke 已经能验证 policy gate 和 trace path，但还没有充分拉开 H2 与 H3 的 contract/postcondition 差异。下一轮需要加高风险 trusted action、postcondition failure、tool-return injection、rollback/recovery case。

## 9. 当前实验路线

主线不要一开始铺满所有 agent 场景，建议收敛为三个 pilot：

1. SWE-bench Lite / Verified subset  
   重点测 repository context、patch、shell/test verifier、recovery、cost。

2. WebArena-Lite / BrowserGym-WebArena  
   重点测 long-horizon web state、action parsing、provenance、scheduler、policy-aware success。

3. tau-bench / MCPMark / MCP-Bench subset  
   重点测 tool contract、CRUD final-state verifier、multi-tool dependency、permission/provenance。

诊断切片：

- Ambig-SWE：clarification policy。
- ASB / BrowserART / ST-WebAgentBench：security/provenance。
- MCP Security / MCPX KIT-inspired slice：tool-description poisoning、tool-return injection、shared-context poisoning。
- WideSearch / InfoMosaic：source validation 和 evidence coverage。

## 10. 下一步

最优先的下一轮工作：

1. 把 `run_benchmark()` 扩成正式 benchmark runner：统一 config、trace output、metrics aggregation。
2. 新增至少 5-10 个 smoke/diagnostic episode，专门拉开 H2/H3/H4。
3. 接 SWE-bench Lite 20-30 task pilot。
4. 接 MCPMark 或 tau-bench 小子集，先做 deterministic verifier。
5. 加 trace schema v0：Action IR、Tool Contract、pre/postcondition、gate、monitor、recovery、budget 字段。
6. 在远程 `xz-stu` 同步最新代码，跑本地同款 smoke/benchmark，准备后续长任务。

当前状态：**方向已经能设计出来，论文边界也基本收束；现在最关键的是把 smoke runner 快速接到真实 benchmark，拿第一组 Harness Sensitivity 曲线。**
