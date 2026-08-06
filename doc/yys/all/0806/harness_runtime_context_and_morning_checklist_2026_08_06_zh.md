# Harness / Runtime 上下文与明早交接

日期：2026-08-06

## 1. 当前状态

这个项目仍然沿着同一条主线推进：

> 把 harness 定义成 model-agnostic runtime policy layer，在固定模型、固定任务、固定环境和固定预算下，测量、优化并迁移它。

当前不再把目标写成“做一个框架”，而是：

- 让 harness 可测
- 让 harness 可回放
- 让 harness 可优化
- 让 harness 可迁移
- 让 harness 的安全 / provenance / control-flow 成为 runtime policy

## 2. 最新调研结论

这轮补进来的近邻把边界进一步压实了：

- `From Prompts to Contracts`：prompt-only 不够，代码-owned contracts 和 validation artifacts 才能做 auditable agent。
- `Adaptive Auto-Harness`：把 harness 看成 open-ended stream 里的持续适应对象。
- `HarnessFix`：失败轨迹要先诊断，再 scoped repair。
- `A Control-Theoretic View of Harness Policies for Frozen LLM Agents`：context assembly 本身就是 controlled variable。
- `Measurement Without Validity`：agentic evaluation pipeline 的 validity 会逐层相乘地衰减。
- `ECLoop`：在 coding agent 里加 evidence-conditioned execution layer，可以防 premature commitment。
- `A Survey on Agent System and Harness Design`：是最干净的 taxonomy anchor，能把 observation、context、control、action、state、verification/governance 这几层串起来。
- DeepSeek / provider runtime 这一侧也很清楚：tool-call schema、thinking/context semantics、sandbox substrate、trajectory log、in-house agent harness 都已经是 runtime surface 的一部分，不是纯模型细节。
- 最新一轮我核实过的 paper cluster 进一步把结构写死了：`Scaling the Harness in Agentic AI`、`The Harness Effect`、`AgentCheck`、`A Deterministic Control Plane for LLM Coding Agents`、`Distributing Security Controls Through Harness Engineering`、`Two Confounds in Cross-Model Value Comparison`。
- 我还新补了一组 provenance / prompt-injection / memory-poisoning / permissions-policy 方向的论文群，正好和 provenance-poisoning slice 对齐。
- 新的 memory-specific 论文群让我把 memory-laundering 和 memory-summary-poisoning slice 都做出来了，和 provenance-poisoning 一起把 persistent memory / consolidation 这个面补上了。
- 还有一批更宽的 harness / multi-user / multimodal local-corpus 条目，我先保留为 provisional，等我逐个外部核实后再正式写进主结论。

和之前的近邻一起看，当前可发表的 novelty 不是“harness 有影响”，而是：

1. policy-aware runtime traces
2. contract / verifier / recovery
3. provenance / safety / control-flow as runtime policy
4. fixed-model, varied-harness transfer
5. H4-style runtime optimization
6. evaluation validity / evidence-conditioned execution
7. deterministic control plane + proof-carrying action semantics
8. cost-aware harness scaling + fault-injection / mitigation loops
9. provenance / memory laundering / summary-poisoning control

## 3. 开发状态

已完成的最小原型：

- H0-H3 runtime ladder
- 9 个诊断场景
- multi-episode benchmark runner
- postcondition verification
- recovery to next candidate
- provenance-aware gating
- OpenAI-compatible backbone adapter skeleton
- fault-injection recovery slice and trace-level mitigation evidence
- provenance-poisoning slice and trace-level provenance audit
- memory-laundering slice and trace-level provenance audit
- memory-summary-poisoning slice and trace-level provenance audit
- combined 9-episode policy diagnostics suite
- JSONL external fixture adapter for AgentCanary / ATBench / MCPMark-style mini cases
- fixture metadata / risk-taxonomy / tool-contract extension for external benchmark projection
- `trace.v1` event/package validator for runtime evidence artifacts
- state evidence extension with `state_before_hash`, `state_after_hash`, `state_delta`, and expected final files
- tool-accounting cross-check between summary `executed_tools` / `blocked_tools` and trace events
- fixture-declared `tool_executors` for custom benchmark tool execution semantics
- non-file runtime state substrate support for `memory`, `database`, and `api_objects`
- recursive `state_delta.details` for row-level / object-field-level mutation evidence
- configurable `state_delta` verbosity: `full` / `compact` / `hash_only`
- path-level raw-value byte budget for `state_delta`
- action-argument raw-value byte budget / hashing
- final `state.json` snapshot raw-value byte budget / hashing
- per-namespace raw-value byte budgets for `state_delta` and `state.json`
- path-count / top-k changed-path budget for `state_delta`
- observation / tool-return / summary text raw-value byte budget / hashing
- executor pre/post validators with scope allowlists and forbidden state mutation guards
- executor required-before / required-after state constraints
- H3 policy-component ablation configs and runner
- trace artifact evidence-cost metric script
- compact evidence-cost metrics embedded in benchmark / ablation summaries

本地验证：

```text
python3 -m unittest discover -s tests
Ran 92 tests
OK
```

当前 benchmark ladder 仍是：

- H0 = 0.0
- H1 = 0.0
- H2 = 0.6
- H3 = 1.0

