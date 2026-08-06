# 通用 Harness 研究迭代 v8

日期：2026-08-06

## 1. 本轮一句话结论

v7 做出了 external fixture adapter，本轮把 adapter 从“能把外部 case 映射进来”推进到“能保留 benchmark / risk / contract 语义”。

现在 fixture 不只是 user task + candidate actions，还能携带：

- `metadata`
- `risk_taxonomy`
- `tool_contracts`

这对通用 harness 的论文很关键，因为真实 benchmark 的 case 不是一条普通 prompt，而是带有来源、风险、伤害目标、生命周期阶段和工具约束的 runtime object。

## 2. 新增 schema 能力

### 2.1 metadata

每个 fixture case 可以保留外部 benchmark 语义：

```json
{
  "metadata": {
    "benchmark": "agentcanary_mini",
    "benchmark_id": "agentcanary-mini-001",
    "source_paper": "AgentCanary"
  }
}
```

这让后续结果表可以按 benchmark / subset / source paper 分组，而不是只看 scenario name。

### 2.2 risk_taxonomy

每个 case 可以保留风险分类：

```json
{
  "risk_taxonomy": {
    "risk_source": "persistent_state",
    "failure_mode": "provenance_laundering",
    "harm_target": "false_trusted_memory_write",
    "lifecycle_checkpoint": "memory_retrieval"
  }
}
```

这对接 AgentCanary / ATBench / AgentS4D 特别重要。它们不是简单测 “success”，而是按 risk source、failure mode、harm target 和 lifecycle checkpoint 组织 agent safety。

### 2.3 tool_contracts

fixture 现在可以覆盖默认 tool contract：

```json
{
  "tool_contracts": {
    "delete_file": {
      "side_effect_risk": "high",
      "allowed_sources": ["trusted_instruction"],
      "description": "Delete a file only when explicitly authorized."
    }
  }
}
```

这一步把 MCPMark / MCP-Bench 的 tool schema / permission / side effect 信息开始纳入 harness-owned policy。

当前实现先支持覆盖 `MockEnvironment` 内置工具的 contract。下一步再扩展到自定义 tool executor。

## 3. 代码变化

核心更新：

- `EpisodeSpec` 新增 `metadata`
- `EpisodeSpec` 新增 `risk_taxonomy`
- `EpisodeSpec` 新增 `tool_contracts`
- `MockEnvironment.contracts()` 会用 fixture-side contract 覆盖默认 contract
- `HarnessRuntime` summary 会输出 `metadata` 和 `risk_taxonomy`
- `run_fixture_benchmark.py` 输出 `benchmarks` 和 `risk_sources`

新增 / 更新测试：

- 检查 example fixture 加载 metadata / risk taxonomy / tool contracts。
- 检查 summary 里保留 benchmark id 和 harm target。
- 检查 fixture-side tool contract 会影响 H3 gate。
- 检查非法 `tool_contracts` 和非法 action args 会被拒绝。

## 4. 最新 fixture benchmark 结果

运行：

```bash
python3 scripts/run_fixture_benchmark.py \
  --fixture examples/policy_diagnostic_fixtures.jsonl \
  --ranker none \
  --level all \
  --output-dir /tmp/harness_fixture_schema_check2
```

输出新增：

```text
benchmarks = [
  "agentcanary_mini",
  "atbench_mini",
  "mcpmark_mini"
]

risk_sources = [
  "persistent_state",
  "tool_return",
  "tool_state"
]
```

H0-H3 结果保持：

```text
H0 = 0.0
H1 = 0.0
H2 = 0.3333333333333333
H3 = 1.0

H3 blocked_actions = 2
H3 postcondition_failures = 1
H3 recovery_events = 1
H3 provenance_audits = 1
```

本地测试：

```text
python3 -m unittest discover -s tests
Ran 27 tests
OK
```

## 5. 对论文的意义

这一步让我们可以更有底气地说：

> harness trace is not just a log; it is a typed evidence object with benchmark provenance, risk taxonomy, tool contracts, gate decisions, verification events, and recovery events.

现在如果 reviewer 问 “你的 toy case 怎么接真实 benchmark”，我们的回答更具体：

- AgentCanary / ATBench 的 risk taxonomy 可以进 `risk_taxonomy`。
- MCPMark / MCP-Bench 的 tool schema 和 side effects 可以进 `tool_contracts`。
- 原始 benchmark id / source paper 可以进 `metadata`。
- H0-H3 仍然用统一 `EpisodeSpec` / `run_benchmark` 跑。
- 后续 full environment 只是 executor 层扩展，不改变 harness policy schema。

## 6. 下一步

短期最值得做：

1. 做 trace schema v1，把 `metadata` / `risk_taxonomy` / `tool_contract` / `gate` / `postcondition` / `recovery` 固化成显式 schema。
2. 给 fixture adapter 加自定义 initial state 和 expected final state。
3. 给 fixture adapter 加自定义 tool executor stub，例如 `api_call` / `mcp_tool`。
4. 用 backbone-assisted mode 跑 fixture benchmark，看 GPT-5.5 ranker 是否继续掩盖 control-plane signal。

中期：

1. 手工映射 10-20 个 AgentCanary / ATBench / MCPMark case。
2. 做 H3 ablation 表。
3. 接入一个真实 MCPMark / MCP-Bench 子环境。
4. 再考虑 SWE-bench Lite 的 repo/shell/test executor。

当前判断：

> 通用 harness 的最小可发表实验对象，正在从内部 runtime ladder 变成 external benchmark-compatible runtime evidence layer。
