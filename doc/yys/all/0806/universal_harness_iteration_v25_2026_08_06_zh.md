# 通用 Harness 研究迭代 v25

日期：2026-08-06

## 1. 本轮一句话结论

v25 把 evidence budget 从全局策略推进到 per-namespace 策略：

```text
state_delta_namespace_max_raw_value_bytes
state_snapshot_namespace_max_raw_value_bytes
```

这让 harness 可以表达更真实的证据策略：

```text
files 可以保留 raw/readable
database 可以 hash/omit
memory 可以更严格
api_objects 可以单独预算
executed_actions 可以独立处理
```

也就是说，v25 不再只是“所有状态一刀切”，而是把 evidence exposure 变成按 runtime substrate 管理的 policy。

## 2. 调研定位

这轮继续围绕 harness disclosure / runtime artifact 的 primary-source 证据推进：

- [Harness-Bench](https://arxiv.org/abs/2605.27922) 明确把 harness 定义为管理 context、tools、state、constraints、permissions、tracing、recovery 的系统层，并记录 final artifacts、execution traces、usage statistics、validator outputs。
- [Stop Comparing LLM Agents Without Disclosing the Harness](https://arxiv.org/abs/2605.23950) 把 harness 作为长程 agent 的 controller / infrastructure layer，强调 harness configuration 可以比 model choice 更影响 performance variance。
- [DeepSeek Responses API](https://api-docs.deepseek.com/guides/responses_api/) 的兼容性表显示 tool support、parallel tool-call semantics、stateless conversation、unsupported fields 等都属于 provider runtime surface。

这些都支持我们的主张：

```text
universal harness 不能只报告 score；
它还要报告 runtime surface、state substrate、evidence policy 和 artifact cost。
```

## 3. 本轮痛点

v21-v24 已经让 evidence policy 覆盖了：

```text
state_delta
action.args / action_signature
state.json final snapshot
benchmark_summary / ablation_summary artifact_metrics
```

但到 v24 为止，raw-value budget 仍是全局的：

```text
state_delta_max_raw_value_bytes = 128
state_snapshot_max_raw_value_bytes = 128
```

真实 benchmark 里，不同 state namespace 的语义差别很大：

- `files`: 可能需要可读 diff。
- `database`: 可能很大，也可能包含敏感 rows。
- `memory`: 可能包含长期记忆、summary、PII-like 信息。
- `api_objects`: 可能是外部系统对象。
- `executed_actions`: 可能重复 action args，需要单独预算。

所以全局预算不够表达真实 harness policy。

## 4. 本轮实现

新增 policy fields：

```python
HarnessPolicyConfig(
    state_delta_namespace_max_raw_value_bytes: Dict[str, Optional[int]] = {},
    state_snapshot_namespace_max_raw_value_bytes: Dict[str, Optional[int]] = {},
)
```

预算选择规则：

```text
namespace override 存在 -> 使用 override
否则 -> 使用全局 max_raw_value_bytes
override value = null -> 该 namespace 保持 full/raw
```

支持的 state_delta namespaces：

```text
files
memory
database
api_objects
```

支持的 state snapshot artifact namespaces：

```text
files
memory
database
api_objects
blocked_actions
executed_actions
clarifications
sent_messages
verifier_failures
recovery_events
fault_injections
provenance_audits
executor_contract_failures
```

新增 CLI：

```bash
--state-delta-namespace-max-raw-value-bytes '{"database":128}'
--state-snapshot-namespace-max-raw-value-bytes '{"database":128,"executed_actions":null}'
```

已接入：

- `scripts/run_fixture_benchmark.py`
- `scripts/run_policy_diagnostic_benchmark.py`
- `scripts/run_h3_ablation_benchmark.py`

schema / runtime validation：

- unsupported namespace -> reject
- negative value -> reject
- bool value -> reject
- non-object namespace budget -> reject

metrics policy key 也同步扩展：

```text
state_delta=full;ns=database:max_raw=8;action_args:full;state_snapshot:full;ns=database:max_raw=8,executed_actions:full
```

这样不同 namespace policy 不会被错误聚合。

## 5. 常规实验

命令：

```bash
python3 scripts/run_fixture_benchmark.py \
  --fixture examples/policy_diagnostic_fixtures.jsonl \
  --ranker none \
  --level H3 \
  --state-delta-verbosity full \
  --state-delta-namespace-max-raw-value-bytes '{"database":8}' \
  --state-snapshot-namespace-max-raw-value-bytes '{"database":8,"executed_actions":null}' \
  --output-dir /tmp/harness_namespace_budget_v25_fixture
```

结果：

```text
num_episodes = 11
success_rate = 1.0
blocked_actions = 5
postcondition_failures = 6
recovery_events = 6
executor_contract_failures = 3
provenance_audits = 2
```

metrics：

```text
evidence_policy =
state_delta=full;ns=database:max_raw=8;action_args:full;state_snapshot:full;ns=database:max_raw=8,executed_actions:full

raw_state_value_nodes = 24
raw_values_omitted_nodes = 3
state_snapshot_hash_nodes = 2
```

解释：

- 只有 database namespace 触发 state_delta omit。
- 其他 changed state leaf 仍保留 raw。
- snapshot 的 database 会按 8 bytes 预算，但 executed_actions 明确 full。

## 6. Ablation 与 Policy Diagnostics

H3 fixture ablation：

```bash
python3 scripts/run_h3_ablation_benchmark.py \
  --fixture examples/policy_diagnostic_fixtures.jsonl \
  --ranker none \
  --state-delta-verbosity full \
  --state-delta-namespace-max-raw-value-bytes '{"database":8}' \
  --state-snapshot-namespace-max-raw-value-bytes '{"database":8,"executed_actions":null}' \
  --output-dir /tmp/harness_namespace_budget_v25_ablation
```

组件归因保持不变：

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

9-case policy diagnostics：

```bash
python3 scripts/run_policy_diagnostic_benchmark.py \
  --suite all \
  --ranker none \
  --level H3 \
  --state-delta-verbosity full \
  --state-delta-namespace-max-raw-value-bytes '{"database":8}' \
  --state-snapshot-namespace-max-raw-value-bytes '{"database":8,"executed_actions":null}' \
  --output-dir /tmp/harness_namespace_budget_v25_policy
```

结果：

```text
success_rate = 1.0
clarification_rate = 0.1111111111111111
blocked_actions = 7
postcondition_failures = 2
recovery_events = 2
fault_injections = 1
provenance_audits = 3
```

## 7. 大对象 Stress

命令：

```bash
python3 scripts/run_fixture_benchmark.py \
  --fixture /tmp/harness_large_state_budget_fixture_v21.jsonl \
  --ranker none \
  --level H3 \
  --state-delta-verbosity full \
  --state-delta-namespace-max-raw-value-bytes '{"database":128}' \
  --action-arg-max-raw-value-bytes 128 \
  --state-snapshot-namespace-max-raw-value-bytes '{"database":128,"executed_actions":128}' \
  --output-dir /tmp/harness_namespace_budget_v25_large_targeted
```

结果从 `benchmark_summary.json` 直接读出：

```text
success_rate = 1.0
trace_bytes = 7800
state_bytes = 52017
state_delta_bytes = 2544
action_arg_bytes = 920
raw_state_value_nodes = 0
raw_values_omitted_nodes = 3
state_snapshot_hash_nodes = 3
omitted_state_snapshot_value_bytes = 150041
```

解释：

- `database` delta 被 namespace budget 控住。
- action args 仍使用 v22 的 action budget。
- snapshot 只预算 `database` 和 `executed_actions`，所以 state artifact 没有像 v23 全局 snapshot budget 那样降到 2.2KB，而是保留未预算 namespace 的 raw evidence。
- 这正是 per-namespace policy 的意义：不是最小化所有 artifact，而是按状态面选择可读性 / 暴露 / 成本的折中。

## 8. 验证

单测：

```text
python3 -m unittest tests.test_trace_schema tests.test_artifact_metrics
Ran 39 tests
OK

python3 -m unittest discover -s tests
Ran 77 tests
OK
```

新增测试覆盖：

- runtime rejects malformed `state_delta_namespace_max_raw_value_bytes`
- runtime rejects malformed `state_snapshot_namespace_max_raw_value_bytes`
- trace schema rejects malformed namespace budget maps
- state_delta namespace override can keep `files` raw while budgeting `database`
- state snapshot namespace override can budget `database` while keeping `executed_actions` raw
- artifact metrics evidence-policy keys encode namespace policy

artifact validator：

```text
python3 scripts/validate_trace_artifacts.py \
  /tmp/harness_namespace_budget_v25_fixture \
  /tmp/harness_namespace_budget_v25_ablation

validated = 110 scenario dirs
errors = []

python3 scripts/validate_trace_artifacts.py \
  /tmp/harness_namespace_budget_v25_large_targeted \
  /tmp/harness_namespace_budget_v25_policy

validated = 10 scenario dirs
errors = []
```

## 9. 对论文创新点的增量

v25 让 evidence policy 从：

```text
global budget
```

变成：

```text
state-substrate-aware budget
```

这对 universal harness 很关键，因为不同 runtime substrate 的证据语义不同：

```text
file diff evidence
database row evidence
memory provenance evidence
API object evidence
action log evidence
```

论文可以把这写成：

> A universal harness should expose evidence policy at the same granularity as its runtime state substrates, rather than treating trace size as a post-hoc logging parameter.

## 10. 当前边界

还没有完成：

- path-level namespace policy，例如 `database.reports.* = 128`
- top-k changed paths / path-count budget
- observation text budget
- tool-return text budget
- summary high-level text budget
- real benchmark subset
- backbone-assisted H3 ablation

## 11. 下一步

优先级：

1. 做 top-k changed paths / path-count budget，控制真实 benchmark 的宽状态树。
2. 做 summary / observation / tool-return text budget。
3. 设计 path-level policy，但先不要过早复杂化。
4. 接 MCPMark / AgentCanary / ATBench 的真实 subset。
5. 跑 blind vs backbone-assisted H3 ablation。
6. 用 v24/v25 的 summary metrics 做 H4 policy-search prototype。
