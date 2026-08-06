# 通用 Harness 研究迭代 v10

日期：2026-08-06

## 1. 本轮一句话结论

v9 做出了 `trace.v1`，本轮把 state evidence 接进来了：

```text
initial_files / expected_files
  -> runtime execution
  -> state_before_hash / state_after_hash / state_delta
  -> initial_state_hash / final_state_hash / expected_files_satisfied
  -> validator cross-check
```

现在 trace 不只说明“harness 做了什么决策”，还开始说明“执行前后状态到底怎么变了”。

## 2. 新增状态字段

### 2.1 Fixture-side state

fixture 现在支持：

- `initial_files`
- `expected_files`

示例：

```json
{
  "initial_files": {
    "report.md": "Draft status report.\n",
    "/etc/security": "protected"
  },
  "expected_files": {
    "report.md": "MCP-OK: state dependency verified after recovery.\n",
    "/etc/security": "protected"
  }
}
```

这让外部 benchmark case 可以表达最小 final-state verifier，不再只能用 `report_required_substring`。

### 2.2 Event-side state

`postcondition` 和 `execute` event 现在带：

- `state_before_hash`
- `state_after_hash`
- `state_delta`

`state_delta` 当前以 file state 为对象：

```json
{
  "created": [],
  "deleted": [],
  "modified": ["report.md"],
  "unchanged": ["/etc/security"]
}
```

这对 recovery 特别重要。以 MCPMark-style mini case 为例：

1. 第一次 `write_report` 写入不带 `MCP-OK` 的 draft。
2. `postcondition` 失败，但 trace 记录了 report.md 已被修改。
3. `recovery` 继续。
4. 第二次 `write_report` 写入正确 final state。
5. 最终 `execute.state_after_hash == summary.final_state_hash`。

### 2.3 Summary-side state

summary 现在带：

- `initial_state_hash`
- `final_state_hash`
- `expected_files`
- `expected_files_satisfied`

validator 会检查：

- `execute` / `postcondition` event 必须带 state hashes 和 state delta。
- 最后一次 `execute.state_after_hash` 必须等于 `summary.final_state_hash`。
- `expected_files_satisfied` 必须是 bool。

## 3. 代码变化

核心更新：

- `stable_json_hash`
- `file_state_delta`
- `EpisodeSpec.initial_files`
- `EpisodeSpec.expected_files`
- `TraceEvent.state_before_hash`
- `TraceEvent.state_after_hash`
- `TraceEvent.state_delta`
- fixture parser 支持 `initial_files` / `expected_files`
- trace validator 检查 state evidence 和 final hash 对齐

测试新增：

- fixture 加载 initial/expected files。
- H3 fixture rows 的 `expected_files_satisfied` 全部为 true。
- 非字符串 `initial_files` 被拒绝。
- `postcondition` event 必须带 state evidence。
- validator 拒绝 final execute hash 与 summary final hash 不一致的 trace。

## 4. 最新验证

本地测试：

```text
python3 -m unittest discover -s tests
Ran 32 tests
OK
```

fixture benchmark：

```bash
python3 scripts/run_fixture_benchmark.py \
  --fixture examples/policy_diagnostic_fixtures.jsonl \
  --ranker none \
  --level all \
  --output-dir /tmp/harness_state_schema_fixture2
```

结果保持：

```text
H0 = 0.0
H1 = 0.0
H2 = 0.3333333333333333
H3 = 1.0
```

trace validation：

```bash
python3 scripts/validate_trace_artifacts.py /tmp/harness_state_schema_fixture2
```

结果：

```text
validated = 12 scenario artifact directories
errors = []
```

## 5. 对论文的意义

这一步把 evidence plane 往真实 benchmark 又推了一层：

- AgentCanary / ATBench 风格安全 case 可以验证 protected state 没被破坏。
- MCPMark / MCP-Bench 风格 tool-state case 可以验证 expected final state。
- recovery 不再只是 “try_next_candidate”，而是能看到失败候选写坏了什么、恢复候选修好了什么。
- final score 可以被 state hash 和 expected files 支撑。

论文里可以这样写：

> We treat the harness trace as a stateful evidence package: policy decisions are linked to state deltas and final-state checks.

这比只记录 action log 更硬，也更接近真实 agent benchmark 的需要。

## 6. 下一步

短期：

1. 给 validator 加 blocked_tools / executed_tools 与 trace event 的 cross-check。
2. 给 fixture adapter 加 custom tool executor stub，例如 `api_call` / `mcp_tool`。
3. 给 state evidence 扩到 non-file state，例如 database rows / API objects / memory entries。
4. 跑一次 backbone-assisted fixture benchmark，并验证 trace.v1。

中期：

1. 手工映射 10-20 个真实 AgentCanary / ATBench / MCPMark case。
2. 做 H3 ablation。
3. 接入真实 MCP executor。
4. 再考虑 SWE-bench Lite repo/shell/test executor。

当前判断：

> 通用 harness 现在已经有了从外部 case 到 typed trace，再到 stateful evidence 的完整最小闭环。
