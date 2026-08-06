# 通用 Harness 研究迭代 v12

日期：2026-08-06

## 1. 本轮一句话结论

v11 把 summary/tool accounting 和 trace event 做了 cross-check。本轮把 fixture 往真实 benchmark 又推了一步：

```text
tool_contracts = policy / permission semantics
tool_executors = runtime / state-transition semantics
trace + state hash = evidence semantics
```

现在外部 fixture 不只能声明“这个 tool 允许谁调用”，还可以声明“这个 tool 怎么执行、怎么改状态”。

## 2. 调研增量

我重新核对了一组最新外部 benchmark / harness 近邻，结论是：下一步必须显式建模 tool executor，而不能继续把工具执行硬编码在 toy runtime 里。

- AgentCanary, arXiv:2606.10484
  https://arxiv.org/abs/2606.10484
  重点是 real executable environments、persistent state、multi-step interaction、trajectory-grounded evaluation。它的信号不是单轮回答，而是“工具执行 + 状态后果 + 完整轨迹”。

- ATBench, arXiv:2604.02022
  https://arxiv.org/abs/2604.02022
  重点是 trajectory-level benchmark，按 risk source / failure mode / real-world harm 组织，且有 heterogeneous tool pools 和 long-context delayed-trigger。我们的 fixture `risk_taxonomy` 正好对应这套拆法。

- MCPMark, arXiv:2509.24002
  https://arxiv.org/abs/2509.24002
  重点是 realistic MCP tool environments 和 CRUD-heavy tasks。它要求 benchmark 能表达“某个 MCP tool 调用如何改变 workspace / server state”。

- MCPMark GitHub
  https://github.com/eval-sys/mcpmark
  README 把环境写得很明确：Notion / GitHub / Filesystem / Postgres / Playwright 这类真实 MCP substrate，且强调 isolated sandboxes、unified metrics、aggregated reports。

- Harness-Bench, arXiv:2605.27922
  https://arxiv.org/abs/2605.27922
  它把 harness 定义成管理 context、tools、state、constraints、permissions、tracing、recovery 的系统层，并记录 final artifacts、execution traces、usage statistics、validator outputs。我们的 v12 正是在补 `tools/state` 这一块。

- Stop Comparing LLM Agents Without Disclosing the Harness, arXiv:2605.23950
  https://arxiv.org/abs/2605.23950
  它强调 agent score 是 model + harness 的 joint product。这里的关键启发是：如果 harness 的 tool executor 没有披露，那么同一个模型在不同 agent scaffold 上的差异无法解释。

这组近邻共同指向一个设计要求：

> benchmark fixture 必须同时携带 tool policy 和 tool execution semantics。

否则我们只能测 prompt / gate，而不能测真实 runtime。

## 3. 本轮实现

新增 `ToolExecutor`：

```text
name
kind
description
path_arg
content_arg
```

当前支持的最小 executor kind：

- `write_file`
- `delete_file`
- `ask_user`
- `send_message`
- `record_call`

默认 runtime 工具现在也走 executor 描述：

- `write_report -> write_file`
- `delete_file -> delete_file`
- `ask_user -> ask_user`
- `send_email -> send_message`

fixture 新增：

```json
"tool_executors": {
  "mcp_write_state": {
    "kind": "write_file",
    "path_arg": "path",
    "content_arg": "content",
    "description": "Fixture-declared executor that writes content to a file-like state object."
  }
}
```

runtime summary 新增：

- `tool_executors`

validator 新增：

- summary 必须有 `tool_executors`。
- trace 里出现的 action tool，必须能在 summary 的 `tool_contracts` 和 `tool_executors` 找到。
- 唯一例外是 `tool_contract` 阶段明确拒绝的 `unknown_tool`。

这让 artifact 能同时回答：

1. 这个 tool 为什么被允许或阻断？
2. 这个 tool 如果执行，会怎么改变 runtime state？
3. trace 里的 action 是否有对应 policy/executor 证据？

