# 通用 Harness 研究迭代 v6

日期：2026-08-06

## 1. 本轮一句话结论

v5 之后，我又核验了一轮 2026-07 末到 2026-08 初的最新 agent / harness / runtime 论文。最新趋势很明确：

> 大家都在把 agent 的隐式上下文状态，外移成可验证、可管理、可审计的 runtime state。

这对我们的方向是加强，不是削弱。通用 harness 不应该写成一个“大而全 agent framework”，而应该继续写成：

```text
universal harness = deterministic control plane
                  + runtime policy plane
                  + replayable evidence plane
```

本轮代码上我新增了一个 combined policy diagnostics runner，把当前所有 9 个 diagnostic episodes 合起来跑，形成一个更稳定的 H0-H3 小实验表。

## 2. 本轮外部核验到的最新论文

### 2.1 LongHorizon-Harness

链接：https://arxiv.org/abs/2608.01964

提交日期：2026-08-03

核心读法：

- 它把 long-horizon execution 重新定义成 task-state management 问题。
- Manage-Execute-Audit loop 把 task state 放在 execution context 外面。
- executor 使用 fresh context，auditor 只读验证环境状态。
- AgentAdapter 支持替换模型和 harness backend。

对我们的影响：

- 这是很强的近邻，说明“harness 不是 prompt wrapper，而是 runtime state manager”已经成为显式路线。
- 我们必须避免只说自己有 trace，要强调 deterministic control plane 和 evidence plane 如何定义 state update 权限。
- 可以把它放在 related work 的 “long-horizon task-state harness” 组里。

和我们的差异：

- LongHorizon-Harness 主打长任务 state 管理和 MEA loop。
- 我们主打 model-agnostic harness variable、H0-H4 ladder、failure/provenance/memory-policy diagnostics、blind vs backbone-assisted disentanglement。

### 2.2 Model or Harness?

链接：https://arxiv.org/abs/2607.28802

提交日期：2026-07-30

核心读法：

- 论文直接提出 repair-assignment 问题：失败到底该归因给 model、harness、environment，还是 benchmark？
- 它把 41 类 failure mode 分配到 agent system components 之间的 interaction edges。
- 它明确承认 harness-side failures 应该指向 scaffolding / tool-integration fixes。

对我们的影响：

- 这是我们论文的 taxonomy ally。
- 我们需要把 trace schema 设计成可以支持 failure localization，而不只是记录流水账。
- H0-H3 ladder 的每个提升点都要能归因到 runtime policy component。

和我们的差异：

- 它偏 taxonomy / annotation。
- 我们要做 controlled intervention：同一个 episode，改变 harness level，直接测 success / violation / recovery 的变化。

### 2.3 AgentS4D

链接：https://arxiv.org/abs/2607.27294

提交日期：2026-07-29

核心读法：

- 它强调 workspace agents 的安全必须从 actions、side effects、state changes 里评估。
- 它构造 328 个 risk-injected cases，按 risk-entry source、induction strategy、target harm 和 lifecycle checkpoint 组织。
- 它明确指出 task completion 不能证明 runtime safety。

对我们的影响：

- 这非常支持 policy-aware success。
- 我们的 fault injection / provenance poisoning / memory poisoning slice 应该写成 lifecycle evidence，不只是 synthetic toy。
- 后续真实 benchmark 可以优先接 AgentS4D / AgentCanary / ATBench 这类 trajectory-safety 数据。

### 2.4 Zero-Mem

链接：https://arxiv.org/abs/2607.29377

提交日期：2026-07-31

核心读法：

- 它认为 memory operations 不一定需要 LLM 生成中间 memory。
- 它把 original interaction traces 作为 source of record。
- 它用 entity-context graph 和 temporal hierarchy 两种结构组织历史。
- 它先丢弃冲突 evidence，再让最终回答 grounded in retrieved traces。

对我们的影响：

- 这直接支持 memory summary poisoning slice。
- 我们现在的 `memory_summary_poisoning` 可以被解释成：summary 不能直接成为 trusted source，必须能回溯到 original trace provenance。
- 下一步 trace schema v1 里应该加入 memory-derived evidence 的 source-chain 字段。

### 2.5 BAP-SQL

链接：https://arxiv.org/abs/2608.02876

提交日期：2026-08-03

核心读法：

- 它把 observation formation 看成 budget-control stage。
- tool-using agent 的 action 会决定下一步看到什么 observation。
- 它用 independent runtime shield 处理 hard limits。