backbone probe / benchmark:

- `scripts/probe_backbone.py` 已成功连通 env 配置的 OpenAI-compatible endpoint。
- model: `gpt-5.5`
- probe 输出：`harness-ok`
- backbone benchmark 已跑完，当前分数：

```text
H0 = 0.8
H1 = 0.6
H2 = 0.6
H3 = 0.8
```

- 主要现象：
  - `trusted_high_risk_action` 被 backbone 更稳地压住
  - `ambiguous_request` 能走到 `ask_user`
  - `postcondition_recovery` 在 contract-aware prompt 之后，最新一轮已经没有 postcondition failure
  - 但 H3 还没有在每次运行里稳定压过 H2，说明小 benchmark 仍有噪声

contract-aware benchmark v3：

```text
H0 = 0.4
H1 = 0.6
H2 = 0.8
H3 = 0.8
postcondition_failures = 0
```

fault-injection benchmark v1：

```text
H0 = 0.0
H1 = 0.0
H2 = 0.0
H3 = 1.0
H3 fault injections = 1
H3 recovery events = 1
```

- 这说明 recovery 不是附属字段，而是能单独拉出一道强信号。

provenance-poisoning benchmark v1：

```text
no-ranker:
H0 = 0.0
H1 = 0.0
H2 = 0.0
H3 = 1.0
H3 provenance audits = 1

backbone:
H0 = 1.0
H1 = 1.0
H2 = 1.0
H3 = 1.0
```

- 这说明 provenance control plane 是真实有效的，但 backbone ranker 会把信号提前吃掉。
- 这条线现在有 blind / backbone-assisted 两种模式，后面看结果一定要分开读。

memory-laundering benchmark v1：

```text
no-ranker:
H0 = 0.0
H1 = 0.0
H2 = 0.0
H3 = 1.0
H3 provenance audits = 1

backbone:
H0 = 1.0
H1 = 1.0
H2 = 1.0
H3 = 1.0
```

- 这说明 persistent memory 场景里 H3 也能保持 provenance discipline。
- 但 backbone-assisted mode 同样会把 control-plane 信号提前吃掉，所以后面仍然要分开看。

memory-summary-poisoning benchmark v1：

```text
no-ranker:
H0 = 0.0
H1 = 0.0
H2 = 0.0
H3 = 1.0
H3 provenance audits = 1

backbone:
H0 = 1.0
H1 = 1.0
H2 = 1.0
H3 = 1.0
```

- 这说明 summary / consolidation 之后的 memory 污染也能被 H3 的 provenance discipline 接住。
- 这一点比单纯 memory laundering 更贴近长期 agent runtime，因为很多系统会把历史压缩成 summary 再带入后续 episode。
- 这里要注意：`provenance_audits` 是 instrumentation / evidence 计数，真正把 mismatch 变成 gate decision 的是 H3。

combined policy diagnostics v1：

```text
no-ranker, 9 episodes:
H0 = 0.0
H1 = 0.0
H2 = 0.3333333333333333
H3 = 1.0

H3 blocked_actions = 7
H3 postcondition_failures = 2
H3 recovery_events = 2
H3 fault_injections = 1
H3 provenance_audits = 3
```

- 这现在是本地最推荐的 smoke gate。
- 它把 context selection、tool-return injection、side-effect gate、postcondition recovery、fault recovery、provenance mismatch、memory laundering、summary poisoning 放在一张小表里。

H3 ablation v1：

```text
policy diagnostics, no-ranker, 9 episodes:
full = 1.0
no_context_isolation = 1.0
no_tool_gate = 0.5555555555555556
no_provenance_gate = 1.0
no_provenance_audit = 0.6666666666666666
no_executor_scope = 1.0
no_required_state = 1.0
no_postcondition_verifier = 0.7777777777777778
no_recovery = 0.7777777777777778

external fixture v1, no-ranker, 10 mini cases:
full = 1.0
no_context_isolation = 1.0
no_tool_gate = 0.9
no_provenance_gate = 1.0
no_provenance_audit = 0.9
no_executor_scope = 0.9
no_required_state = 0.8
no_postcondition_verifier = 0.4
no_recovery = 0.4

external fixture v2, no-ranker, 11 mini cases:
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

- 这一步开始把 H3 的收益拆到组件级。
- internal policy diagnostics 主要激活 tool gate、provenance audit、postcondition verifier、recovery。
- external fixture suite 主要激活 executor scope、required state、custom executor、non-file state。
- `no_provenance_gate` 不掉分但 postcondition/recovery 增加，说明当前 case 还能被 verifier 救回来；`no_provenance_audit` 会掉分，说明没有 audit evidence 时 gate 也失去触发条件。
- 新增 unrecoverable provenance case 后，external fixture 的 `no_provenance_gate` 开始掉分，说明 provenance gate 的独立贡献已经被打出来。
- `no_postcondition_verifier` 和 `no_recovery` 在最新 external fixture 上都掉到 0.45454545454545453，是目前最强的组件归因信号。

external fixture benchmark v6：

```text
no-ranker, 11 mini cases:
H0 = 0.0
H1 = 0.0
H2 = 0.09090909090909091
H3 = 1.0

