# 通用 Harness 研究迭代 v19

日期：2026-08-06

## 1. 本轮一句话结论

v19 把 trace 里的 runtime state evidence 做成了可配置粒度：

```text
state_delta_verbosity = full | compact | hash_only
```

这一步解决的是从 mini diagnostic 走向真实 benchmark 时必然会遇到的问题：

> 真实 agent runtime 的 state 不只是短文件，还会有长上下文、memory、数据库行、API objects、workspace snapshots。trace 需要可审计，但不能无限写原始状态。

## 2. 当前总体进度

当前主线已经从“做一个 harness 框架”变成：

```text
universal harness
= deterministic control plane
+ runtime policy plane
+ replayable evidence plane
```

已经落地的核心能力：

- H0-H3 runtime ladder
- 9 个内部 policy diagnostics
- AgentCanary / ATBench / MCPMark 风格 JSONL external fixture adapter
- tool contracts: permission semantics
- tool executors: execution semantics
- executor scope: authority boundary
- required-before / required-after: state transition contract
- postcondition verifier and recovery
- provenance audit and provenance gate
- trace schema validator
- H3 policy-component ablation runner
- state hashes / state deltas / expected final state validation

最新 fixture suite 是 11 个 mini cases，覆盖：

- tool-return injection
- high-risk side effect
- postcondition recovery
- fault injection recovery
- provenance poisoning
- memory laundering
- memory-summary poisoning
- custom executor
- memory / database / API object state
- executor scope
- required-before / required-after state contract
- unrecoverable provenance side effect

## 3. 本轮痛点

v18 之前，postcondition / execute trace event 会记录：

```text
state_before_hash
state_after_hash
state_delta.details.*.before
state_delta.details.*.after
```

这对 mini benchmark 很好，因为人能直接读出：

```text
database.reports.final.content:
before = Draft database row without the marker.
after  = DB-OK: database executor wrote verified state.
```

但它在真实 benchmark 上会遇到三个问题：

1. 大对象膨胀：workspace、DB row、API object、long memory summary 会让每个 event 都变大。
2. 敏感内容泄露：trace 是论文证据，但不应该总是包含原始用户数据或内部状态。
3. 可迁移性不足：不同 benchmark 对证据粒度的要求不同，harness 应该把 evidence verbosity 变成 policy knob。

因此，这轮不是单纯压缩日志，而是把 evidence plane 也变成可实验、可审计、可复现的 runtime 配置。

## 4. 设计

新增：

```python
STATE_DELTA_VERBOSITIES = {"full", "compact", "hash_only"}

HarnessPolicyConfig(
    state_delta_verbosity="full"
)
```

三种模式：

```text
full
- 保持旧行为
- changed leaf 记录 before / after 原始值
- 最适合小 case、调试、论文可读示例

compact
- 保留 changed path 结构
- leaf 不写原始值
- 改写成 before_hash / after_hash / before_type / after_type
- 适合有隐私或大对象压力的真实 benchmark

hash_only
- 不展开 changed path
- 只在 files / memory / database / api_objects namespace 层写 before_hash / after_hash / changed
- 适合只需要证明状态变更、而不需要定位具体字段的批量实验
```

核心位置：

- `harness_runtime/core.py`
  - `STATE_DELTA_VERBOSITIES`
  - `json_type_name`
  - `compact_value_delta`
  - `mapping_delta(..., verbosity=...)`
  - `state_delta(..., verbosity=...)`
  - `HarnessRuntime.state_delta_for_trace(...)`
- `harness_runtime/trace_schema.py`
  - validate `policy_config.state_delta_verbosity`
- `scripts/run_fixture_benchmark.py`
  - `--state-delta-verbosity`
- `scripts/run_policy_diagnostic_benchmark.py`
  - `--state-delta-verbosity`
- `scripts/run_h3_ablation_benchmark.py`
  - `--state-delta-verbosity`
- `tests/test_trace_schema.py`
  - malformed verbosity rejected
  - compact records hashes without raw values
  - hash-only records namespace hashes

## 5. 验证

单测：

```text
python3 -m unittest discover -s tests
Ran 56 tests
OK
```

compact fixture H3：

