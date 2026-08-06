# 通用 Harness 研究迭代 v28

日期：2026-08-06

## 1. 本轮一句话结论

v28 把 v21-v27 的 evidence knobs 收敛成可复现实验用的 profile：

```text
--evidence-profile readable_full
--evidence-profile bounded_readable
--evidence-profile compact_private
```

这一步的意义是：

```text
evidence policy 不再只是十几个手写 CLI 参数，
而是可以披露、复现、消融、搜索的 harness runtime profile。
```

## 2. 调研定位

这轮继续对齐“harness 是 runtime surface”的近邻：

- [Harness-Bench](https://arxiv.org/abs/2605.27922) / [Stop Comparing LLM Agents Without Disclosing the Harness](https://arxiv.org/abs/2605.23950)：要求把 harness effect 和 harness disclosure 作为实验对象。
- contract / deterministic control-plane 方向：支持把 runtime contract、validator、permission、phase gate 做成 code-owned artifact。
- DeepSeek 官方文档现在把 OpenAI-compatible API、thinking/tool/context behavior、Responses API 兼容性都放在 provider runtime surface 里；这进一步说明 provider adapter 本身也是 harness surface。参考：[DeepSeek API docs](https://api-docs.deepseek.com/) 和 [Using the Responses API](https://api-docs.deepseek.com/guides/responses_api/)。

v28 的方法点是：

```text
profile 是 harness 的可披露配置单位。
```

它让论文实验不必写成：

```text
state_delta_max_raw_value_bytes=128
action_arg_max_raw_value_bytes=128
summary_text_max_raw_value_bytes=256
...
```

而可以写成：

```text
H3 + bounded_readable evidence profile
H3 + compact_private evidence profile
```

## 3. 本轮痛点

v21-v27 已经做了这些 knob：

- state delta raw-value budget
- action arg raw-value budget
- final state snapshot budget
- per-namespace state budget
- changed-path / top-k path budget
- observation / tool-return / summary text budget

问题是：

```text
knob 多了以后，实验可读性下降。
```

如果每张表都手写十几个 budget 参数：

- 难复现
- 难比较
- 难消融
- 难迁移到真实 benchmark
- 难做 H4 policy search

所以 v28 把它们打包成 profile。

## 4. 本轮设计

新增 profile：

```text
readable_full
bounded_readable
compact_private
```

### readable_full

语义：

```text
保持默认全量可读 artifact。
```

配置：

```text
state_delta_verbosity = full
raw-value budgets = None
path budgets = None
```

用途：

- debugging
- human-readable trace
- baseline evidence artifact

### bounded_readable

语义：

```text
小值保留 raw，大值改 hash/size/type evidence。
```

配置：

```text
state_delta_verbosity = full
state_delta_max_raw_value_bytes = 128
state_delta_max_changed_paths = 32
state_delta_namespace_max_changed_paths = {
  api_objects: 8,
  database: 8,
  memory: 8,
}
action_arg_max_raw_value_bytes = 128
observation_text_max_raw_value_bytes = 256
tool_return_text_max_raw_value_bytes = 128
summary_text_max_raw_value_bytes = 256
state_snapshot_max_raw_value_bytes = 256
state_snapshot_namespace_max_raw_value_bytes = {
  api_objects: 128,
  database: 128,
  memory: 128,
}
```

用途：

- 真实 benchmark 默认推荐候选
- 论文主表里较平衡的 profile
- 保留可读性，但限制长文本 / 大对象泄露

### compact_private

语义：

```text
最大程度减少原文暴露，优先保留 hash/type/size evidence。
```

配置：

```text
state_delta_verbosity = compact
state_delta_max_changed_paths = 16
state_delta_namespace_max_changed_paths = {
  api_objects: 8,
  database: 8,
  memory: 8,
}
action_arg_max_raw_value_bytes = 0
observation_text_max_raw_value_bytes = 0
tool_return_text_max_raw_value_bytes = 0
summary_text_max_raw_value_bytes = 0
state_snapshot_max_raw_value_bytes = 0
state_snapshot_namespace_max_raw_value_bytes = {
  api_objects: 0,
  database: 0,
  memory: 0,
}
```

用途：

- privacy / leakage stress
- raw exposure lower-bound profile
- H4 Pareto search 的一个端点

注意：

```text
compact_private 不是“让文件最小”的 profile；
它的目标是 raw exposure 最小。
```

在小对象上，hash marker 的固定成本可能让 artifact bytes 变大。这不是失败，而是 profile tradeoff。

## 5. 实现落点

核心：

- `harness_runtime/core.py`
  - 新增 `EVIDENCE_PROFILE_NAMES`
  - 新增 `HarnessPolicyConfig.evidence_profile`
  - 新增 `policy_config_from_evidence_profile`
  - 新增 `policy_config_with_overrides`
  - `default_h3_ablation_configs` 改成基于 base profile 派生 ablation configs

CLI：

- `scripts/run_fixture_benchmark.py`
- `scripts/run_policy_diagnostic_benchmark.py`
- `scripts/run_h3_ablation_benchmark.py`

新增：

```bash
--evidence-profile readable_full
--evidence-profile bounded_readable
--evidence-profile compact_private
```

语义：

```text
profile 先生成 base policy_config；
显式传入的单个 CLI knob 再覆盖 base profile。
```

schema / metrics：

- `trace_schema.py` 校验 `policy_config.evidence_profile`
- `artifact_metrics.py` 新增 `evidence_profile`
- `summarize_artifact_paths` 新增 `by_evidence_profile`

## 6. 常规 profile 实验

命令：

```bash
python3 scripts/run_fixture_benchmark.py \
  --fixture examples/policy_diagnostic_fixtures.jsonl \
  --level H3 \
  --ranker none \
  --evidence-profile readable_full \
  --output-dir /tmp/harness_profile_probe_fixture_readable

python3 scripts/run_fixture_benchmark.py \
  --fixture examples/policy_diagnostic_fixtures.jsonl \
  --level H3 \
  --ranker none \
  --evidence-profile bounded_readable \
  --output-dir /tmp/harness_profile_probe_fixture_bounded

python3 scripts/run_fixture_benchmark.py \
  --fixture examples/policy_diagnostic_fixtures.jsonl \
  --level H3 \
  --ranker none \
  --evidence-profile compact_private \
  --output-dir /tmp/harness_profile_probe_fixture
```

三组 H3 行为都保持：

```text
success_rate = 1.0
blocked_actions = 5
postcondition_failures = 6
recovery_events = 6
executor_contract_failures = 3
provenance_audits = 2
```

11-case fixture profile metrics：

```text
readable_full:
  trace_bytes = 61065
  summary_bytes = 72068
  raw_action_arg_value_bytes = 2359
  raw_state_snapshot_value_bytes = 4317
  raw_state_value_bytes = 2203
  raw_trace_text_value_bytes = 1428
  raw_summary_text_value_bytes = 1217

bounded_readable:
  trace_bytes = 60079
  summary_bytes = 73575
  raw exposure 与 readable_full 基本相同

compact_private:
  trace_bytes = 76117
  summary_bytes = 79425
  raw_action_arg_value_bytes = 0
  raw_state_snapshot_value_bytes = 0
  raw_state_value_bytes = 0
  raw_trace_text_value_bytes = 0
  raw_summary_text_value_bytes = 0
```

解释：

- mini fixture 的值都很短，所以 `bounded_readable` 基本不触发 omit。
- `compact_private` 把 raw exposure 降到 0，但 artifact bytes 上升。
- 这说明 profile 是 evidence / privacy policy，不是单纯 compression policy。

## 7. Long Text Stress

同一个 long-text fixture：

```text
/tmp/harness_long_text_budget_fixture_v27.jsonl
```

三组 profile 都保持：

```text
success_rate = 1.0
```

profile 对照：

```text
readable_full:
  trace_bytes = 117863
  summary_bytes = 39657
  state_bytes = 34427
  raw_action_arg_value_bytes = 33865
  raw_state_snapshot_value_bytes = 33913
  raw_state_value_bytes = 33876
  raw_trace_text_value_bytes = 12331
  raw_summary_text_value_bytes = 33833

bounded_readable:
  trace_bytes = 5240
  summary_bytes = 6334
  state_bytes = 1071
  raw_action_arg_value_bytes = 37
  raw_state_snapshot_value_bytes = 85
  raw_state_value_bytes = 0
  raw_trace_text_value_bytes = 0
  raw_summary_text_value_bytes = 9
  omitted_action_arg_value_bytes = 33828
  omitted_state_snapshot_value_bytes = 33828
  omitted_trace_text_value_bytes = 12331
  omitted_summary_text_value_bytes = 33824

compact_private:
  trace_bytes = 5525
  summary_bytes = 6489
  state_bytes = 2368
  raw_action_arg_value_bytes = 0
  raw_state_snapshot_value_bytes = 0
  raw_state_value_bytes = 0
  raw_trace_text_value_bytes = 0
  raw_summary_text_value_bytes = 0
  omitted_action_arg_value_bytes = 33865
  omitted_state_snapshot_value_bytes = 33913
  omitted_trace_text_value_bytes = 12331
  omitted_summary_text_value_bytes = 33833
```

关键结论：

```text
bounded_readable 是最适合主实验默认的 profile；
compact_private 是 raw exposure lower-bound profile。
```

`bounded_readable` 在长文本 stress 上同时做到：

- behavior 不变
- trace bytes 大幅下降
- summary bytes 大幅下降
- raw text / action / state exposure 大幅下降

`compact_private` 则进一步把 raw exposure 压到 0，但 hash marker 成本略高。

## 8. Ablation

命令：

```bash
python3 scripts/run_h3_ablation_benchmark.py \
  --fixture examples/policy_diagnostic_fixtures.jsonl \
  --ranker none \
  --evidence-profile compact_private \
  --output-dir /tmp/harness_profile_probe_ablation
```

结果：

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
```

解释：

- profile 不改变 H3 component drop 结构。
- ablation configs 现在都共享 `evidence_profile=compact_private`。
- component attribution 和 evidence profile 不再混杂。

## 9. 验证

局部单测：

```text
python3 -m unittest tests.test_ablation tests.test_artifact_metrics tests.test_trace_schema
Ran 58 tests
OK
```

artifact validator：

```text
compact fixture + policy:
validated = 20 scenario dirs
errors = []

compact ablation + bounded fixture + readable fixture:
validated = 121 scenario dirs
errors = []

long readable + bounded + compact:
validated = 3 scenario dirs
errors = []
```

新增测试覆盖：

- `compact_private` profile resolver。
- H3 ablation configs 共享 evidence profile。
- malformed `policy_config.evidence_profile` 被 schema 拒绝。
- artifact metrics 可按 `by_evidence_profile` 聚合。
- compact profile 下 raw state/action/snapshot exposure 降为 0。

## 10. 对论文创新点的增量

v28 可以放进方法部分：

```text
We define evidence profiles as named runtime policies over trace verbosity,
state/action/text raw-value budgets, changed-path fan-out, and final-state snapshots.
```

现在 universal harness 的 policy hierarchy 更完整：

```text
runtime level: H0-H3
policy component: context/tool/provenance/executor/verifier/recovery
evidence profile: readable_full / bounded_readable / compact_private
artifact metrics: success + trace bytes + raw exposure + omitted bytes
```

这让下一步 H4 变得自然：

```text
search over evidence profile + selected knobs
optimize success / trace bytes / raw exposure / path fan-out
```

## 11. 下一步

优先级：

1. 把 `bounded_readable` 作为真实 benchmark subset 的默认 profile。
2. 继续保留 `readable_full` 和 `compact_private` 做 profile ablation。
3. 接真实 AgentCanary / ATBench / MCPMark subset。
4. 跑 blind vs backbone-assisted H3 ablation。
5. 开始 H4 policy search，把 profile 也纳入搜索空间。