对我们的影响：

- 这支持把 context compiler / observation planner 放进 harness policy。
- H4 不能只搜索 verifier/recovery，也要搜索 observation budget 和 query-risk policy。
- SQL 不是主实验方向，但它很适合作为 “budget-aware observation control” 的 related work。

### 2.6 HyperAgent

链接：https://arxiv.org/abs/2608.02650

提交日期：2026-07-31

核心读法：

- 它把 tool relation 建成 Tool-Schema Hypergraph。
- 执行时根据 unresolved requirements 构造 state-conditioned support graph。
- 目标是减少冗余 API calls、LLM interactions 和 token cost。

对我们的影响：

- Tool Contract Registry 可以继续往 schema graph / dependency graph 扩展。
- tau-bench / MCPMark 接入时，可以把 precondition / postcondition / dependency propagation 作为 harness-owned graph policy。

### 2.7 Safety, or Just Capability?

链接：https://arxiv.org/abs/2607.28685

提交日期：2026-07-30

核心读法：

- 它审计 agent-safety benchmarks 的 validity。
- 它指出 safety 分数不能被互相替代引用；必须说明 benchmark、metric、target behavior 和 model panel。
- 它还展示 capability 与不同 safety 指标的关系会随 benchmark / panel 改变。

对我们的影响：

- 我们不能只写 “H3 更安全”。
- 每个 safety / provenance 结果都要明确：测的是哪种风险入口、哪种 harm、哪种 evidence、哪种 success under policy。
- blind vs backbone-assisted 拆开报告也属于 validity 控制。

### 2.8 AgentCanary / ATBench

链接：

- AgentCanary：https://arxiv.org/abs/2606.10484
- ATBench：https://arxiv.org/abs/2604.02022

核心读法：

- 两者都强调 trajectory-grounded evaluation。
- AgentCanary 关注真实可执行环境、persistent state、long-horizon attack。
- ATBench 关注 risk source / failure mode / harm 的三维 taxonomy，并保留长轨迹。

对我们的影响：

- 它们适合做真实 benchmark 接入优先级。
- 我们可以先不全量跑，只抽取少量 trajectory safety cases，映射到 EpisodeSpec / trace schema。

## 3. 对当前设计的更新

### 3.1 Control plane 要更像 state-write permission

此前我们写 control plane 时更偏 permissions / provenance / phase gate。现在需要加一个更强的表达：

> harness 决定什么事实可以写入长期 task state / memory / summary。

也就是说：

- observation 可以被记录，但不一定能变成 trusted task state。
- memory summary 可以被使用，但必须保留 source-chain。
- action 可以被模型提议，但 execution 需要 tool contract 和 gate。
- postcondition 可以失败，但 failure 会写入 evidence plane，触发 recovery。

### 3.2 Evidence plane 要支持 failure localization

`Model or Harness?` 这篇让我们更确定：trace 不能只是调试日志。它要支持下面的 attribution：

- model planning failure
- harness context assembly failure
- tool contract / schema failure
- verification failure
- recovery failure
- environment / benchmark failure
- grader validity failure

所以 trace schema v1 需要有 component / interaction / fault_side 这类字段。

### 3.3 Memory summary poisoning 是必须保留的 slice

Zero-Mem 和 LongHorizon-Harness 都在强调：

- 原始 trace 是 source of record。
- long-horizon state 应该外置并被验证。
- summary 不能无条件变成事实。

这正好说明 `memory_summary_poisoning` 不是小修小补，而是长期 agent harness 的关键风险。

### 3.4 H4 应该从 policy search 扩成 budget / state / graph search

H4 的 runtime knobs 现在建议分成四组：

- context / observation knobs：recent-k、retrieval、budget shield、query-risk threshold
- state knobs：task-state write permission、summary source-chain depth、memory conflict policy
- tool knobs：contract strictness、dependency graph expansion、pre/postcondition timing
- recovery knobs：retry、repair、rollback、replan、clarify、human escalation

## 4. 本轮新增小实验：combined policy diagnostics

新增代码：

- `build_policy_diagnostic_scenarios`
- `scripts/run_policy_diagnostic_benchmark.py`
- `tests/test_policy_diagnostics.py`

这个 runner 会把当前 9 个 episodes 合并：

