# 通用 Harness 研究迭代 v22

日期：2026-08-06

## 1. 本轮一句话结论

v22 把 action arguments 也纳入 evidence budget：

```text
action_arg_max_raw_value_bytes = null | non-negative int
```

v21 已经能预算化 `state_delta`，但大工具参数仍然会出现在：

```text
event.action.args
event.action_signature
```

v22 补上这条泄漏 / 膨胀路径。大对象 stress 里，trace 从 706KB 降到 7.8KB，H3 行为不变。

## 2. 调研定位

这轮继续贴着 harness / trace / evidence 近邻走：

- [Harness-Bench](https://arxiv.org/abs/2605.27922) 和 [Stop Comparing LLM Agents Without Disclosing the Evaluation Harness](https://arxiv.org/abs/2605.23950)：要求把 harness 配置和评测细节显式化。
- [Meta-Harness](https://arxiv.org/abs/2603.28052)、[Agentic Harness Engineering](https://arxiv.org/abs/2604.25850)、[HarnessFix](https://arxiv.org/abs/2606.06324)：都依赖 execution traces / failed trajectories / observability。
- [ECLoop](https://arxiv.org/abs/2607.28815)：强调 execution layer 必须根据 evidence 决定是否允许 commitment。
- [From Prompts to Contracts](https://arxiv.org/abs/2607.08028)：支持我们把 contracts 和 validation artifacts 作为 auditable runtime 的一部分。

这些工作给我们的启发是：

```text
evidence artifacts must be useful enough for audit
but bounded enough for real systems
```

所以 evidence policy 不能只覆盖 state delta，还要覆盖 action evidence。

## 3. 本轮痛点

v21 之后，`state_delta` 可以这样预算：

```text
state_delta_max_raw_value_bytes = 128
```

超预算的 state leaf 会变成：

```text
before_hash / after_hash / before_size_bytes / after_size_bytes
```

但在真实 trace 里，同一个大对象通常也会出现在工具参数里：

```json
{
  "action": {
    "tool": "db_update_report",
    "args": {
      "row": {
        "content": "<very large string>"
      }
    }
  }
}
```

更隐蔽的问题是旧版 `action_signature`：

```text
db_update_report::{"row":{"content":"<very large string>"}}
```

即使 `action.args` 被预算化，signature 仍会旁路泄漏原始参数。因此 v22 必须同时处理：

- action args leaf values
- action signature
- artifact metrics
- schema validation
- CLI / policy_config / ablation configs

## 4. 本轮实现

新增 policy knob：

```python
HarnessPolicyConfig(
    action_arg_max_raw_value_bytes: Optional[int] = None
)
```

核心实现：

```text
harness_runtime/core.py
- budgeted_action_value(...)
- serialize_action_for_trace(...)
- validate_action_arg_raw_value_budget(...)
- TraceEvent.to_dict(...)
```

启用 action-arg budget 后，大参数 leaf 变成：

```json
{
  "value_hash": "...",
  "value_type": "str",
  "value_size_bytes": 50011,
  "raw_value_budget_bytes": 128,
  "raw_value_omitted": true
}
```

同时：

```text
action_signature = db_update_report::args_sha256:<hash>
```

这保留 stable identity，但不复制 raw args。

CLI 新增：

```bash
--action-arg-max-raw-value-bytes 128
```

已接入：

- `scripts/run_fixture_benchmark.py`
- `scripts/run_policy_diagnostic_benchmark.py`
- `scripts/run_h3_ablation_benchmark.py`

validator 新增：

```text
policy_config.action_arg_max_raw_value_bytes
must be null or a non-negative integer
```

metrics 新增：

```text
action_arg_bytes
action_arg_events
raw_action_arg_value_nodes
raw_action_arg_value_bytes
action_arg_hash_nodes
action_arg_values_omitted_nodes
omitted_action_arg_value_bytes
action_arg_policy
evidence_policy
by_evidence_policy
```

## 5. 实验

继续使用 v21 的 synthetic large-object fixture：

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
  --output-dir /tmp/harness_action_arg_budget_v22_full

python3 scripts/run_fixture_benchmark.py \
  --fixture /tmp/harness_large_state_budget_fixture_v21.jsonl \
  --ranker none \
  --level H3 \
  --state-delta-verbosity full \
  --state-delta-max-raw-value-bytes 128 \
  --output-dir /tmp/harness_action_arg_budget_v22_state_budget

python3 scripts/run_fixture_benchmark.py \
  --fixture /tmp/harness_large_state_budget_fixture_v21.jsonl \
  --ranker none \
  --level H3 \
  --state-delta-verbosity full \
  --state-delta-max-raw-value-bytes 128 \
  --action-arg-max-raw-value-bytes 128 \
  --output-dir /tmp/harness_action_arg_budget_v22_state_action_budget
```

三者 policy behavior 完全一致：

```text
success_rate = 1.0
postcondition_failures = 1
recovery_events = 1
```

## 6. Evidence-Cost Table

命令：

```bash
python3 scripts/measure_trace_artifacts.py \
  /tmp/harness_action_arg_budget_v22_full \
  /tmp/harness_action_arg_budget_v22_state_budget \
  /tmp/harness_action_arg_budget_v22_state_action_budget
```

结果：

```text
evidence_policy                                      trace_bytes  action_arg_bytes  state_delta_bytes
state_delta=full;action_args=full                    706333       200260            301768
state_delta=full:max_raw=128;action_args=full        407144       200260            2544
state_delta=full:max_raw=128;action_args:max_raw=128 7801         920               2544
```

action budget 的具体证据：

```text
action_arg_hash_nodes = 4
action_arg_values_omitted_nodes = 4
omitted_action_arg_value_bytes = 200056
```

关键解释：

- v21 只预算 `state_delta`，所以 trace 仍有 407KB。
- v22 同时预算 `state_delta` 和 `action.args`，trace 降到 7.8KB。
- action signature 改为 args hash 后，不再旁路复制大参数。
- H3 success 不变，说明这是 evidence policy 变化，不是 runtime behavior 变化。

## 7. 常规验证

state+action 双预算下：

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
blocked_actions = 7
postcondition_failures = 2
recovery_events = 2
fault_injections = 1
provenance_audits = 3
```

H3 fixture ablation 在双预算下保持之前的组件归因：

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

artifact validation：

```text
validated = 122 scenario artifact dirs
errors = []
```

unit tests：

```text
python3 -m unittest discover -s tests
Ran 66 tests
OK
```

## 8. 对论文创新点的增量

v22 之后，evidence policy 覆盖了两个最重要的 trace 面：

```text
state evidence  -> state_delta budget
action evidence -> action_arg budget + hash signature
```

这让我们可以更有力地写：

> A harness should treat evidence recording as a budgeted runtime policy, spanning both state transitions and action arguments.

可以对应到论文实验表：

```text
policy behavior
trace validity
state raw exposure
action raw exposure
artifact size
hash evidence
```

## 9. 当前边界

仍未预算化的面：

```text
state.json final snapshot
summary high-level text fields
observation text
tool return text
```

下一步最直接的是：

```text
budgeted state snapshots
```

否则真实 benchmark 的 final workspace / DB / API object snapshot 仍可能很大。

## 10. 下一步

优先级：

1. 做 `state.json` snapshot redaction / hashing。
2. 把 evidence-cost metrics 写入 benchmark summary / ablation summary。
3. 加 per-namespace evidence policy，例如 `files=full`, `database=budgeted`, `memory=hash_only`。
4. 加 top-k changed paths / path count budget。
5. 接真实 benchmark subset，复测 `score / validity / exposure / cost`。
