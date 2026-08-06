# Universal Harness 上下文交接

日期：2026-08-06

## 1. 当前一句话

我们现在的主线已经比较清楚：

```text
把 harness 做成 model-agnostic runtime policy layer，并在固定模型、固定任务、固定环境、固定预算下，研究不同 runtime policy 如何改变 agent 的成功率、安全性、可复现性和证据成本。
```

这不是单纯做一个 agent 框架，而是把 harness 从“隐形工程细节”提升成可披露、可测量、可优化、可迁移的研究对象。

## 2. 痛点

当前 agent benchmark / agent framework 里最核心的问题是：

- 模型分数经常混进了 harness 差异，导致跨模型比较不干净。
- tool schema、context isolation、memory、sandbox、recovery、verifier、trajectory logging 往往没有作为可控变量披露。
- prompt injection / tool-return injection / memory poisoning / provenance mismatch 这些失败不是模型单点问题，而是 runtime policy 问题。
- 长 trajectory、state delta、tool args、observation text、summary text 会让 artifact 成本和隐私暴露失控。
- prompt-only control 很难审计；真正能复现实验的是 code-owned contract、validator、trace 和 artifact schema。

所以我们的切入点是：

```text
harness policy 不只决定“能不能执行工具”，还决定观察什么、保存什么、验证什么、恢复什么、证明什么、暴露多少原始证据。
```

## 3. 当前方案

把 harness 拆成 H0-H3 ladder：

- H0：无上下文隔离 / 弱工具门控 / 弱 verifier。
- H1：基础工具选择。
- H2：加入部分 context / gate / verification。
- H3：完整 runtime policy，包含 context isolation、tool gate、provenance audit、executor contract、postcondition verifier、recovery、state evidence 和 artifact validation。

核心设计面：

- `policy_config`：把 runtime policy 做成显式配置。
- `trace.v1`：所有 episode 生成可验证 trace。
- `summary.json` / `state.json`：和 trace 一起组成 artifact package。
- `validate_trace_artifacts.py`：反向检查 trace / summary / state 的一致性。
- `measure_trace_artifacts.py`：度量成功率之外的 evidence cost / raw exposure。
- H3 ablation：把收益拆到 policy component。
- JSONL fixture adapter：对接 AgentCanary / ATBench / MCPMark-style mini cases。

当前最像论文贡献的 claim：

```text
Universal harnesses should expose both action policy and evidence policy:
the former controls what the agent may do, while the latter controls what the runtime proves, stores, and leaks.
```

## 4. 调研结论

已经读到的近邻给我们的方向提供了几个支点：

- Harness-Bench / Stop Comparing LLM Agents Without Disclosing the Harness：支持把 harness effect 单独测出来，并要求 benchmark 披露 harness。
- Meta-Harness / Agentic Harness Engineering / Adaptive Auto-Harness：说明 harness 可以被搜索、演化和持续优化。
- From Prompts to Contracts / Deterministic Control Plane：支持把 contract、validator、permission、phase gate 放到 code-owned runtime，而不是只靠 prompt。
- HarnessFix / AgentCheck：支持 trace-grounded diagnosis、scoped repair、fault-injection 和 mitigation loop。
- Control-theoretic harness / ECLoop：支持把 context assembly、evidence-conditioned execution 看成 runtime controller。
- memory / provenance / prompt-injection 方向近邻：支持 persistent memory、summary consolidation 和 provenance mismatch 是真实安全面。
- DeepSeek / provider runtime 文档：tool-call schema、thinking/context retention、conversation state、unsupported fields、sandbox/trajectory 都属于 runtime surface。

当前调研判断：

```text
最可打的创新不是再证明 harness matters，而是提出一个统一 runtime harness 设计，让 action policy、state policy、evidence policy 和 verifier/recovery policy 可以一起被实验、消融和迁移。
```

## 5. 已开发能力

目前 repo 已有：

- H0-H3 runtime ladder。
- 9-case policy diagnostics。
- postcondition verifier。
- recovery to next candidate。
- provenance-aware gating。
- executor pre/post contract。
- scope allowlist / forbidden mutation guard。
- required-before / required-after state constraint。
- non-file runtime state：`memory`、`database`、`api_objects`。
- recursive `state_delta.details`。
- `trace.v1` validator。
- tool accounting cross-check。
- external JSONL fixture adapter。
- H3 policy-component ablation runner。
- artifact metrics。
- compact metrics embedded into benchmark / ablation summaries。
- env-only backbone adapter skeleton。

v21-v27 这一段主要把 evidence policy 做实：