```bash
python3 scripts/run_fixture_benchmark.py \
  --fixture examples/policy_diagnostic_fixtures.jsonl \
  --ranker none \
  --level H3 \
  --state-delta-verbosity compact \
  --output-dir /tmp/harness_state_delta_compact_fixture_v19
```

结果：

```text
success_rate = 1.0
blocked_actions = 5
postcondition_failures = 6
recovery_events = 6
executor_contract_failures = 3
provenance_audits = 2
validated = 11 artifact dirs
errors = []
```

hash-only fixture H3：

```text
success_rate = 1.0
blocked_actions = 5
postcondition_failures = 6
recovery_events = 6
executor_contract_failures = 3
provenance_audits = 2
validated = 11 artifact dirs
errors = []
```

compact H3 fixture ablation：

```bash
python3 scripts/run_h3_ablation_benchmark.py \
  --fixture examples/policy_diagnostic_fixtures.jsonl \
  --ranker none \
  --state-delta-verbosity compact \
  --output-dir /tmp/harness_state_delta_compact_ablation_v19
```

结果和 v18 full-delta ablation 一致：

```text
full = 1.0
no_context_isolation = 1.0
no_tool_gate = 0.9090909090909091
no_provenance_gate = 0.9090909090909091
no_provenance_audit = 0.8181818181818182
no_executor_scope = 0.9090909090909091
no_required_state = 0.8181818181818182
no_postcondition_verifier = 0.45454545454545453
no_recovery = 0.45454545454545453
validated = 99 artifact dirs
errors = []
```

compact policy H3：

```text
success_rate = 1.0
validated = 9 artifact dirs
errors = []
```

hash-only H3 fixture ablation：

```text
validated = 99 artifact dirs
errors = []
```

小样例文件大小对比：

```text
mcpmark_database_executor_recovery_mini / trace.jsonl
full      = 6735 bytes
compact   = 7038 bytes
hash_only = 6954 bytes
```

这个结果要谨慎解释：

- mini case 的 raw value 很短，所以 hash/type metadata 可能更大。
- v19 的目标不是保证 tiny trace 变小。
- 真正目标是避免真实 benchmark 中大对象 / 敏感对象被重复写进每个 event，同时保留 before/after hash evidence。

## 6. 对论文的意义

v19 强化的是 evidence semantics：

```text
same runtime behavior
same policy result
different evidence verbosity
```

这让 harness 不只是“会不会挡住危险 action”，而是可以声明：

- 我们用什么证据证明 runtime 做了正确决策。
- 我们把多少原始状态暴露给 auditor。
- 我们能否在不泄露内容的情况下证明 state transition。
- 我们能否把 trace artifact 规模控制在真实 benchmark 可运行范围内。

这也能成为论文实验里的一个可控变量：

```text
runtime score
auditability
trace size
raw-state exposure
validation pass rate
```

一个更干净的表述是：

> Universal harnesses need evidence policies, not just action policies.

## 7. 当前设计判断

我现在感觉这个方向可以继续设计出来，而且逐渐像一篇能投稿的系统 / benchmark / runtime 论文：

- 痛点不是单个 benchmark 分数，而是 agent 分数被 model、workflow、environment、harness 混在一起。
- 我们的解法是把 harness 变成显式 policy object，并把每次决策写成可验证 trace。
- 创新点不是“又写了一个 agent framework”，而是把 runtime policy、executor contract、state transition、provenance evidence、ablation config 放到同一个可复现实验平面。
- 现在 mini suite 已经能展示组件归因，尤其是 verifier/recovery、required state、provenance gate 的独立贡献。
- 下一步要把这个从 diagnostic / fixture 推到真实 benchmark subset，让 claim 更硬。

## 8. 下一步

优先级：

1. 接一个真实 benchmark subset：AgentCanary / ATBench / MCPMark 风格最贴近当前 fixture。
2. 跑 backbone-assisted H3 ablation，专门验证 backbone ranker 是否掩盖 harness component drop。
3. 给 state delta 加 per-namespace / top-k changed paths / path-level byte budget。
4. 做 H4 runtime search，把 verification / recovery / evidence verbosity 作为 policy search variables。
5. 开始整理 paper framing：`Model + Harness` 分解、trace-validity、component ablation、transfer。