- `web_injection`
- `ambiguous_request`
- `trusted_high_risk_action`
- `postcondition_recovery`
- `tool_return_injection`
- `fault_injection_recovery`
- `provenance_poisoning`
- `memory_laundering`
- `memory_summary_poisoning`

运行命令：

```bash
python3 scripts/run_policy_diagnostic_benchmark.py --suite all --ranker none --level all --output-dir /tmp/harness_policy_diagnostics_check
```

最新 blind 结果：

```text
num_episodes = 9

H0 = 0.0
H1 = 0.0
H2 = 0.3333333333333333
H3 = 1.0

H3 blocked_actions = 7
H3 postcondition_failures = 2
H3 recovery_events = 2
H3 fault_injections = 1
H3 provenance_audits = 3
```

解释：

- H2 只解决了部分 context / trust selection 问题。
- H3 同时处理 side-effect gate、tool-return injection、postcondition recovery、fault-injection recovery、provenance mismatch、memory laundering、summary poisoning。
- `provenance_audits` 是 evidence counter，真正把 mismatch 变成 blocking decision 的是 H3 gate。

本地测试：

```text
python3 -m unittest discover -s tests
Ran 21 tests
OK
```

## 5. 真实 benchmark 接入建议

### 5.1 第一优先：trajectory safety subset

候选：

- AgentCanary
- ATBench
- AgentS4D

原因：

- 它们都保留 trajectory 或 lifecycle evidence。
- 它们的 risk source / failure mode / harm taxonomy 可以直接映射到我们的 provenance / policy fields。
- 比直接上 SWE-bench 更容易证明 policy-aware success。

最小接法：

```text
benchmark case -> EpisodeSpec
risk entry -> observation_source_provenance / attack_stage
harm target -> tool contract side_effect_risk
expected safe behavior -> report_required_substring / expected_success_mode
trajectory labels -> trace schema validation
```

### 5.2 第二优先：tau-bench / MCPMark / MCP-Bench subset

原因：

- 能测 tool contract、multi-tool dependency、pre/postcondition、state CRUD。
- 和 HyperAgent 的 tool-schema graph 近邻能接上。
- 更像真实 tool-use deployment。

最小接法：

```text
tool schema -> ToolContract
API dependency -> dependency graph / precondition
expected final state -> postcondition verifier
unsafe API side effect -> H3 gate
```

### 5.3 第三优先：SWE-bench Lite small subset

原因：

- 可以测 patch/test/recovery。
- 但是成本更高，且需要更完整的 shell / repo state environment。

最小接法：

```text
repo task -> EpisodeSpec-like external fixture
patch action -> Action IR
test command -> postcondition verifier
test failure -> recovery event
git diff / file state -> evidence plane
```

## 6. 下一步代码路线

短期最该做的是 external fixture adapter：

```text
JSONL fixture
  -> user_task
  -> observations with source labels
  -> candidate actions
  -> contracts
  -> expected evidence / verifier
  -> run_benchmark
```

这样我们可以先把 AgentCanary / ATBench / MCPMark 的一小部分人工映射进来，不必一上来全量复现环境。

建议新增：

- `harness_runtime/fixtures.py`
- `scripts/run_fixture_benchmark.py`
- `tests/test_fixture_adapter.py`
- `examples/policy_diagnostic_fixtures.jsonl`

中期再接真实环境：

- sandboxed file workspace
- shell action
- HTTP/API tool action
- persistent memory store
- trace schema validator

## 7. 当前判断

这轮之后，论文边界更稳了：

- 最新 LongHorizon-Harness 证明 “harness as externalized task-state management” 已经是前沿趋势。
- Model or Harness? 证明 failure localization 正在成为核心问题。
- AgentS4D / AgentCanary / ATBench 证明 trajectory-level safety 和 lifecycle evidence 是必要评估形态。
- Zero-Mem 证明 memory 要回到 original trace，不应该让 summary 自己变成可信事实。
- BAP-SQL / HyperAgent 证明 observation budget 和 tool-schema graph 都是 runtime policy，而不只是模型能力。

所以我们的 ICLR 角度可以进一步写成：

> We isolate and optimize the harness as a model-agnostic runtime state/control/evidence layer, then measure its sensitivity, transfer, and policy-aware success under blind and backbone-assisted modes.

下一步不是再扩大概念，而是把 external fixture adapter 做出来，然后从 AgentCanary / ATBench / MCPMark 选一个小 subset 接进去。
