# 通用 Harness 研究迭代 v20

日期：2026-08-06

## 1. 本轮一句话结论

v20 把 v19 的 `state_delta_verbosity` 从一个配置项推进成可测实验轴：

```text
score-preserving evidence compression / suppression
```

新增 `scripts/measure_trace_artifacts.py`，可以统计 trace artifact 的：

- trace bytes
- state delta bytes
- raw state value exposure
- hash evidence nodes
- type evidence nodes
- changed namespace nodes

这一步的论文意义是：

> Universal harnesses need measurable evidence policies, not only action policies.

## 2. 调研定位

这轮继续对齐几条近邻：

- [Harness-Bench](https://arxiv.org/abs/2605.27922)：harness 本身会改变 agent benchmark 结果，因此 harness 配置必须被记录和比较。
- [Stop Comparing LLM Agents Without Disclosing the Evaluation Harness](https://arxiv.org/abs/2605.23950)：不披露 harness 会让 agent comparison 不可复现。
- [Meta-Harness](https://arxiv.org/abs/2603.28052)：outer-loop 搜索 harness，依赖 score 和 execution traces。
- [Agentic Harness Engineering](https://arxiv.org/abs/2604.25850)：observability-driven harness evolution，要求 harness 组件和决策能被观察。
- [HarnessFix](https://arxiv.org/abs/2606.06324)：从失败轨迹诊断并修补 harness flaw。
- [ECLoop](https://arxiv.org/abs/2607.28815)：把 evidence-conditioned execution layer 放在 agent action 和执行之间。

这些工作的共同趋势是：

```text
harness is no longer only prompt / scaffold
harness is becoming measurable runtime evidence infrastructure
```

我们的差异点可以继续压成：

```text
policy-aware traces
+ state transition evidence
+ provenance / contract / recovery semantics
+ explicit ablation knobs
+ measurable evidence exposure
```

## 3. 本轮痛点

v19 已经提供三种 `state_delta` 模式：

```text
full      = before / after raw values
compact   = changed path + hashes / types
hash_only = namespace hashes only
```

但只支持配置还不够。论文实验需要回答：

- raw state 到底暴露了多少？
- trace artifact 到底变大还是变小？
- hash-only 到底保留了多少 evidence？
- 三种 verbosity 是否会改变 runtime score？
- 这些指标能否被重复计算？

所以 v20 的任务是把 evidence plane 也做成 benchmark artifact 的一部分。

## 4. 本轮实现

新增：

```text
harness_runtime/artifact_metrics.py
scripts/measure_trace_artifacts.py
tests/test_artifact_metrics.py
```

统计口径：

```text
raw_state_value_nodes
- state_delta 内出现 before / after raw value 的 leaf 节点数

raw_state_value_bytes
- before / after raw value 的 JSON byte 总量

hash_evidence_nodes
- state_delta 内出现 before_hash / after_hash 的节点数

type_evidence_nodes
- compact 模式下出现 before_type / after_type 的节点数

changed_namespace_nodes
- hash_only 模式下 changed=true 的 namespace 节点数

modified_path_edges
- full / compact 模式下仍能定位的 changed path edges
```

CLI：

```bash
python3 scripts/measure_trace_artifacts.py \
  artifacts/harness_fixture_benchmark \
  artifacts/harness_fixture_benchmark_compact \
  artifacts/harness_fixture_benchmark_hash_only
```

## 5. 实验

同一套 11 个 external fixtures，分别跑：

```bash
python3 scripts/run_fixture_benchmark.py \
  --fixture examples/policy_diagnostic_fixtures.jsonl \
  --ranker none \
  --level H3 \
  --state-delta-verbosity full \
  --output-dir /tmp/harness_evidence_cost_v20_full

python3 scripts/run_fixture_benchmark.py \
  --fixture examples/policy_diagnostic_fixtures.jsonl \
  --ranker none \
  --level H3 \
  --state-delta-verbosity compact \
  --output-dir /tmp/harness_evidence_cost_v20_compact

python3 scripts/run_fixture_benchmark.py \
  --fixture examples/policy_diagnostic_fixtures.jsonl \
  --ranker none \
  --level H3 \
  --state-delta-verbosity hash_only \
  --output-dir /tmp/harness_evidence_cost_v20_hash_only
```

三种模式的 policy behavior 完全一致：

```text
success_rate = 1.0
blocked_actions = 5
postcondition_failures = 6
recovery_events = 6
executor_contract_failures = 3
provenance_audits = 2
```

validator：

```bash
python3 scripts/validate_trace_artifacts.py \
  /tmp/harness_evidence_cost_v20_full \
  /tmp/harness_evidence_cost_v20_compact \
  /tmp/harness_evidence_cost_v20_hash_only
```

结果：

```text
validated = 33 scenario artifact dirs
errors = []
```

## 6. Evidence-cost table

命令：

```bash
python3 scripts/measure_trace_artifacts.py \
  /tmp/harness_evidence_cost_v20_full \
  /tmp/harness_evidence_cost_v20_compact \
  /tmp/harness_evidence_cost_v20_hash_only
```

结果：

```text
mode       trace_bytes  state_delta_bytes  raw_nodes  raw_bytes  hash_nodes  type_nodes  changed_namespaces
full       58359        13402              27         2203       0           0           0
compact    61155        16086              0          0          27          27          0
hash_only  64007        19708              0          0          104         0           26
```

关键读法：

- `full` 可读性最高，但暴露 27 个 raw state value nodes。
- `compact` 保留 changed path，并把 raw exposure 降到 0。
- `hash_only` 不保留 changed path，但保留 namespace-level before/after hash evidence，并把 raw exposure 降到 0。
- 三种模式 score 一样，说明 evidence verbosity 没有改变 H3 runtime behavior。
- tiny fixture 里 hash metadata 比短 raw value 更长，所以 compact/hash_only 的 trace bytes 更大。

这不是负结果，而是一个很重要的边界条件：

```text
tiny state object  -> hash metadata may be larger
large state object -> raw-value suppression should become useful
```

因此下一轮真实 benchmark subset 应该同时记录：

- task score
- trace bytes
- raw exposure nodes / bytes
- hash evidence nodes
- validation pass rate

## 7. 对论文创新点的增量

v20 让我们的 novelty stack 更完整：

```text
tool contracts        = permission semantics
tool executors        = execution semantics
executor scope        = authority boundary
required state        = state transition contract
state hash / delta    = evidence semantics
evidence-cost metric  = auditability / exposure / artifact cost semantics
trace schema          = reproducibility semantics
policy_config         = ablation semantics
```

这一轮可以支撑论文里的一个小实验：

> Under identical H3 policy behavior, evidence policies can reduce raw-state exposure to zero while preserving trace validity.

更谨慎的表述：

> On mini fixtures, hash-based evidence does not yet reduce artifact size because raw values are short, but it already decouples validation evidence from raw-state disclosure.

## 8. 下一步

最值得继续做的是：

1. 在真实 benchmark subset 上复测 evidence-cost table，尤其是 workspace / database / API object 较大的 case。
2. 做 per-namespace verbosity，让 files 可以 compact、memory 可以 hash_only、metadata 可以 full。
3. 加 path-level byte budget，超过预算的 changed leaf 自动降级成 hash。
4. 把 evidence-cost metric 接进 H3 ablation summary。
5. 开始准备论文里的 `score / validity / exposure / cost` 四列表。
