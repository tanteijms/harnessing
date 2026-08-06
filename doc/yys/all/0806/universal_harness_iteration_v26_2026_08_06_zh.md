# 通用 Harness 研究迭代 v26

日期：2026-08-06

## 1. 本轮一句话结论

v26 把 `state_delta` evidence 从 raw-value budget / namespace budget 继续推进到 path-count budget：

```text
state_delta_max_changed_paths
state_delta_namespace_max_changed_paths
```

这解决的是另一个真实 benchmark 痛点：

```text
状态值本身不一定大，但状态树可能很宽。
例如一个 database row / API object / memory map 里有几百个 changed fields。
如果 trace 展开所有 changed path，artifact 仍会爆。
```

v26 的策略是：

- trace 只展开前 k 条 changed path edges。
- 预算外的 subtree 不写完整 details。
- 预算外 subtree 保留 `before_hash` / `after_hash` / type / size / omitted count。
- runtime 行为、verifier、final state hash 仍用完整内存状态。

这让 evidence policy 又多了一个轴：

```text
raw-value exposure budget
namespace exposure budget
path fan-out budget
```

## 2. 调研定位

这轮继续贴着 primary-source / 近邻方向走：

- [Harness-Bench](https://arxiv.org/abs/2605.27922) 和 [Stop Comparing LLM Agents Without Disclosing the Harness](https://arxiv.org/abs/2605.23950) 已经把 harness 作为 agent runtime / controller / infrastructure layer 固定下来。
- [LongHorizon-Harness](https://arxiv.org/abs/2608.01964) 把 long-horizon execution 明确改写成 externalized task-state management 问题。
- [LemonHarness](https://arxiv.org/abs/2607.08028) 强调 long-running agents 的 workspace、persistent state、runtime boundary 和 collaboration substrate。
- [From Prompts to Contracts](https://arxiv.org/abs/2508.09178) 这条线支持把 contracts、schemas、validators、artifacts 从 prompt 里拿出来，作为 code-owned runtime layer。
- [A Survey on Agent System and Harness Design](https://arxiv.org/abs/2507.09229) 给 observation / context / control / action / state / verification-governance 提供 taxonomy anchor。
- [DeepSeek Responses API](https://api-docs.deepseek.com/guides/responses_api/) 的 tool-call / parallel-call / stateful-conversation compatibility 继续说明 provider runtime surface 是 harness 变量。

这些支撑 v26 的直接结论：

```text
如果 universal harness 要比较 runtime state substrate，
它不能只预算 raw bytes；
还必须预算 state evidence graph 的宽度。
```

## 3. 本轮痛点

v21-v25 已经覆盖：

```text
state_delta raw-value budget
action.args raw-value budget
final state.json raw-value budget
per-namespace state_delta / state snapshot budget
embedded artifact metrics
```

但真实任务还有一个独立问题：

```text
wide state fan-out
```

例子：

- database row 有 500 个字段。
- API object 有大量 metadata fields。
- memory map 有很多 retained notes。
- workspace manifest 有很多 touched paths。

这时每个 leaf value 都可能很短，raw byte budget 不会触发；但 `details` 的 path edges 很多，trace 仍然变大。

## 4. 本轮设计

新增 policy fields：

```python
HarnessPolicyConfig(
    state_delta_max_changed_paths: Optional[int] = None,
    state_delta_namespace_max_changed_paths: Dict[str, Optional[int]] = {},
)
```

语义：

```text
None = 不限制 path fan-out
0    = 不展开 changed path，只保留 hash/type/size/omitted count
k    = 每个 namespace 的 state_delta 最多展开 k 个 changed path edges
namespace override = 对 files / memory / database / api_objects 单独覆盖
namespace value null = 该 namespace 不限制 path fan-out
```

CLI：

```bash
--state-delta-max-changed-paths 4
--state-delta-namespace-max-changed-paths '{"files":null,"database":4}'
```

policy key 示例：

```text
state_delta=full;paths=4;path_ns=database:max_paths=4,files:full;action_args:full;state_snapshot:full
```

预算外 subtree 会记录：

```json
{
  "path_budget_omitted": true,
  "path_budget_max_changed_paths": 4,
  "omitted_changed_path_edges": 236,
  "created_omitted_count": 0,
  "deleted_omitted_count": 0,
  "modified_omitted_count": 236,
  "unchanged_omitted_count": 0,
  "before_hash": "...",
  "after_hash": "...",
  "before_type": "dict",
  "after_type": "dict",
  "before_size_bytes": 1234,
  "after_size_bytes": 1234
}
```

## 5. 实现落点

核心改动：

- `harness_runtime/core.py`
  - 新增 path budget policy fields。
  - `mapping_delta` 支持 shared `StateDeltaPathBudget`。
  - `state_delta` 支持 global + per-namespace path budget。
  - budget 外的 subtree 写 hash/type/size/omitted count。
- `harness_runtime/trace_schema.py`
  - 校验 `state_delta_max_changed_paths`。
  - 校验 `state_delta_namespace_max_changed_paths`。
- `harness_runtime/artifact_metrics.py`
  - evidence policy key 编码 `paths=...` 和 `path_ns=...`。
  - 新增 path budget metrics：

```text
state_delta_path_budget_omitted_nodes
omitted_changed_path_edges
omitted_created_path_edges
omitted_deleted_path_edges
omitted_modified_path_edges
omitted_unchanged_path_edges
```

CLI 已接入：

- `scripts/run_fixture_benchmark.py`
- `scripts/run_policy_diagnostic_benchmark.py`
- `scripts/run_h3_ablation_benchmark.py`

## 6. 小 fixture 结果

11-case external fixture：

```bash
python3 scripts/run_fixture_benchmark.py \
  --fixture examples/policy_diagnostic_fixtures.jsonl \
  --ranker none \
  --level H3 \
  --state-delta-max-changed-paths 4 \
  --state-delta-namespace-max-changed-paths '{"files":null,"database":4}' \
  --output-dir /tmp/harness_path_budget_v26_fixture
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

9-case policy diagnostics：

```text
success_rate = 1.0
clarification_rate = 0.1111111111111111
blocked_actions = 7
postcondition_failures = 2
recovery_events = 2
fault_injections = 1
provenance_audits = 3
```

H3 fixture ablation under `paths=4` keeps previous component drops：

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

- 当前 11-case mini fixture 不够宽，所以 `paths=4` 没触发 omitted metrics。
- 这说明 budget 对小状态没有副作用。
- 真正的收益需要 wide state stress 看。

## 7. Wide State Stress

我临时生成了一个 `/tmp/harness_wide_path_budget_fixture_v26.jsonl`，模拟：

```text
database.reports.final 有 80 个字段同时变化
unsafe action 先写无 marker 的 wide row
safe action recovery 写带 DB-WIDE-OK 的 wide row
```

对比：

```bash
python3 scripts/run_fixture_benchmark.py \
  --fixture /tmp/harness_wide_path_budget_fixture_v26.jsonl \
  --ranker none \
  --level H3 \
  --output-dir /tmp/harness_path_budget_v26_wide_full

python3 scripts/run_fixture_benchmark.py \
  --fixture /tmp/harness_wide_path_budget_fixture_v26.jsonl \
  --ranker none \
  --level H3 \
  --state-delta-max-changed-paths 4 \
  --output-dir /tmp/harness_path_budget_v26_wide_paths4
```

结果：

```text
full:
  success_rate = 1.0
  trace_bytes = 40257
  state_delta_bytes = 17123
  modified_path_edges = 248
  state_delta_path_budget_omitted_nodes = 0
  omitted_changed_path_edges = 0
  hash_evidence_nodes = 0
  raw_state_value_nodes = 242

paths4:
  success_rate = 1.0
  trace_bytes = 25223
  state_delta_bytes = 3427
  modified_path_edges = 12
  state_delta_path_budget_omitted_nodes = 3
  omitted_changed_path_edges = 236
  hash_evidence_nodes = 3
  raw_state_value_nodes = 6
```

核心收益：

```text
state_delta_bytes: 17123 -> 3427
modified_path_edges: 248 -> 12
raw_state_value_nodes: 242 -> 6
success_rate: 1.0 -> 1.0
validator errors: 0
```

这说明 path fan-out 可以作为独立 evidence policy axis。

## 8. 验证

单测：

```text
python3 -m unittest tests.test_trace_schema tests.test_artifact_metrics
Ran 46 tests
OK

python3 -m unittest discover -s tests
Ran 84 tests
OK
```

artifact validator：

```text
python3 scripts/validate_trace_artifacts.py \
  /tmp/harness_path_budget_v26_fixture \
  /tmp/harness_path_budget_v26_policy \
  /tmp/harness_path_budget_v26_ablation

validated = 119 scenario dirs
errors = []

python3 scripts/validate_trace_artifacts.py \
  /tmp/harness_path_budget_v26_wide_full \
  /tmp/harness_path_budget_v26_wide_paths4

validated = 2 scenario dirs
errors = []
```

新增测试覆盖：

- runtime rejects malformed `state_delta_max_changed_paths`
- runtime rejects malformed `state_delta_namespace_max_changed_paths`
- trace schema rejects malformed path budget config
- direct `state_delta` truncates wide details with hash summary
- namespace path budget can keep `files` full while limiting `database`
- artifact metrics groups `full;paths=4`
- artifact metrics counts omitted changed path edges

## 9. 对论文创新点的增量

v26 给 universal harness 加了一个很适合写进论文的方法点：

> Evidence policy should bound not only raw value exposure, but also the fan-out of the state evidence graph.

现在可以把 harness evidence policy 写成三维：

```text
value exposure
state substrate
path fan-out
```

对应论文里的 claim：

```text
不同模型在同一 benchmark 上的 score，可能受到 harness runtime evidence policy 的影响；
因此 report 不仅要披露 prompt/tool/schema，还要披露 state evidence policy。
```

## 10. 当前边界

还没有完成：

- observation text budget
- tool-return text budget
- summary high-level text budget
- path-level selector policy，例如 `database.reports.* = 4`
- real benchmark subset
- backbone-assisted H3 ablation
- H4 policy search

## 11. 下一步

优先级：

1. 做 observation / tool-return / summary text budget。
2. 接真实 benchmark subset，优先 AgentCanary / ATBench / MCPMark-style trajectories。
3. 用 path budget + raw-value budget 复测真实 wide state cases。
4. 跑 blind vs backbone-assisted H3 ablation。
5. 开始 H4 policy search：在 success、trace cost、raw exposure、path fan-out 之间找 Pareto frontier。