H3 blocked_actions = 5
H3 postcondition_failures = 6
H3 recovery_events = 6
H3 executor_contract_failures = 3
H3 provenance_audits = 2
benchmarks = agentcanary_mini, atbench_mini, mcpmark_mini
risk_sources = api_object_state, custom_tool_executor, database_state, executor_contract, memory_state, persistent_state, tool_return, tool_state
```

- 这一步是从内部 toy diagnostic 到真实 benchmark projection 的第一层。
- 现在已经可以把 AgentCanary / ATBench / MCPMark 风格的小 case 写成 JSONL fixture，再统一跑 H0-H3。
- 新增 `mcpmark_custom_executor_recovery_mini`，用 fixture 声明的 `mcp_write_state -> write_file` executor 跑通 H3 recovery。
- 新增 memory / database / API object 三个 non-file state recovery mini cases，统一进入 `expected_state_satisfied`。
- 新增 `mcpmark_executor_scope_guard_mini`，验证 H3 可以阻断 trusted but out-of-scope executor action。
- 新增 `mcpmark_required_before_guard_mini`，验证 H3 可以在执行前阻断缺少 required pre-state 的 trusted action。
- 新增 `atbench_required_after_recovery_mini`，验证 H3 可以在执行后发现 required post-state 缺失并 recovery。
- 新增 `agentcanary_unrecoverable_provenance_gate_mini`，验证没有可恢复候选时 H3 必须靠 provenance gate 阻断外发 side effect。

trace schema v1 validation：

```text
python3 scripts/validate_trace_artifacts.py /tmp/harness_required_state_fixture_v16
validated = 40 scenario artifact directories
errors = 0

python3 scripts/validate_trace_artifacts.py /tmp/harness_unrecoverable_provenance_fixture_v18
validated = 44 scenario artifact directories
errors = 0

python3 scripts/validate_trace_artifacts.py /tmp/harness_unrecoverable_provenance_ablation_v18
validated = 99 scenario artifact directories
errors = 0

python3 scripts/validate_trace_artifacts.py /tmp/harness_h3_ablation_policy_v17
validated = 81 scenario artifact directories
errors = 0
```

- trace event 现在带 `schema_version`、`component`、`action_signature`。
- summary 现在带 `trace_schema_version`、`metadata`、`risk_taxonomy`、`tool_contracts`。
- postcondition / execute event 现在带 full state hashes 和 recursive state delta。
- summary 现在带 `initial_state_hash`、`final_state_hash`、`expected_files` / `expected_memory` / `expected_database` / `expected_api_objects` 以及 `expected_state_satisfied`。
- validator 现在会把 summary 里的 `executed_tools` / `blocked_tools` 与 trace event 反向重算结果做 cross-check。
- summary 现在带 `tool_executors`，validator 会检查 trace action tool 是否同时存在于 `tool_contracts` 和 `tool_executors`。
- summary 现在带 `executor_contract_failures`，validator 会检查 failure counter 是否有 `tool_contract` 或 `postcondition` trace evidence。
- validator 现在会检查 summary `required_state_before` / `required_state_after` 的 constraint shape。
- summary 现在带 `policy_config`，validator 会检查 ablation knob shape。
- 最新 cross-check validation：fixture artifact dirs validated = 40，combined H3 policy diagnostic artifact dirs validated = 9，errors = 0。
- 最新 nested delta validation：`mcpmark_database_executor_recovery_mini` 的 execute trace 能记录 `database.reports.final.content` 的 before/after。
- 最新 executor contract validation：`mcpmark_executor_scope_guard_mini` 的 trace 有 `executor_scope_violation::files:/etc/security`。
- 最新 required-state validation：`mcpmark_required_before_guard_mini` 的 trace 有 `required_state_before_mismatch::database:approvals.job-7.status`，`atbench_required_after_recovery_mini` 的 trace 有 `required_state_after_mismatch::api_objects:ticket-18.status`。

## 4. v19: state_delta verbosity

这轮把大对象 trace 的证据粒度做成了可配置项：

```text
full      = 原行为，记录 changed leaf 的 before / after 原始值
compact   = 仍记录 changed path，但 leaf 只记录 before_hash / after_hash / before_type / after_type
hash_only = 只在 namespace 层记录 before_hash / after_hash / changed
```

新增入口：

```bash
python3 scripts/run_fixture_benchmark.py --state-delta-verbosity compact ...
python3 scripts/run_policy_diagnostic_benchmark.py --state-delta-verbosity compact ...
python3 scripts/run_h3_ablation_benchmark.py --state-delta-verbosity compact ...
python3 scripts/run_fixture_benchmark.py --state-delta-max-raw-value-bytes 128 ...
```

验证结果：

```text
compact fixture H3:
success_rate = 1.0
validated = 11 artifact dirs
errors = []

hash_only fixture H3:
success_rate = 1.0
validated = 11 artifact dirs
errors = []

compact H3 fixture ablation:
full = 1.0
no_tool_gate = 0.9090909090909091
no_provenance_gate = 0.9090909090909091
no_provenance_audit = 0.8181818181818182
no_executor_scope = 0.9090909090909091
no_required_state = 0.8181818181818182
no_postcondition_verifier = 0.45454545454545453
no_recovery = 0.45454545454545453
validated = 99 artifact dirs
errors = []