- v21：`state_delta_max_raw_value_bytes`。
- v22：`action_arg_max_raw_value_bytes`。
- v23：artifact metrics embedded into benchmark summary。
- v24：final `state.json` snapshot budget。
- v25：per-namespace state evidence budgets。
- v26：state-delta path-count / top-k changed-path budget。
- v27：observation / tool-return / summary text evidence budgets。
- v28：`readable_full` / `bounded_readable` / `compact_private` evidence profiles。

## 6. 最新 v27 结果

v27 新增三个 policy fields：

```text
observation_text_max_raw_value_bytes
tool_return_text_max_raw_value_bytes
summary_text_max_raw_value_bytes
```

预算外文本不再写原文，而是写：

```json
{
  "text_hash": "...",
  "text_size_bytes": 12331,
  "text_budget_bytes": 64,
  "raw_text_omitted": true
}
```

关键点：

- trace 的 observe event 现在可以记录 budgeted `observation_text`。
- tool-return 来源 observation 可以用更严格预算覆盖。
- `summary.json` 和 `benchmark_summary.json` 写盘时预算长文本。
- in-memory `HarnessResult.summary` 仍保持 raw，避免改变 verifier / success API 语义。
- artifact metrics 现在统计 trace text / summary text 的 raw exposure 与 omitted bytes。

v27 常规结果：

```text
11-case external fixture H3:
success_rate = 1.0
blocked_actions = 5
postcondition_failures = 6
recovery_events = 6
executor_contract_failures = 3
provenance_audits = 2

9-case policy diagnostics H3:
success_rate = 1.0
clarification_rate = 0.1111111111111111
blocked_actions = 7
postcondition_failures = 2
recovery_events = 2
fault_injections = 1
provenance_audits = 3
```

long-text stress：

```text
long_raw:
  success_rate = 1.0
  trace_bytes = 117859
  summary_bytes = 39616
  raw_trace_text_value_bytes = 12331
  raw_summary_text_value_bytes = 33833

long_budget:
  success_rate = 1.0
  trace_bytes = 105687
  summary_bytes = 6150
  raw_trace_text_value_bytes = 0
  raw_summary_text_value_bytes = 9
  omitted_trace_text_value_bytes = 12331
  omitted_summary_text_value_bytes = 33824
```

解释：

- behavior 不变，success 仍是 1.0。
- summary artifact 明显变小。
- raw text exposure 基本归零。
- trace 仍有一部分大，是因为 action args 可能携带长文本；这需要和 v22 action-arg budget 组合。

## 7. 当前开发验证

最新本地验证：

```text
python3 -m unittest discover -s tests
Ran 92 tests
OK
```

artifact validator：

```text
regular v27 roots:
validated = 119 scenario dirs
errors = []

long-text stress roots:
validated = 2 scenario dirs
errors = []
```

新增测试覆盖：

- runtime rejects malformed text raw-value budgets。
- trace schema rejects malformed text budget config。
- tool-return observation text is hashed/omitted without leaking raw text。
- summary artifact budgets `report_text` / `expected_files`。
- artifact metrics count omitted trace text and summary text。
- evidence policy key encodes text budgets。

## 8. 当前不足

还没完成的关键点：

- path selector policy：例如只保留某些 state path 的 raw value。
- real benchmark subset：现在还是 AgentCanary / ATBench / MCPMark-style mini projection。
- blind vs backbone-assisted H3 ablation：backbone ranker 会提前吃掉部分 control-plane 信号，需要分开评估。
- H4 policy search：在 success / trace bytes / raw exposure / path fan-out 之间找 Pareto frontier。

## 9. 下一步建议

短期最值得做：

1. 用 `bounded_readable` 接第一个真实 benchmark subset。
2. 保留 `readable_full` / `compact_private` 做 profile ablation。
3. 跑 blind / backbone-assisted 两组 H3 ablation，避免 backbone 把 harness 效果遮掉。
4. 开始 H4：把 harness policy 和 evidence profile 一起当搜索变量，优化 success、artifact cost、raw exposure。

这条线已经能设计出来，而且目前不是只有概念：已有 runtime、fixture、validator、metrics、ablation、v21-v27 的 evidence-policy 原型，以及 v28 的 evidence profile。下一步的重点是把实验从 toy/projection 推到真实 benchmark subset，并把 H4 policy search 做成论文里的方法模块。

## 10. 安全备注

backbone endpoint、API key、proxy 等都应只通过环境变量或本地 shell 配置注入，不写入 md、trace artifact、commit 或 benchmark summary。
