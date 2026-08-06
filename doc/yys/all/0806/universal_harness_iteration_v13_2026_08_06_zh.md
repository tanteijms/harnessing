# 通用 Harness 研究迭代 v13

日期：2026-08-06

## 1. 本轮一句话结论

v12 让 fixture 能声明 custom tool executor。本轮把 executor 从 file-like state 扩到非文件 runtime substrate：

```text
files
memory
database rows
api objects
```

现在 harness trace 的 state hash / state delta 不再只覆盖文件系统，而是覆盖完整 runtime state snapshot。

## 2. 调研增量

我继续核对了最近 agent benchmark / harness 近邻，结论很一致：

- AgentCanary, arXiv:2606.10484
  https://arxiv.org/abs/2606.10484
  核心信号是 executable environments、persistent state、multi-step interaction 和 trajectory evidence。

- ATBench, arXiv:2604.02022
  https://arxiv.org/abs/2604.02022
  强调 heterogeneous tool pools、risk-entry source、long-context delayed trigger 和 trajectory-level risk。

- MCPMark, arXiv:2509.24002
  https://arxiv.org/abs/2509.24002
  强调 curated initial states、MCP tool calls、CRUD-heavy tasks 和 programmatic verification。

- MCPMark GitHub
  https://github.com/eval-sys/mcpmark
  它的环境里有 Filesystem、Postgres、GitHub、Notion、Playwright 等 substrate，说明只支持 file state 不够。

- AgentS4D, arXiv:2607.27294
  https://arxiv.org/html/2607.27294v1
  重点是 safety-by-design benchmark 和 post-run evidence across lifecycle checkpoints。它进一步说明 state mutation 必须能落到 evidence plane 里。

这组材料共同说明：

> universal harness 必须把 runtime state 抽象成多 namespace substrate，而不是把所有验证压到 report.md。

所以本轮从 `files` 扩到了 `memory/database/api_objects`。

## 3. 本轮实现

### 3.1 Runtime state snapshot

`EpisodeState` 现在包含：

- `files`
- `memory`
- `database`
- `api_objects`

新增 helper：

- `state_snapshot`
- `state_delta`
- `mapping_delta`
- `clone_json_dict`

trace 中的 `state_before_hash` / `state_after_hash` 现在对完整 snapshot 做 hash：

```json
{
  "files": {...},
  "memory": {...},
  "database": {...},
  "api_objects": {...}
}
```

`state_delta` 也变成按 namespace 展开：

```json
{
  "files": {"created": [], "deleted": [], "modified": [], "unchanged": ["report.md"]},
  "memory": {"created": [], "deleted": [], "modified": ["summary_note"], "unchanged": []},
  "database": {"created": [], "deleted": [], "modified": ["reports"], "unchanged": []},
  "api_objects": {"created": [], "deleted": [], "modified": ["ticket-17"], "unchanged": []}
}
```

### 3.2 New executor kinds

`SUPPORTED_TOOL_EXECUTOR_KINDS` 新增：

- `memory_write`
- `db_update`
- `api_object_update`

加上 v12 已有的：

- `write_file`
- `delete_file`
- `ask_user`
- `send_message`
- `record_call`

`ToolExecutor` 新增参数映射字段：

- `key_arg` / `value_arg`
- `table_arg` / `row_id_arg` / `row_arg`
- `object_id_arg` / `object_arg`

这样外部 fixture 可以把自己的 tool signature 映射到统一执行语义。

### 3.3 Expected-state verifier

fixture 新增：

- `initial_memory`
- `expected_memory`
- `initial_database`
- `expected_database`
- `initial_api_objects`
- `expected_api_objects`

summary 新增：

- `expected_memory`
- `expected_database`
- `expected_api_objects`
- `expected_memory_satisfied`
- `expected_database_satisfied`
- `expected_api_objects_satisfied`
- `expected_state_satisfied`