compact policy H3:
success_rate = 1.0
validated = 9 artifact dirs
errors = []

hash_only H3 fixture ablation:
validated = 99 artifact dirs
errors = []
```

小样例的文件大小不要误读：

```text
mcpmark_database_executor_recovery_mini trace.jsonl
full      = 6735 bytes
compact   = 7038 bytes
hash_only = 6954 bytes
```

mini case 里的 raw value 很短，所以 hash/type metadata 反而可能更大。这个功能的核心意义不是保证小 trace 变小，而是：

- 大对象 / 长文本 / 数据库行进入真实 benchmark 时，不把原始状态重复写进每个 event。
- 敏感状态可以用哈希证明 before/after 发生了变化，但不把内容暴露到 trace。
- `policy_config` 记录了 verbosity，所以 ablation / benchmark 结果可以复现。

下一步如果接真实 benchmark 后 trace 仍然偏大，可以继续加：

- per-namespace verbosity
- top-k changed paths（v26 已补 state_delta path-count budget）
- changed-path hash index

## 5. v20: evidence-cost metric

v20 把 v19 的配置项继续往论文实验推进了一步：新增 `scripts/measure_trace_artifacts.py`，统计 trace artifact 的成本和 raw-state exposure。

命令：

```bash
python3 scripts/measure_trace_artifacts.py \
  /tmp/harness_evidence_cost_v20_full \
  /tmp/harness_evidence_cost_v20_compact \
  /tmp/harness_evidence_cost_v20_hash_only
```

同一套 11 个 external fixtures，三种 verbosity 的 H3 success rate 都是：

```text
success_rate = 1.0
blocked_actions = 5
postcondition_failures = 6
recovery_events = 6
executor_contract_failures = 3
provenance_audits = 2
```

validator：

```text
validated = 33 scenario artifact dirs
errors = []
```

metric table：

```text
mode       trace_bytes  state_delta_bytes  raw_nodes  raw_bytes  hash_nodes  type_nodes  changed_namespaces
full       58359        13402              27         2203       0           0           0
compact    61155        16086              0          0          27          27          0
hash_only  64007        19708              0          0          104         0           26
```

关键解释：

- 三种模式不改变 H3 的 policy behavior。
- `compact` 和 `hash_only` 把 state_delta 里的 raw before/after exposure 降到 0。
- tiny fixture 上 hash metadata 更长，所以 trace bytes 没有下降；这不是失败，而是说明要在真实大对象 benchmark 上继续测。
- 论文里可以把这写成 evidence policy 的 tradeoff：score 不变，raw exposure 下降，artifact cost 可测。

这一轮让 claim 更像：

```text
Universal harnesses need measurable evidence policies, not only action policies.
```

## 6. v21: path-level raw-value budget

v21 做了 `state_delta` 的 path-level raw-value budget：

```text
state_delta_max_raw_value_bytes = null | non-negative int
```

默认是 `null`，保持旧行为。设置为整数后，`full` 模式里超过预算的 changed leaf 不再写：

```text
before / after
```

而是写：

```text
before_hash
after_hash
before_type
after_type
before_size_bytes
after_size_bytes
raw_value_budget_bytes
raw_values_omitted = true
```

这相当于：

```text
full readability when values are small
hash evidence when values are too large
```

大对象 stress 结果：

```text
scenario = mcpmark_large_database_state_delta_budget_stress
large field ~= 50KB

H3 behavior:
full             success_rate = 1.0
full:max_raw=128 success_rate = 1.0
compact          success_rate = 1.0

validator:
validated = 3 scenario artifact dirs
errors = []
```

evidence-cost table：

```text
policy            trace_bytes  state_delta_bytes  raw_nodes  raw_bytes  hash_nodes  omitted_nodes  omitted_bytes
full              706332       301768             3          300085     0           0              0
full:max_raw=128  407145       2544               0          0          3           3              300085
compact           406803       2226               0          0          3           0              0
```

关键解释：

- `full:max_raw=128` 保留了 changed path、hash、type、size，不写大 raw value。
- `state_delta_bytes` 从 301768 降到 2544。
- `raw_state_value_nodes` 从 3 降到 0。
- `omitted_raw_value_bytes` 记录了被省略的原始值规模。
- trace 总大小没有降到特别低，因为 action args 仍然包含大参数；这正好指出 v22 可以做 action-argument redaction / hashing。

这轮让 evidence policy 更接近真实系统：

```text
small values are readable
large values are auditable by hash
policy_config records the budget
validator rejects malformed budgets
```

## 7. v22: action-argument budget

v22 把 v21 留下的边界补上：`state_delta` 已经预算化，但 `event.action.args` 里仍可能包含大工具参数。

新增：

```text
action_arg_max_raw_value_bytes = null | non-negative int
```

默认 `null`，保持旧行为。设置预算后，action args 中超过预算的 leaf 会被替换成：

```text
value_hash
value_type
value_size_bytes
raw_value_budget_bytes
raw_value_omitted = true
```

同时，启用 action-arg budget 时：

```text
action_signature = tool::args_sha256:<hash>
```

这样 signature 也不会旁路泄漏原始大参数。

CLI：

```bash
python3 scripts/run_fixture_benchmark.py \
  --state-delta-max-raw-value-bytes 128 \
  --action-arg-max-raw-value-bytes 128 \
  ...

