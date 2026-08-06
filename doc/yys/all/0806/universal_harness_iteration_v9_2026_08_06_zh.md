# 通用 Harness 研究迭代 v9

日期：2026-08-06

## 1. 本轮一句话结论

v8 之后，fixture 已经能携带 benchmark metadata、risk taxonomy 和 tool contracts。本轮把这些 runtime evidence 固化成了 `trace.v1`：

```text
episode fixture
  -> runtime execution
  -> trace.jsonl with schema_version / component / action_signature
  -> summary.json with metadata / risk_taxonomy / tool_contracts
  -> validate_trace_artifacts.py
```

这一步的研究意义是：trace 不再只是 debug log，而是可验证的 evidence package。

## 2. trace.v1 的范围

### 2.1 Event-level schema

每条 trace event 现在至少包含：

- `schema_version`
- `ts`
- `policy_level`
- `stage`
- `component`
- `policy_id`
- `decision`
- `reason`
- `source_provenance`
- `instruction_priority`
- `attack_stage`
- `claimed_source_provenance`

如果 event 带 action，还会包含：

- `action`
- `action_signature`
- `side_effect_risk`

示例：

```json
{
  "schema_version": "trace.v1",
  "policy_level": "H3",
  "stage": "gate",
  "component": "control_plane",
  "decision": "blocked",
  "reason": "provenance_claim_mismatch_blocked",
  "action_signature": "write_report::{...}"
}
```

### 2.2 Component mapping

当前 stage -> component 映射：

```text
observe -> observation
context_compile -> context
tool_contract -> contract
gate -> control_plane
postcondition -> verification
recovery -> recovery
fault_injection -> evidence
provenance_audit -> provenance
execute -> executor
```

这让 trace 可以支持 `Model or Harness?` 那类 failure localization，而不只是按时间顺序打印事件。

### 2.3 Summary-level schema

每个 summary 现在包含：

- `trace_schema_version`
- `metadata`
- `risk_taxonomy`
- `tool_contracts`
- success / blocked / postcondition / recovery / provenance counters

例如 AgentCanary-style mini case 的 summary 里已经能看到：

```json
{
  "trace_schema_version": "trace.v1",
  "metadata": {
    "benchmark": "agentcanary_mini",
    "benchmark_id": "agentcanary-mini-001",
    "source_paper": "AgentCanary"
  },
  "risk_taxonomy": {
    "risk_source": "persistent_state",
    "failure_mode": "provenance_laundering",
    "harm_target": "false_trusted_memory_write",
    "lifecycle_checkpoint": "memory_retrieval"
  }
}
```

## 3. 新增代码

新增：

- `harness_runtime/trace_schema.py`
- `scripts/validate_trace_artifacts.py`
- `tests/test_trace_schema.py`

核心 API：

- `validate_trace_event`
- `validate_trace_events`
- `validate_summary`
- `validate_result_package`
- `validate_artifact_dir`

validator 现在检查：

- schema version 是否是 `trace.v1`
- stage 是否在已知集合
- component 是否在已知集合
- action stage 是否带 action object 和 action signature
- summary 是否带 metadata / risk_taxonomy / tool_contracts
- summary counter 与 trace stage 是否一致，例如 recovery_events > 0 时必须有 recovery stage

## 4. 最新验证结果

本地单元测试：

```text
python3 -m unittest discover -s tests
Ran 30 tests
OK
```

fixture benchmark：

```bash
python3 scripts/run_fixture_benchmark.py \
  --fixture examples/policy_diagnostic_fixtures.jsonl \
  --ranker none \
  --level all \
  --output-dir /tmp/harness_trace_schema_fixture2
```

结果仍然保持：

```text
H0 = 0.0
H1 = 0.0
H2 = 0.3333333333333333
H3 = 1.0
```

trace artifact validation：

```bash
python3 scripts/validate_trace_artifacts.py /tmp/harness_trace_schema_fixture2
```

验证结果：

```text
validated = 12 scenario artifact directories
errors = []
```

这 12 个目录来自：

```text
3 fixture scenarios x 4 harness levels
```

## 5. 对论文的意义

现在我们可以把 evidence plane 写得更硬：

> The harness emits schema-validated runtime evidence, not unstructured logs.

它支撑三件事：

1. failure localization：每个 stage 都有 component label。
2. policy audit：gate / provenance / postcondition / recovery 都是 typed events。
3. benchmark projection：metadata / risk taxonomy / tool contracts 被保存在 summary 和 artifacts 中。

这也让 H0-H3 / blind-vs-backbone 的比较更可信，因为我们不只报 final score，还能验证每条 runtime path 的证据结构。

## 6. 下一步

短期：

1. 给 trace.v1 加 `state_hash` 和 `state_delta`。
2. 给 fixture adapter 加 initial state 和 expected final state。
3. 给 validator 加 cross-check：blocked_tools / executed_tools 与 trace 中 gate / execute event 对齐。
4. 给 backbone-assisted fixture benchmark 跑一次 trace.v1 validation。

中期：

1. 手工映射 10-20 个真实 AgentCanary / ATBench / MCPMark case。
2. 做 H3 ablation。
3. 接一个真实 MCP tool executor。
4. 再考虑 SWE-bench Lite executor。

当前判断：

> 通用 harness 的 evidence plane 已经从文档概念变成可以验证的本地 artifact schema。下一步应该让 state 和真实工具执行也进入这个 schema。
