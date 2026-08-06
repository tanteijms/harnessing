# 通用 Harness 研究迭代 v21

日期：2026-08-06

## 1. 本轮一句话结论

v21 给 `state_delta` 加了 path-level raw-value budget：

```text
state_delta_max_raw_value_bytes = null | non-negative int
```

这让 `full` 模式不再是“永远写原始 before/after”，而是变成：

```text
small changed leaf -> raw before / after
large changed leaf -> hash / type / size evidence
```

核心意义：

> Evidence policy should be budgeted at the path level, because real agent state can contain large or sensitive objects.

## 2. 调研定位

这轮继续沿着 harness / trace / evidence 这条线推进：

- [Harness-Bench](https://arxiv.org/abs/2605.27922) 和 [Stop Comparing LLM Agents Without Disclosing the Evaluation Harness](https://arxiv.org/abs/2605.23950)：强调 harness 配置和评测细节本身必须被披露。
- [Meta-Harness](https://arxiv.org/abs/2603.28052) 和 [Agentic Harness Engineering](https://arxiv.org/abs/2604.25850)：把 traces / observability 放进 harness 优化回路。
- [HarnessFix](https://arxiv.org/abs/2606.06324)：从 failed trajectories 诊断并 scoped repair。
- [ECLoop](https://arxiv.org/abs/2607.28815)：用 evidence-conditioned execution layer 阻止 premature commitment。
- [From Prompts to Contracts](https://arxiv.org/abs/2607.08028)：支持我们把 prompt-only 控制推进成 code-owned contracts 和 validation artifacts。

这几条近邻都指向同一个判断：

```text
trace 不是附属日志，而是 harness 的可验证证据层
```

因此 trace 不能只追求“写得全”，还必须能表达：

- 可审计性
- 隐私暴露
- artifact cost
- 预算约束
- 可复现实验配置

## 3. 本轮痛点

v19 / v20 已经有：

```text
full      = full raw leaf values
compact   = changed path + hash/type
hash_only = namespace hash only
```

但这还不够细：

- `full` 在大对象上会爆 artifact。
- `compact` 虽然安全，但会牺牲所有 leaf 的可读性，即使某些小字段完全可以保留。
- `hash_only` 更粗，只适合批量有效性检查，不适合定位问题。

真实 runtime 更需要的是混合策略：

```text
small leaf values stay readable
large leaf values become proof-carrying hashes
```

这就是 path-level raw-value budget。

## 4. 本轮实现

新增到 `HarnessPolicyConfig`：

```python
state_delta_max_raw_value_bytes: Optional[int] = None
```

新增 / 修改核心函数：

```text
harness_runtime/core.py
- json_value_size_bytes(...)
- budgeted_value_delta(...)
- validate_state_delta_raw_value_budget(...)
- mapping_delta(..., max_raw_value_bytes=...)
- state_delta(..., max_raw_value_bytes=...)
- HarnessRuntime.state_delta_for_trace(...)
```

runner 新增 CLI：

```bash
python3 scripts/run_fixture_benchmark.py \
  --state-delta-verbosity full \
  --state-delta-max-raw-value-bytes 128 \
  ...

python3 scripts/run_policy_diagnostic_benchmark.py \
  --state-delta-max-raw-value-bytes 128 \
  ...

python3 scripts/run_h3_ablation_benchmark.py \
  --state-delta-max-raw-value-bytes 128 \
  ...
```

validator 新增检查：

```text
policy_config.state_delta_max_raw_value_bytes
must be null or a non-negative integer
```

metrics 新增：

```text
state_delta_policy
by_state_delta_policy
raw_values_omitted_nodes
omitted_raw_value_bytes
```

这样 `full` 和 `full:max_raw=128` 不会在统计表里混成一个桶。

## 5. Trace 表达

未超预算：

```json
{
  "before": "small old value",
  "after": "small new value"
}
```

超预算：

```json
{
  "before_hash": "...",
  "after_hash": "...",
  "before_type": "str",
  "after_type": "str",
  "before_size_bytes": 50012,
  "after_size_bytes": 50011,
  "raw_value_budget_bytes": 128,
  "raw_values_omitted": true
}
```

这个设计保留了四种证据：

- path: 哪个 state leaf 变了
- hash: before/after 可验证
- type: 变更类型可见
- size: 原始值规模可见

但不暴露原始大值。

## 6. 实验

为了证明 budget 在大对象上有意义，我生成了一个临时 large-object fixture：

```text
/tmp/harness_large_state_budget_fixture_v21.jsonl
scenario = mcpmark_large_database_state_delta_budget_stress
large field ~= 50KB
```

三种配置：

```bash
python3 scripts/run_fixture_benchmark.py \
  --fixture /tmp/harness_large_state_budget_fixture_v21.jsonl \
  --ranker none \
  --level H3 \
  --state-delta-verbosity full \
  --output-dir /tmp/harness_raw_budget_v21_full

python3 scripts/run_fixture_benchmark.py \
  --fixture /tmp/harness_large_state_budget_fixture_v21.jsonl \
  --ranker none \
  --level H3 \
  --state-delta-verbosity full \
  --state-delta-max-raw-value-bytes 128 \
  --output-dir /tmp/harness_raw_budget_v21_budgeted

python3 scripts/run_fixture_benchmark.py \
  --fixture /tmp/harness_large_state_budget_fixture_v21.jsonl \
  --ranker none \
  --level H3 \
  --state-delta-verbosity compact \
  --output-dir /tmp/harness_raw_budget_v21_compact
```

三者 policy behavior 完全一致：

```text
success_rate = 1.0
postcondition_failures = 1
recovery_events = 1
```

validator：

```text
validated = 3 scenario artifact dirs
errors = []
```

## 7. Evidence-cost table

命令：

```bash
python3 scripts/measure_trace_artifacts.py \
  /tmp/harness_raw_budget_v21_full \
  /tmp/harness_raw_budget_v21_budgeted \
  /tmp/harness_raw_budget_v21_compact
```

结果：

```text
policy            trace_bytes  state_delta_bytes  raw_nodes  raw_bytes  hash_nodes  omitted_nodes  omitted_bytes
full              706332       301768             3          300085     0           0              0
full:max_raw=128  407145       2544               0          0          3           3              300085
compact           406803       2226               0          0          3           0              0
```

关键解释：

- `full:max_raw=128` 把 `state_delta_bytes` 从 301768 降到 2544。
- raw state value nodes 从 3 降到 0。
- 被省略的原始值规模被记录为 `omitted_raw_value_bytes = 300085`。
- budgeted full 与 compact 的 trace size 接近，但 budgeted full 仍允许小 leaf 保持 raw 可读。
- H3 success 没有变化，说明这是 evidence policy 变化，不是 runtime 行为变化。

## 8. 重要边界

当前 budget 只治理：

```text
event.state_delta
```

它还没有治理：

```text
event.action.args
summary.tool outputs / args
state.json final snapshot
```

因此大对象 stress 里，`trace_bytes` 仍然较高，因为 action args 里还带着大工具参数。

这不是这轮的失败，而是下一轮很明确的入口：

```text
action-argument redaction / hashing
```

如果把 action args 也纳入 evidence budget，trace 总大小应该能进一步下降。

## 9. 对论文创新点的增量

v21 让 evidence policy 更像一个真正的 runtime policy：

```text
not only what action is allowed
but also what evidence is recorded
and under what budget
```

现在 novelty stack 可以写成：

```text
tool contracts             = permission semantics
tool executors             = execution semantics
executor scope             = authority boundary
required-before/after      = state transition contract
state hash/delta           = evidence semantics
state delta verbosity      = evidence granularity
raw-value byte budget      = evidence cost and exposure control
trace schema               = reproducibility semantics
policy config / ablation   = experimental-variable semantics
```

一句论文式表达：

> A universal harness should expose evidence as a budgeted policy surface, so auditors can trade off readability, raw-state exposure, and artifact cost without changing task behavior.

## 10. 下一步

优先级：

1. 做 action-argument redaction / hashing，解决大工具参数仍撑大 trace 的问题。
2. 加 per-namespace verbosity，例如 files=compact, memory=hash_only, database=budgeted full。
3. 加 top-k changed paths，避免超大 nested object 产生过多 path edges。
4. 把 evidence-cost metrics 写入 benchmark summary / ablation summary。
5. 接真实 benchmark subset，再复测 `score / validity / exposure / cost`。