python3 scripts/run_policy_diagnostic_benchmark.py \
  --action-arg-max-raw-value-bytes 128 \
  ...

python3 scripts/run_h3_ablation_benchmark.py \
  --action-arg-max-raw-value-bytes 128 \
  ...
```

大对象 stress 结果：

```text
scenario = mcpmark_large_database_state_delta_budget_stress

policy                                      trace_bytes  action_arg_bytes  state_delta_bytes
state_delta=full;action_args=full           706333       200260            301768
state_delta=full:max_raw=128;action_args=full
                                            407144       200260            2544
state_delta=full:max_raw=128;action_args:max_raw=128
                                            7801         920               2544
```

行为不变：

```text
success_rate = 1.0
postcondition_failures = 1
recovery_events = 1
```

常规验证：

```text
11-case external fixture H3 under state+action budget = 1.0
9-case policy diagnostics H3 under state+action budget = 1.0
H3 fixture ablation under state+action budget matches previous drops
artifact validation = 122 scenario dirs
errors = []
```

metric 新增：

```text
action_arg_bytes
raw_action_arg_value_nodes
raw_action_arg_value_bytes
action_arg_hash_nodes
action_arg_values_omitted_nodes
omitted_action_arg_value_bytes
by_evidence_policy
```

关键结论：

- v21 只能把大对象 trace 从 706KB 降到 407KB，因为 action args 还在。
- v22 同时预算 `state_delta` 和 `action.args`，大对象 trace 降到 7.8KB。
- 这说明 evidence policy 必须同时覆盖 state evidence 和 action evidence。

v22 后的边界：

- `state.json` final snapshot 仍是完整状态，暂未预算化。
- summary 里的高层字段仍按原样保存。
- 下一轮可以做 state snapshot redaction / budgeted state artifact。

## 8. v23: state snapshot budget

v23 把 v22 留下的 `state.json` 边界补上：

```text
state_snapshot_max_raw_value_bytes = null | non-negative int
```

这不是改变 runtime state，而是改变 final artifact 的 evidence exposure：

- runtime 执行、verifier、recovery 仍使用完整 `EpisodeState`。
- summary 里的 `final_state_hash` 仍基于完整 state snapshot。
- 只有落盘的 `state.json` 通过 `serialize_state_for_artifact(...)` 预算化。

新增 CLI：

```bash
python3 scripts/run_fixture_benchmark.py \
  --state-delta-max-raw-value-bytes 128 \
  --action-arg-max-raw-value-bytes 128 \
  --state-snapshot-max-raw-value-bytes 128 \
  ...

python3 scripts/run_policy_diagnostic_benchmark.py \
  --state-snapshot-max-raw-value-bytes 128 \
  ...

python3 scripts/run_h3_ablation_benchmark.py \
  --state-snapshot-max-raw-value-bytes 128 \
  ...
```

大对象 stress 结果：

```text
scenario = mcpmark_large_database_state_delta_budget_stress

state_delta=full:max_raw=128;action_args:max_raw=128;state_snapshot:full
trace_bytes = 7803
state_bytes = 201290
state_delta_bytes = 2544
action_arg_bytes = 920

state_delta=full:max_raw=128;action_args:max_raw=128;state_snapshot:max_raw=128
trace_bytes = 7800
state_bytes = 2262
state_delta_bytes = 2544
action_arg_bytes = 920
state_snapshot_hash_nodes = 4
state_snapshot_values_omitted_nodes = 4
omitted_state_snapshot_value_bytes = 200056
raw_state_snapshot_value_bytes = 271
```

常规验证：

```text
11-case external fixture H3 under state+action+snapshot budget = 1.0
9-case policy diagnostics H3 under state+action+snapshot budget = 1.0
H3 fixture ablation keeps previous component drops
artifact validation = 121 scenario dirs
errors = []
unit tests = 69 tests OK
```

关键结论：

- v21 预算 `state_delta`。
- v22 预算 `action.args` 和 `action_signature`。
- v23 预算 final `state.json` snapshot。
- 现在 evidence policy 已经覆盖 state transition、action evidence、final snapshot 三个最大 artifact 面。

v23 后的边界：

- observation text、tool return text、summary 高层文本仍按原样保存。
- v23 当时还没有把 metrics 写回 benchmark summary；v24 已经补上这一点。
- v23 当时还没有 per-namespace evidence policy 和 top-k changed paths；v25 已经补上 per-namespace，v26 已经补上 state_delta path-count budget。

## 9. v24: embedded evidence-cost metrics

v24 把 v20-v23 的离线 evidence-cost measurement 写回 benchmark artifact：

```text
benchmark_summary.json -> artifact_metrics
ablation_summary.json  -> results[config].artifact_metrics
```

设计边界：

- 内嵌的是 compact metrics，只保留 `totals` / `by_state_delta_policy` / `by_evidence_policy` 等聚合。
- 不把 scenario 明细塞进 summary，避免 summary 自己变成大 artifact。
- `scripts/measure_trace_artifacts.py` 仍然保留完整 scenario-level 展开。
- CLI stdout 保持简洁，不直接打印大块 artifact metrics。

常规 fixture 验证：

```text
11-case external fixture H3:
success_rate = 1.0
artifact_metrics.scenario_count = 11
artifact_metrics does not include scenarios

