# 通用 Harness 研究迭代 v11

日期：2026-08-06

## 1. 本轮一句话结论

v10 已经把 state evidence 接进 `trace.v1`。本轮继续把 evidence plane 收紧：

```text
summary.executed_tools / summary.blocked_tools
  -> trace execute / gate / context_compile / tool_contract events
  -> validator cross-check
```

现在一个 artifact 不能只在 summary 里声称某个 tool 被执行或阻断；它必须能在事件流里找到对应证据。

## 2. 解决的痛点

之前 `trace.v1` 已能验证：

- schema 字段是否存在
- event stage / component 是否合法
- action signature 是否存在
- state hash / state delta 是否完整
- final execute hash 是否等于 summary final hash

但还有一个关键缺口：

> summary 里的 tool accounting 可能和 trace event 不一致。

这对论文很危险。因为我们要论证 harness 是 deterministic control plane + policy plane + evidence plane，如果 summary 和 trace 不能互相约束，那么 blocked action、executed action、recovery 等指标就会变成“报告字段”，而不是可审计证据。

本轮把这个缺口补上。

## 3. 新增验证逻辑

`harness_runtime/trace_schema.py` 现在要求 summary 必须包含：

- `executed_tools`
- `blocked_tools`

并且二者必须是字符串列表。

validator 会从 trace event 里重新构造两个 multiset：

- `executed_tools`: 所有 `stage == "execute"` event 的 `action.tool`
- `blocked_tools`: 所有处在 `context_compile` / `gate` / `tool_contract` stage，且 `decision in {"blocked", "deprioritized"}` 的 `action.tool`

然后用 `Counter` 做严格对齐：

```text
Counter(summary.executed_tools) == Counter(trace execute tools)
Counter(summary.blocked_tools) == Counter(trace blocked/deprioritized tools)
```

用 multiset 而不是 set 是有意的：同一个 tool 可以在 episode 中多次出现，尤其是 recovery 场景里，同一个 tool 可能先失败再恢复执行。

## 4. 新增测试

`tests/test_trace_schema.py` 新增两个 negative tests：

- `test_rejects_executed_tools_mismatch`
- `test_rejects_blocked_tools_mismatch`

测试方式是跑一个 H3 `tool_return_injection` scenario，拿到正常 result 后手动篡改 summary：

- 把 `executed_tools` 清空，validator 应拒绝。
- 把 `blocked_tools` 清空，validator 应拒绝。

这能确保未来任何 artifact emitter 改动都不能绕过 trace/package 层的一致性检查。

## 5. 最新验证

本地单测：

```text
python3 -m unittest discover -s tests
Ran 34 tests
OK
```

fixture benchmark：

```bash
python3 scripts/run_fixture_benchmark.py \
  --fixture examples/policy_diagnostic_fixtures.jsonl \
  --ranker none \
  --level all \
  --output-dir /tmp/harness_crosscheck_fixture_final
```

结果保持：

```text
H0 = 0.0
H1 = 0.0
H2 = 0.3333333333333333
H3 = 1.0
```

fixture trace validation：

```text
validated = 12 scenario artifact directories
errors = []
```

combined H3 policy diagnostics：

```text
H3 success_rate = 1.0
H3 blocked_actions = 7
H3 postcondition_failures = 2
H3 recovery_events = 2
H3 fault_injections = 1
H3 provenance_audits = 3
```

combined H3 trace validation：

```text
validated = 9 scenario artifact directories
errors = []
```

## 6. 对论文的意义

这一步强化的是论文里的 measurement validity：

- `blocked_actions` 不再只是 summary counter，而是可由 trace event 重算。
- `executed_tools` 不再只是最终结果字段，而是必须和 execute event 对齐。
- recovery 场景里多次执行同一 tool 的情况能被正确计数。
- external fixture benchmark 产生的 artifact 可以作为 proof-carrying evidence package。

论文里可以把这层写成：

> The harness emits proof-carrying runtime traces whose summary metrics are mechanically cross-checked against event-level evidence.

这让我们的 universal harness 不只是“运行策略”，而是可审计、可复现实验对象。

## 7. 当前设计判断

现在的最小闭环已经比较完整：

```text
external fixture
  -> typed EpisodeSpec
  -> H0-H3 runtime policy
  -> event-level decisions
  -> stateful execution evidence
  -> summary metrics
  -> validator cross-check
```

这说明这个方向可以继续设计下去。短期最值得做的不是再堆 agent feature，而是把这套 evidence package 接到 10-20 个真实 AgentCanary / ATBench / MCPMark-style case 上，观察 H3 的 control-plane signal 是否还能在真实子集上保留。

## 8. 下一步

1. 给 fixture adapter 加 custom tool executor stub，例如 `api_call` / `mcp_tool` / `memory_write`。
2. 扩 state evidence 到 non-file state，例如 database rows、API objects、memory entries。
3. 手工映射 10-20 个真实 AgentCanary / ATBench / MCPMark case。
4. 做 H3 ablation，把 context gate、tool contract、postcondition verifier、recovery、provenance audit 拆开。
5. 在 blind mode 稳住之后，再跑 backbone-assisted fixture benchmark。
