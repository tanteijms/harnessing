# 通用 Harness 研究迭代 v23

日期：2026-08-06

## 1. 本轮一句话结论

v23 把最终状态快照 `state.json` 也纳入 evidence budget：

```text
state_snapshot_max_raw_value_bytes = null | non-negative int
```

v21 预算了 `state_delta`，v22 预算了 `event.action.args` 和 `action_signature`，但最终 artifact 里的 `state.json` 仍可能完整写出大文件、数据库行、API object 或 executed action 里的大参数。v23 补上这个面：

```text
runtime behavior / verification / final_state_hash 仍基于完整内存状态
state.json artifact 可按 leaf-value budget 落盘
```

这让当前 evidence policy 覆盖三条主路径：

```text
state transition evidence -> state_delta_max_raw_value_bytes
action evidence           -> action_arg_max_raw_value_bytes
final snapshot evidence   -> state_snapshot_max_raw_value_bytes
```

## 2. 调研定位

这轮继续围绕“harness 作为可测 runtime 对象”来压设计边界：

- [Harness-Bench](https://arxiv.org/abs/2605.27922)：把 task、model backend、harness configuration、sandboxed environment、evaluator 分开，记录 final artifacts、execution traces、usage 和 validator outputs。
- [Stop Comparing LLM Agents Without Disclosing the Harness](https://arxiv.org/abs/2605.23950)：明确指出长程 agent 分数是 model 和 execution harness 的联合产物，harness 应该被披露并控制。
- [Rethinking the Evaluation of Harness Evolution for Agents](https://arxiv.org/html/2607.12227v1)：提醒 harness evolution 容易和 test-time scaling / task feedback search 混淆，后续 H4 必须分离 search feedback 和 held-out measurement。
- [What Twelve LLM Agent Benchmark Papers Disclose About Themselves](https://arxiv.org/html/2605.21404v1)：强调 agent benchmark 不只是最终答案，还包含 tool use、environment interaction 和 runnable grader 的 disclosure。
- [DeepSeek Thinking Mode](https://api-docs.deepseek.com/guides/thinking_mode/) 和 [DeepSeek Responses API](https://api-docs.deepseek.com/guides/responses_api/)：thinking retention、tool calls、Responses API 兼容性、stateless API、parallel tool-call semantics 都是 provider runtime surface，不是纯模型能力。

所以本轮实现不是“压缩 JSON 文件”这么小，而是把论文里的一个关键 claim 做实：

```text
universal harness must define evidence exposure as a runtime policy,
not as incidental logging behavior.
```

## 3. 本轮痛点

v22 后，大对象 stress 的 trace 已经能从 706KB 降到 7.8KB。但完整 final snapshot 仍在：

```text
state.json
```

真实 benchmark 里这个文件可能包含：

- workspace 文件内容
- memory store
- database rows
- API objects
- executed action records
- verifier / recovery evidence

如果不预算 `state.json`，会留下两个问题：

1. trace 已经不泄漏大 action/state raw value，但 final artifact 仍泄漏。
2. evidence-cost 表只覆盖 trace，不覆盖最终状态快照成本。

这会削弱我们对“可审计但有预算”的主张。

## 4. 本轮实现

新增 policy knob：

```python
HarnessPolicyConfig(
    state_snapshot_max_raw_value_bytes: Optional[int] = None
)
```

新增 artifact serializer：

```text
serialize_state_for_artifact(state, max_raw_value_bytes=None)
```

预算开启后，`state.json` 中超预算的 leaf 会被替换成：

```json
{
  "value_hash": "...",
  "value_type": "str",
  "value_size_bytes": 50011,
  "raw_value_budget_bytes": 128,
  "raw_value_omitted": true
}
```

关键边界：

- `HarnessRuntime` 仍使用完整 `EpisodeState` 执行和验证。
- summary 里的 `final_state_hash` 仍基于完整 state snapshot。
- 只有落盘的 `state.json` 使用 budgeted serializer。
- `HarnessResult.to_dict()["state"]` 默认仍是 full/no budget，避免改变内存 API 的旧行为。

CLI 新增：

```bash
--state-snapshot-max-raw-value-bytes 128
```

已接入：

- `scripts/run_fixture_benchmark.py`
- `scripts/run_policy_diagnostic_benchmark.py`
- `scripts/run_h3_ablation_benchmark.py`

validator 新增：

```text
policy_config.state_snapshot_max_raw_value_bytes
must be null or a non-negative integer
```

metrics 新增：

```text
state_snapshot_policy
state_snapshot_max_raw_value_bytes
state_snapshot_hash_nodes
state_snapshot_values_omitted_nodes
omitted_state_snapshot_value_bytes
raw_state_snapshot_value_nodes
raw_state_snapshot_value_bytes
```

`evidence_policy` 现在是三段式：

```text
state_delta=<...>;action_args=<...>;state_snapshot=<...>
```

## 5. 实验

常规 H3 fixture：

```bash
python3 scripts/run_fixture_benchmark.py \
  --fixture examples/policy_diagnostic_fixtures.jsonl \
  --ranker none \
  --level H3 \
  --state-delta-verbosity full \
  --state-delta-max-raw-value-bytes 128 \
  --action-arg-max-raw-value-bytes 128 \
  --state-snapshot-max-raw-value-bytes 128 \
  --output-dir /tmp/harness_state_snapshot_budget_v23_fixture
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

常规 policy diagnostics：

```bash
python3 scripts/run_policy_diagnostic_benchmark.py \
  --suite all \
  --ranker none \
  --level H3 \
  --state-delta-verbosity full \
  --state-delta-max-raw-value-bytes 128 \
  --action-arg-max-raw-value-bytes 128 \
  --state-snapshot-max-raw-value-bytes 128 \
  --output-dir /tmp/harness_state_snapshot_budget_v23_policy
```

结果：

```text
num_episodes = 9
success_rate = 1.0
clarification_rate = 0.1111111111111111
blocked_actions = 7
postcondition_failures = 2
recovery_events = 2
fault_injections = 1
provenance_audits = 3
```

大对象 stress 对照：

```bash
python3 scripts/run_fixture_benchmark.py \
  --fixture /tmp/harness_large_state_budget_fixture_v21.jsonl \
  --ranker none \
  --level H3 \
  --state-delta-verbosity full \
  --state-delta-max-raw-value-bytes 128 \
  --action-arg-max-raw-value-bytes 128 \
  --output-dir /tmp/harness_state_snapshot_budget_v23_trace_only

python3 scripts/run_fixture_benchmark.py \
  --fixture /tmp/harness_large_state_budget_fixture_v21.jsonl \
  --ranker none \
  --level H3 \
  --state-delta-verbosity full \
  --state-delta-max-raw-value-bytes 128 \
  --action-arg-max-raw-value-bytes 128 \
  --state-snapshot-max-raw-value-bytes 128 \
  --output-dir /tmp/harness_state_snapshot_budget_v23_all_budgeted
```

两者行为相同：

```text
success_rate = 1.0
postcondition_failures = 1
recovery_events = 1
```

H3 fixture ablation 在 state+action+snapshot 三预算下也保持之前的组件归因：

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

这说明 snapshot budget 没有改变 policy behavior；`no_postcondition_verifier` 和 `no_recovery` 仍是当前 fixture suite 里最强的组件归因信号。

## 6. Evidence-Cost Table

命令：

```bash
python3 scripts/measure_trace_artifacts.py \
  /tmp/harness_state_snapshot_budget_v23_trace_only \
  /tmp/harness_state_snapshot_budget_v23_all_budgeted
```

大对象 stress 结果：

```text
evidence_policy                                                        trace_bytes  state_bytes  state_delta_bytes  action_arg_bytes
state_delta=full:max_raw=128;action_args:max_raw=128;state_snapshot:full
                                                                       7803         201290       2544               920
state_delta=full:max_raw=128;action_args:max_raw=128;state_snapshot:max_raw=128
                                                                       7800         2262         2544               920
```

快照预算证据：

```text
state_snapshot_hash_nodes = 4
state_snapshot_values_omitted_nodes = 4
omitted_state_snapshot_value_bytes = 200056
raw_state_snapshot_value_bytes: 200327 -> 271
```

解释：

- trace 大小基本不变，因为 v22 已经把 trace 的大 raw value 预算掉了。
- `state.json` 从 201,290 bytes 降到 2,262 bytes。
- 运行行为、postcondition recovery、summary final-state hash 都不变。
- 小 fixture 没有触发 omitted nodes，因为原始值小于 128 bytes；这说明预算是按 leaf-value 条件触发，不是粗暴替换整棵树。

## 7. 验证

artifact validator：

```text
python3 scripts/validate_trace_artifacts.py \
  /tmp/harness_state_snapshot_budget_v23_fixture \
  /tmp/harness_state_snapshot_budget_v23_policy \
  /tmp/harness_state_snapshot_budget_v23_trace_only \
  /tmp/harness_state_snapshot_budget_v23_all_budgeted \
  /tmp/harness_state_snapshot_budget_v23_ablation_fixture

validated = 121 scenario artifact dirs
errors = []
```

unit tests：

```text
python3 -m unittest tests.test_trace_schema tests.test_artifact_metrics
Ran 31 tests
OK

python3 -m unittest discover -s tests
Ran 69 tests
OK
```

新增测试覆盖：

- malformed `state_snapshot_max_raw_value_bytes` in summary validator
- malformed `state_snapshot_max_raw_value_bytes` in runtime config
- budgeted state snapshot artifact metrics
- large synthetic state snapshot makes `state_bytes` actually shrink

## 8. 对论文创新点的增量

v23 之后，可以把 evidence policy 写成一个完整实验变量：

```text
E = {
  state_delta_verbosity,
  state_delta_max_raw_value_bytes,
  action_arg_max_raw_value_bytes,
  state_snapshot_max_raw_value_bytes
}
```

这对应论文里的三张表：

1. `score / success / recovery / block / audit`
2. `trace validity / schema validity / replay hash consistency`
3. `raw exposure / omitted bytes / artifact bytes / hash evidence`

它也让 universal harness 的定义更清楚：

```text
deterministic control plane
+ runtime policy plane
+ replayable evidence plane
+ evidence exposure budget
```

这不是普通 logging，而是 runtime policy 的一部分。

## 9. 当前边界

还没有覆盖：

- observation text budget
- tool-return text budget
- summary high-level text budget
- per-namespace evidence policy
- top-k changed path budget
- evidence metrics 写入 benchmark summary / ablation summary

但目前三个最大证据面已经接上：

```text
state_delta
action.args / action_signature
state.json final snapshot
```

## 10. 下一步

优先级：

1. 把 evidence-cost metrics 写入 benchmark summary / ablation summary。
2. 做 per-namespace evidence policy，例如 `files=full`, `database=budgeted`, `memory=hash_only`。
3. 加 top-k changed paths / path count budget。
4. 把 fixture adapter 接到真实 MCPMark / AgentCanary / ATBench subset。
5. 做 blind vs backbone-assisted 的 H3 ablation，防止 backbone ranker 掩盖 harness 组件贡献。
6. 设计 H4 policy search，但严格分离 search set / held-out measurement，避免 harness evolution 被 test-time scaling 混淆。