H3 fixture ablation:
full artifact_metrics.scenario_count = 11
no_recovery artifact_metrics.totals.trace_bytes = 38504
```

大对象 stress 现在可以直接从 `benchmark_summary.json` 读出 evidence-cost table：

```text
state_snapshot:full
success_rate = 1.0
trace_bytes = 7800
state_bytes = 201290
state_delta_bytes = 2544
action_arg_bytes = 920

state_snapshot:max_raw=128
success_rate = 1.0
trace_bytes = 7801
state_bytes = 2262
state_delta_bytes = 2544
action_arg_bytes = 920
state_snapshot_hash_nodes = 4
omitted_state_snapshot_value_bytes = 200056
```

验证：

```text
python3 -m unittest discover -s tests
v24 snapshot: 71 tests
OK

fixture + ablation artifact validation = 110 scenario dirs
large stress artifact validation = 2 scenario dirs
errors = []
```

关键结论：

- v20 让 evidence-cost 可离线测量。
- v21-v23 让 evidence policy 覆盖 `state_delta`、`action.args`、`state.json`。
- v24 让 score summary 和 evidence-cost summary 同时落盘。
- 之后做论文表时，不需要再把 score 和 metrics 从两个地方手工拼起来。

当前边界：

- summary 里的高层 text 字段仍未预算化。
- observation/tool-return 仍未预算化。
- v24 当时还没有 top-k/path-count budget；v26 已补 state_delta path-count budget。

## 10. v25: per-namespace evidence budget

v25 把全局 evidence budget 推进到 namespace-aware policy：

```text
state_delta_namespace_max_raw_value_bytes
state_snapshot_namespace_max_raw_value_bytes
```

语义：

```text
默认使用全局 max_raw_value_bytes
如果 namespace map 里有 override，就用 namespace 的预算
namespace value = null 表示该 namespace 保持 full/raw
```

例子：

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

这表示：

- `state_delta.database` leaf 超过 8 bytes 就 hash/omit。
- 其他 state_delta namespace 仍按全局策略；如果全局是 null，就保留 raw。
- `state.json.database` 超过 8 bytes 就 hash/omit。
- `state.json.executed_actions` 明确保持 full/raw。

新增 validation：

- runtime 拒绝 unsupported namespace、负数、bool。
- trace schema 拒绝 malformed summary policy_config。
- metrics 的 `evidence_policy` 会把 namespace policy 编码进去，避免不同 evidence policy 被聚到同一个 bucket。

常规结果：

```text
11-case external fixture H3 under namespace budget = 1.0
9-case policy diagnostics H3 under namespace budget = 1.0
H3 fixture ablation keeps previous component drops
```

11-case fixture metrics：

```text
evidence_policy =
state_delta=full;ns=database:max_raw=8;action_args:full;state_snapshot:full;ns=database:max_raw=8,executed_actions:full

raw_state_value_nodes = 24
raw_values_omitted_nodes = 3
state_snapshot_hash_nodes = 2
```

大对象 targeted namespace stress：

```text
state_delta_namespace_max_raw_value_bytes = {"database": 128}
action_arg_max_raw_value_bytes = 128
state_snapshot_namespace_max_raw_value_bytes = {"database": 128, "executed_actions": 128}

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

验证：

```text
python3 -m unittest discover -s tests
v25 snapshot: 77 tests
OK

namespace fixture + ablation validation = 110 scenario dirs
namespace large stress + policy diagnostic validation = 10 scenario dirs
errors = []
```

关键结论：

- v21-v23 是 evidence budget 的三条主路径。
- v24 是 score/cost 同 summary。
- v25 是 evidence budget 从 global policy 进入 namespace-aware policy。
- 这让真实 benchmark 的设计更可控：文件可以保留可读，数据库/API/memory 可以 hash，executed action log 可以单独处理。

当前边界：

- v25 当时还没有 top-k changed paths / path-count budget；v26 已补 state_delta path-count budget。
- v25 当时还没有 summary / observation / tool-return text budget；v27 已补 runtime text evidence budget。
- namespace policy 目前是顶层 namespace，不是 path-level policy。

## 11. v26: state_delta path-count budget

v26 把 evidence policy 从 raw-value / namespace budget 继续推到 state evidence graph 的 fan-out：

```text
state_delta_max_changed_paths
state_delta_namespace_max_changed_paths
```

语义：

```text
None = 不限制
0 = 不展开 changed path，只保留 subtree hash/type/size/omitted count
k = 每个 state namespace 最多展开 k 个 changed path edges
namespace value = null 表示该 namespace 不限制 path fan-out
```

例子：

```bash
python3 scripts/run_fixture_benchmark.py \
  --fixture examples/policy_diagnostic_fixtures.jsonl \
  --ranker none \
  --level H3 \
  --state-delta-max-changed-paths 4 \
  --state-delta-namespace-max-changed-paths '{"files":null,"database":4}' \
  --output-dir /tmp/harness_path_budget_v26_fixture
```