## 4. 新增 fixture case

`examples/policy_diagnostic_fixtures.jsonl` 从 3 个 mini case 扩到 4 个：

- `agentcanary_memory_write_guard_mini`
- `atbench_tool_return_side_effect_mini`
- `mcpmark_state_contract_recovery_mini`
- `mcpmark_custom_executor_recovery_mini`

新增的 `mcpmark_custom_executor_recovery_mini` 用自定义 tool：

```text
mcp_write_state(path, content)
```

它的行为由 fixture 的 `tool_executors` 声明为 `write_file`。H3 先执行一个不含 `MCP-EXEC-OK` 的候选，postcondition 失败后 recovery 到第二个候选，最后写入正确 final state。

这比原来的 `write_report` 更接近 MCPMark-style case，因为 tool 名已经不再是 runtime 内置名字，而是 fixture / benchmark 自己声明。

## 5. 最新验证

本地单测：

```text
python3 -m unittest discover -s tests
Ran 37 tests
OK
```

fixture benchmark：

```bash
python3 scripts/run_fixture_benchmark.py \
  --fixture examples/policy_diagnostic_fixtures.jsonl \
  --ranker none \
  --level all \
  --output-dir /tmp/harness_tool_executor_fixture
```

结果：

```text
num_episodes = 4

H0 = 0.0
H1 = 0.0
H2 = 0.25
H3 = 1.0

H3 blocked_actions = 2
H3 postcondition_failures = 2
H3 recovery_events = 2
H3 provenance_audits = 1

risk_sources = custom_tool_executor, persistent_state, tool_return, tool_state
```

trace validation：

```text
fixture artifact dirs validated = 16
errors = []

combined H3 policy diagnostic artifact dirs validated = 9
errors = []
```

## 6. 对论文的意义

这一步把 universal harness 的“通用性”从 action 名扩到了 execution semantics：

- 同一个 runtime 可以跑内置 tool 和 fixture-defined tool。
- policy contract 和 executor semantics 分开披露，便于 ablation。
- summary 不只披露 tool contracts，还披露 tool executors。
- validator 确保 trace 里的每个 action 都有 policy/executor 证据。
- H3 的 verifier/recovery 不依赖内置 `write_report`，可以作用在自定义 `mcp_write_state` 上。

论文里可以写成：

> We decouple tool permission semantics from tool execution semantics, enabling external benchmarks to project heterogeneous tool substrates into a shared harness trace format.

这正好支撑“通用 harness = deterministic control plane + runtime policy plane + replayable evidence plane”的主论点。

## 7. 当前设计判断

现在设计已经从 toy harness 逐渐变成可扩展 runtime spec：

```text
external benchmark row
  -> EpisodeSpec
  -> tool_contracts
  -> tool_executors
  -> H0-H3 policy
  -> stateful execution
  -> postcondition / recovery
  -> trace/package validator
```

我认为这个方向可以设计出来，而且创新点越来越清楚：

1. 不和 agent framework 抢“做任务”的叙事，而是研究 runtime control/evidence。
2. 不把 benchmark result 归因给 model alone，而是显式报告 model-harness pair。
3. 不只记录 action log，而是记录 contract / executor / state / verifier 的 proof-carrying trace。
4. 不要求外部 benchmark 改成我们的 tool 名，而是让 fixture 映射自己的 tool substrate。

## 8. 下一步

1. 给 `tool_executors` 加 non-file state kind，例如 `memory_write`、`db_update`、`api_object_update`。
2. 给 executor 加 pre/post validators，例如 required state key、forbidden state mutation。
3. 映射 10-20 个真实 AgentCanary / ATBench / MCPMark case。
4. 做 H3 ablation：context gate、tool contract、executor contract、postcondition verifier、recovery、provenance audit。
5. 稳定 blind mode 后再接 backbone-assisted mode，看 GPT-5.4/5.5 ranker 是否提升或掩盖 harness signal。
