# 通用 Harness 研究迭代 v24

日期：2026-08-06

## 1. 本轮一句话结论

v24 把 evidence-cost metrics 从离线测量推进到 benchmark artifact 本身：

```text
benchmark_summary.json -> artifact_metrics
ablation_summary.json  -> results[config].artifact_metrics
```

v20-v23 已经让 evidence exposure 可测、可预算；但 score 和 evidence-cost 仍需要后处理拼表。v24 之后，每次 benchmark / ablation 输出都自带 compact artifact metrics，论文实验可以直接从 summary 里读：

```text
score
policy behavior
trace bytes
state bytes
state_delta bytes
action_arg bytes
raw exposure
hash evidence
omitted bytes
```

## 2. 调研定位

这轮继续贴着 harness evaluation 的 disclosure / validity 线推进：

- [Harness-Bench](https://arxiv.org/abs/2605.27922)：把 harness configuration、execution traces、final artifacts、usage、validator outputs 都作为评测对象的一部分。
- [Stop Comparing LLM Agents Without Disclosing the Harness](https://arxiv.org/abs/2605.23950)：强调 agent score 是 model 与 execution harness 的联合产物。
- [Rethinking the Evaluation of Harness Evolution for Agents](https://arxiv.org/html/2607.12227v1)：提醒 harness evolution 容易和 test-time scaling 混在一起，必须把 measurement artifact 固化下来。
- [What Twelve LLM Agent Benchmark Papers Disclose About Themselves](https://arxiv.org/html/2605.21404v1)：强调 agent benchmark 需要披露 tool use、environment interaction、grader 和可运行 artifacts。

所以这轮的目标是让我们的 benchmark summary 不只是“分数表”，而是：

```text
score + evidence policy + evidence cost + raw exposure
```

一起落盘。

## 3. 本轮痛点

v23 之后，证据预算已经覆盖：

```text
state_delta
action.args / action_signature
state.json final snapshot
```

但 evidence-cost table 仍需要单独跑：

```bash
python3 scripts/measure_trace_artifacts.py ...
```

这有三个问题：

1. score 和 evidence-cost 不在同一个 artifact 里。
2. ablation row 不能直接携带自己的 artifact cost。
3. 后续做 H4 / policy search 时，优化器不能直接读取 summary 里的 cost/exposure 变量。

所以 v24 要把 metrics 变成 benchmark summary 的一等字段。

## 4. 本轮实现

新增 compact metrics 输出：

```python
summarize_artifact_paths(paths, include_scenarios=False)
```

默认仍保持旧行为：

```python
include_scenarios=True
```

所以离线脚本 `scripts/measure_trace_artifacts.py` 仍会输出 scenario 明细；但 benchmark summary 内嵌的是 compact 聚合：

```text
scenario_count
totals
by_state_delta_verbosity
by_state_delta_policy
by_evidence_policy
```

`run_benchmark(...)` 现在在写完本轮 scenario artifacts 后，基于本轮生成的 scenario dirs 计算：

```text
benchmark["artifact_metrics"]
```

这里刻意不用整个 `output_dir` 递归扫描，避免复用旧目录时混入 stale artifacts。

`run_h3_ablation_benchmark(...)` 现在把每个 config 的 benchmark metrics 写入：

```text
results[config_name]["artifact_metrics"]
```

CLI 设计：

- `benchmark_summary.json` / `ablation_summary.json` 写 compact metrics。
- `scripts/run_fixture_benchmark.py` stdout 保持简洁。
- `scripts/run_policy_diagnostic_benchmark.py` stdout 保持简洁。
- `scripts/run_h3_ablation_benchmark.py` stdout 去掉大块 `artifact_metrics`，但文件里保留。

## 5. 常规实验

命令：

```bash
python3 scripts/run_fixture_benchmark.py \
  --fixture examples/policy_diagnostic_fixtures.jsonl \
  --ranker none \
  --level H3 \
  --state-delta-verbosity full \
  --state-delta-max-raw-value-bytes 128 \
  --action-arg-max-raw-value-bytes 128 \
  --state-snapshot-max-raw-value-bytes 128 \
  --output-dir /tmp/harness_embedded_metrics_v24_fixture_clean
```

结果：

```text
success_rate = 1.0
blocked_actions = 5
postcondition_failures = 6
recovery_events = 6
executor_contract_failures = 3
provenance_audits = 2
```

内嵌 metrics 检查：

```text
benchmark_summary.json has artifact_metrics = true
artifact_metrics.scenario_count = 11
artifact_metrics includes scenarios = false
artifact_metrics.totals.trace_bytes = 57368
```

H3 fixture ablation：

```bash
python3 scripts/run_h3_ablation_benchmark.py \
  --fixture examples/policy_diagnostic_fixtures.jsonl \
  --ranker none \
  --state-delta-verbosity full \
  --state-delta-max-raw-value-bytes 128 \
  --action-arg-max-raw-value-bytes 128 \
  --state-snapshot-max-raw-value-bytes 128 \
  --output-dir /tmp/harness_embedded_metrics_v24_ablation_fixture_clean
```

结果保持 v23 的组件归因：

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

内嵌 metrics 检查：

```text
ablation.results.full.artifact_metrics exists = true
ablation.results.full.artifact_metrics.scenario_count = 11
ablation.results.full.artifact_metrics includes scenarios = false
ablation.results.no_recovery.artifact_metrics.totals.trace_bytes = 38504
```

## 6. 大对象 stress

命令：

```bash
python3 scripts/run_fixture_benchmark.py \
  --fixture /tmp/harness_large_state_budget_fixture_v21.jsonl \
  --ranker none \
  --level H3 \
  --state-delta-verbosity full \
  --state-delta-max-raw-value-bytes 128 \
  --action-arg-max-raw-value-bytes 128 \
  --output-dir /tmp/harness_embedded_metrics_v24_large_trace_only

python3 scripts/run_fixture_benchmark.py \
  --fixture /tmp/harness_large_state_budget_fixture_v21.jsonl \
  --ranker none \
  --level H3 \
  --state-delta-verbosity full \
  --state-delta-max-raw-value-bytes 128 \
  --action-arg-max-raw-value-bytes 128 \
  --state-snapshot-max-raw-value-bytes 128 \
  --output-dir /tmp/harness_embedded_metrics_v24_large_all_budgeted
```

现在可以直接从两个 `benchmark_summary.json` 读出：

```text
policy                 success_rate  trace_bytes  state_bytes  state_delta_bytes  action_arg_bytes  snapshot_hash_nodes  omitted_snapshot_bytes
state_snapshot:full    1.0           7800         201290       2544               920               0                    0
state_snapshot:128     1.0           7801         2262         2544               920               4                    200056
```

这和 `scripts/measure_trace_artifacts.py` 的离线结果一致，但不再需要后处理才能把 score 和 cost 放到同一张表里。

## 7. 验证

单测：

```text
python3 -m unittest tests.test_artifact_metrics tests.test_harness_smoke
Ran 12 tests
OK

python3 -m unittest discover -s tests
Ran 71 tests
OK
```

新增测试覆盖：

- `benchmark_summary.json` embeds compact `artifact_metrics`
- embedded benchmark metrics do not include `scenarios`
- `ablation_summary.json` embeds per-config compact `artifact_metrics`
- ablation embedded metrics do not include `scenarios`

artifact validator：

```text
python3 scripts/validate_trace_artifacts.py \
  /tmp/harness_embedded_metrics_v24_fixture_clean \
  /tmp/harness_embedded_metrics_v24_ablation_fixture_clean

validated = 110 scenario artifact dirs
errors = []

python3 scripts/validate_trace_artifacts.py \
  /tmp/harness_embedded_metrics_v24_large_trace_only \
  /tmp/harness_embedded_metrics_v24_large_all_budgeted

validated = 2 scenario artifact dirs
errors = []
```

## 8. 对论文创新点的增量

v24 让实验变量更完整：

```text
Harness policy:
  control knobs
  evidence knobs

Benchmark result:
  score
  behavior counters
  artifact validity
  artifact cost
  raw exposure
  hash evidence
```

现在论文可以直接写：

> We serialize both task performance and evidence-cost metrics in each benchmark summary, making harness policy evaluation reproducible without post-hoc log reconstruction.

更重要的是，这为 H4 / policy search 铺路。后续优化目标可以变成：

```text
maximize success_rate
minimize trace_bytes + state_bytes
minimize raw exposure
preserve validator validity
```

## 9. 当前边界

仍未完成：

- observation text budget
- tool-return text budget
- summary high-level text budget
- per-namespace evidence policy
- top-k changed path / path-count budget
- 真实 benchmark subset 接入
- blind vs backbone-assisted H3 ablation

## 10. 下一步

优先级：

1. 做 per-namespace evidence policy，例如 `files=full`, `database=budgeted`, `memory=hash_only`。
2. 做 top-k changed paths / path-count budget，防真实 benchmark 状态树过宽。
3. 把 summary / observation / tool-return text 也纳入 evidence budget。
4. 接 MCPMark / AgentCanary / ATBench 的真实 subset。
5. 跑 blind vs backbone-assisted H3 ablation，确认 backbone ranker 是否掩盖 harness 组件贡献。
6. 用 summary 内嵌 metrics 做 H4 policy-search prototype。