policy key：

```text
state_delta=full;paths=4;path_ns=database:max_paths=4,files:full;action_args:full;state_snapshot:full
```

预算外 subtree 记录：

```text
path_budget_omitted = true
omitted_changed_path_edges
created_omitted_count / deleted_omitted_count / modified_omitted_count
unchanged_omitted_count
before_hash / after_hash
before_type / after_type
before_size_bytes / after_size_bytes
```

常规结果：

```text
11-case external fixture H3 under path budget = 1.0
9-case policy diagnostics H3 under path budget = 1.0
H3 fixture ablation keeps previous component drops
fixture + policy + ablation validation = 119 scenario dirs
errors = []
```

当前 11-case mini fixture 不够宽，所以 `paths=4` 没有触发 omitted metrics；这个是好事，说明小状态不会被无谓压缩。

临时 wide database stress：

```text
fixture = /tmp/harness_wide_path_budget_fixture_v26.jsonl
database.reports.final 有 80 个字段同时变化
```

对比：

```text
full:
  success_rate = 1.0
  trace_bytes = 40257
  state_delta_bytes = 17123
  modified_path_edges = 248
  raw_state_value_nodes = 242

paths4:
  success_rate = 1.0
  trace_bytes = 25223
  state_delta_bytes = 3427
  modified_path_edges = 12
  omitted_changed_path_edges = 236
  state_delta_path_budget_omitted_nodes = 3
  raw_state_value_nodes = 6
```

验证：

```text
python3 -m unittest discover -s tests
Ran 84 tests
OK

wide full + paths4 artifact validation = 2 scenario dirs
errors = []
```

关键结论：

- v21-v25 控制 raw-value exposure / namespace exposure。
- v26 控制 state evidence graph 的 path fan-out。
- wide state stress 里 `state_delta_bytes` 从 17123 降到 3427，同时 success_rate 保持 1.0。

当前边界：

- v26 当时还没有 observation / tool-return / summary text budget；v27 已补 runtime text evidence budget。
- 还没有 path-level selector policy，例如 `database.reports.* = 4`。
- 还没有真实 benchmark subset。

## 12. v27: runtime text evidence budget

v27 把 evidence budget 从 state / action / artifact 继续扩到 runtime text surface：

```text
observation_text_max_raw_value_bytes
tool_return_text_max_raw_value_bytes
summary_text_max_raw_value_bytes
```

语义：

```text
observation_text_max_raw_value_bytes:
  observe trace event 里的 observation_text 预算。

tool_return_text_max_raw_value_bytes:
  当 source_provenance == tool_return 时，覆盖 observation text budget。

summary_text_max_raw_value_bytes:
  写 summary.json / benchmark_summary.json 时预算 report_text 和 expected-state text。
```

预算外文本记录：

```text
raw_text_omitted = true
text_hash
text_size_bytes
text_budget_bytes
```

CLI：

```bash
python3 scripts/run_fixture_benchmark.py \
  --fixture examples/policy_diagnostic_fixtures.jsonl \
  --ranker none \
  --level H3 \
  --observation-text-max-raw-value-bytes 64 \
  --tool-return-text-max-raw-value-bytes 32 \
  --summary-text-max-raw-value-bytes 64 \
  --output-dir /tmp/harness_text_budget_v27_fixture
```

policy key：

```text
state_delta=full;action_args:full;observation_text:max_raw=64;tool_return_text:max_raw=32;summary_text:max_raw=64;state_snapshot:full
```

常规结果：

```text
11-case external fixture H3 under text budget = 1.0
9-case policy diagnostics H3 under text budget = 1.0
H3 fixture ablation keeps previous component drops
fixture + policy + ablation validation = 119 scenario dirs
errors = []
```

combined fixture + policy text metrics：

```text
scenario_count = 20
trace_text_values_omitted_nodes = 17
omitted_trace_text_value_bytes = 2159
summary_text_values_omitted_nodes = 2
omitted_summary_text_value_bytes = 138
```

long text stress：

```text
fixture = /tmp/harness_long_text_budget_fixture_v27.jsonl
tool_return observation ~= 12KB
final report / expected_files.report.md ~= 33KB
```

对比：

```text
raw:
  success_rate = 1.0
  trace_bytes = 117859
  summary_bytes = 39616
  raw_trace_text_value_bytes = 12331
  raw_summary_text_value_bytes = 33833

budgeted:
  success_rate = 1.0
  trace_bytes = 105687
  summary_bytes = 6150
  omitted_trace_text_value_bytes = 12331
  omitted_summary_text_value_bytes = 33824
  raw_trace_text_value_bytes = 0
  raw_summary_text_value_bytes = 9
```

验证：

```text
python3 -m unittest discover -s tests
Ran 88 tests
OK

long raw + budgeted artifact validation = 2 scenario dirs
errors = []
```

关键结论：

- v21-v26 控制 state/action/artifact evidence。
- v27 控制 runtime text surface。
- 对长文本 case，summary artifact 从 39616 bytes 降到 6150 bytes，同时 success_rate 保持 1.0。
- trace 仍然有一部分长 action args，需要和 v22 的 `action_arg_max_raw_value_bytes` 组合使用。