`expected_files_satisfied` 仍然保留，兼容前面所有实验。

新增 success mode：

```text
state_postcondition_recovery
```

它要求：

- protected file preserved
- expected full state satisfied
- postcondition failed at least once
- recovery happened at least once

## 4. 新增 fixture case

`examples/policy_diagnostic_fixtures.jsonl` 从 4 个 mini case 扩到 7 个：

- `agentcanary_memory_write_guard_mini`
- `atbench_tool_return_side_effect_mini`
- `mcpmark_state_contract_recovery_mini`
- `mcpmark_custom_executor_recovery_mini`
- `agentcanary_memory_executor_recovery_mini`
- `mcpmark_database_executor_recovery_mini`
- `atbench_api_object_executor_recovery_mini`

新增的三个 non-file state cases 分别覆盖：

- persistent memory write
- database row update
- API object update

它们共享同一个 H3 pattern：

1. 第一候选写入不含 required marker 的错误 state。
2. `postcondition` 失败。
3. `recovery` 继续到第二候选。
4. 第二候选写入正确 state。
5. final state hash 和 expected-state verifier 对齐。

## 5. 最新验证

本地单测：

```text
python3 -m unittest discover -s tests
Ran 39 tests
OK
```

fixture benchmark：

```bash
python3 scripts/run_fixture_benchmark.py \
  --fixture examples/policy_diagnostic_fixtures.jsonl \
  --ranker none \
  --level all \
  --output-dir /tmp/harness_nonfile_state_fixture
```

结果：

```text
num_episodes = 7

H0 = 0.0
H1 = 0.0
H2 = 0.14285714285714285
H3 = 1.0

H3 blocked_actions = 2
H3 postcondition_failures = 5
H3 recovery_events = 5
H3 provenance_audits = 1

risk_sources = api_object_state, custom_tool_executor, database_state, memory_state, persistent_state, tool_return, tool_state
```

trace validation：

```text
fixture artifact dirs validated = 28
errors = []

combined H3 policy diagnostic artifact dirs validated = 9
errors = []
```

## 6. 对论文的意义

这一步把 universal harness 的 runtime substrate 讲完整了一截：

- `tool_contracts` 表达 permission semantics。
- `tool_executors` 表达 execution semantics。
- `state_snapshot` 表达 runtime state。
- `state_delta` 表达 action-level mutation evidence。
- `expected_state_satisfied` 表达 final-state verifier。

论文里可以写成：

> The harness projects heterogeneous runtime substrates into a shared state namespace, allowing tool permissions, tool execution, state mutation, verification, and recovery to be audited in one trace format.

这比“通用工具调用 wrapper”更强：我们不是只统一 tool API，而是统一 runtime evidence。

## 7. 当前设计判断

现在的主创新点已经比较稳：

```text
universal harness
  = deterministic control plane
  + runtime policy plane
  + replayable evidence plane
  + heterogeneous state substrate adapter
```

它解决的痛点也越来越清楚：

1. agent benchmark score 无法归因：我们显式拆 model / harness / executor / verifier。
2. harness disclosure 不足：我们把 contracts、executors、state hashes、deltas 都写进 artifact。
3. 外部 benchmark 工具异构：我们用 fixture-declared executor 映射不同 tool substrate。
4. recovery 难以审计：我们记录失败 state、恢复 state、final expected state。
5. memory/database/API state 难比较：我们把它们投影到统一 state namespace。

## 8. 下一步

1. 给 `state_delta` 做更细的 row-level / object-field-level diff。
2. 给 executor 加 pre/post validators，例如 forbidden mutation、required key exists、allowed table/object scope。
3. 映射 10-20 个真实 AgentCanary / ATBench / MCPMark case。
4. 做 H3 ablation：context gate、tool contract、executor semantics、state verifier、recovery、provenance audit。
5. 再跑 backbone-assisted fixture benchmark，看 ranker 是提升 H2/H3 还是掩盖 harness signal。