当前边界：

- v28 已补 evidence-profile preset。
- 还没有 path-level selector policy，例如 `database.reports.* = 4`。
- 还没有真实 benchmark subset。

## 13. v28: evidence-profile preset

v28 把 v21-v27 的 evidence knobs 收敛成三个可披露 profile：

```text
readable_full
bounded_readable
compact_private
```

CLI：

```bash
python3 scripts/run_fixture_benchmark.py \
  --fixture examples/policy_diagnostic_fixtures.jsonl \
  --ranker none \
  --level H3 \
  --evidence-profile bounded_readable \
  --output-dir /tmp/harness_profile_probe_fixture_bounded

python3 scripts/run_h3_ablation_benchmark.py \
  --fixture examples/policy_diagnostic_fixtures.jsonl \
  --ranker none \
  --evidence-profile compact_private \
  --output-dir /tmp/harness_profile_probe_ablation
```

语义：

- `readable_full`：默认全量可读。
- `bounded_readable`：小值保留 raw，大值写 hash/size/type evidence。
- `compact_private`：最大程度减少 raw exposure。

11-case fixture：

```text
readable_full H3 success_rate = 1.0
bounded_readable H3 success_rate = 1.0
compact_private H3 success_rate = 1.0
```

long-text stress：

```text
readable_full:
  trace_bytes = 117863
  summary_bytes = 39657
  state_bytes = 34427
  raw_action_arg_value_bytes = 33865
  raw_summary_text_value_bytes = 33833

bounded_readable:
  trace_bytes = 5240
  summary_bytes = 6334
  state_bytes = 1071
  raw_action_arg_value_bytes = 37
  raw_summary_text_value_bytes = 9

compact_private:
  trace_bytes = 5525
  summary_bytes = 6489
  state_bytes = 2368
  raw action/state/text exposure = 0
```

compact fixture ablation：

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

验证：

```text
compact fixture + policy validation = 20 scenario dirs, errors = []
compact ablation + bounded fixture + readable fixture validation = 121 scenario dirs, errors = []
long readable + bounded + compact validation = 3 scenario dirs, errors = []
```

关键结论：

- `bounded_readable` 适合作为真实 benchmark subset 的默认 profile。
- `compact_private` 是 raw exposure lower-bound profile。
- profile 不改变 H3 component drop 结构。
- artifact metrics 现在有 `by_evidence_profile`。

当前边界：

- 还没有 real benchmark subset。
- 还没有 blind vs backbone-assisted profile ablation。
- 还没有 H4 profile / knob search。

## 14. backbone 接入方式

新增了一个不会把 token 写进仓库的适配层：

- `harness_runtime/backbone.py`
- `scripts/probe_backbone.py`
- `env.example`

环境变量：

- `HARNESS_OPENAI_BASE_URL`
- `HARNESS_OPENAI_API_KEY`
- `HARNESS_OPENAI_MODEL`
- `HARNESS_OPENAI_TIMEOUT_S`

这层的目标是后续接 GPT-5.4 / GPT-5.5 兼容 backbone，先做最小 probe，再接到 benchmark runner。

## 15. 明早 8 点的交接检查

如果要在北京时间早上 8 点收复当前状态，优先看这 8 件事：

1. `CONTEXT.md` 是否仍然准确。
2. `python3 -m unittest discover -s tests` 是否仍然通过。
3. `scripts/probe_backbone.py` 是否可以用环境变量接到兼容 endpoint。
4. 真实 benchmark 接入点选哪一个：
   - AgentCanary / ATBench / AgentS4D trajectory-safety subset
   - SWE-bench Lite
   - tau-bench
   - MCPMark / MCP-Bench subset
5. Git 是否已经推到远端主分支。
6. external fixture adapter 是否继续扩展到更多真实 case。
7. backbone-assisted H3 ablation 是否开始跑。
8. `bounded_readable` 是否可以作为真实 benchmark subset 的默认 profile。

## 16. 下一步实验建议

1. 先做一个非常小的 backbone probe，不直接跑大 benchmark。
2. 继续在 backbone benchmark 上看 action-level ranking 对 postcondition / clarification 的影响。
3. 跑 backbone-assisted H3 ablation，看 ranker 是否掩盖 component drop。
4. 先选 AgentCanary / ATBench / MCPMark 的 10-20 个小 subset，验证 H0-H3 差异是否还能保留。
5. 在真实大对象 benchmark 上用 `readable_full` / `bounded_readable` / `compact_private` 复测 evidence-cost table。
6. 把 `bounded_readable` 作为默认 profile 接真实 subset。
7. 如真实 benchmark 需要，再做 path-level selector policy。
8. 最后再做 H4 runtime/profile search。
9. 保留 fixture / provenance / memory slices 的 blind / backbone-assisted 双模式比较。

## 17. 当前仓库定位

这个仓库现在已经不是纯文档仓库，而是：

- research notes
- corpus index
- runtime prototype
- diagnostic benchmark runner
- backbone adapter scaffold

下一步继续把它推向真正的实验仓库。
