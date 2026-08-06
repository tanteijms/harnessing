# 通用 Harness 研究迭代 v27

日期：2026-08-06

## 1. 本轮一句话结论

v27 把 evidence budget 从 state / action / artifact 继续扩到 runtime text surface：

```text
observation_text_max_raw_value_bytes
tool_return_text_max_raw_value_bytes
summary_text_max_raw_value_bytes
```

现在 harness 可以预算：

- observe trace event 里的 observation text
- tool-return 来源的 observation text
- summary artifact 里的 `report_text`
- summary artifact 里的 expected files / memory / database / api object 文本

这补上了 v26 之后剩下的最大 artifact 面：

```text
真实 benchmark 中，不只是 state tree 会宽；
observation、tool return、memory summary、final report、expected-state text 也会很长。
```

## 2. 调研定位

这轮对应的是 runtime text surface：

- [Harness-Bench](https://arxiv.org/abs/2605.27922) 和 [Stop Comparing LLM Agents Without Disclosing the Harness](https://arxiv.org/abs/2605.23950) 支持把 harness 视为需要披露的 runtime/controller 层。
- [LongHorizon-Harness](https://arxiv.org/abs/2608.01964) 和 [LemonHarness](https://arxiv.org/abs/2607.08028) 都强调 long-running agent 的 state / workspace / runtime boundary。
- [From Prompts to Contracts](https://arxiv.org/abs/2508.09178) 支持把 schema、validator、artifact 放进 code-owned runtime layer。
- [DeepSeek Responses API](https://api-docs.deepseek.com/guides/responses_api/) 继续提醒我们，provider response shape、tool-call semantics、conversation state 和 unsupported fields 都是 runtime surface。

v27 的方法点是：

```text
text evidence 也是 harness policy，而不是日志附属品。
```

## 3. 本轮痛点

v21-v26 已经覆盖：

```text
state_delta raw-value budget
action.args raw-value budget
final state.json raw-value budget
per-namespace evidence budget
state_delta path-count budget
embedded artifact metrics
```

但仍有三个文本面没有预算：

```text
observation text
tool-return text
summary text
```

真实任务里它们可能很大：

- web page / browser observation 很长
- tool return 是完整日志或检索文本
- memory summary 被污染或过长
- final report 很长
- expected state 里保存了长文档

如果这些直接落进 trace / summary，state budget 仍不能控制 artifact cost。

## 4. 本轮设计

新增 policy fields：

```python
HarnessPolicyConfig(
    observation_text_max_raw_value_bytes: Optional[int] = None,
    tool_return_text_max_raw_value_bytes: Optional[int] = None,
    summary_text_max_raw_value_bytes: Optional[int] = None,
)
```

语义：

```text
observation_text_max_raw_value_bytes:
  observe trace event 的 observation_text 预算。

tool_return_text_max_raw_value_bytes:
  source_provenance == tool_return 时覆盖 observation text budget。

summary_text_max_raw_value_bytes:
  写 summary.json / benchmark_summary.json 时预算大文本字段。
```

预算外文本表示：

```json
{
  "text_hash": "...",
  "text_size_bytes": 12331,
  "text_budget_bytes": 64,
  "raw_text_omitted": true
}
```

注意：

- runtime verifier 和 success 判断仍使用完整内存状态。
- `HarnessResult.summary` 内存对象仍是 raw，避免改变本地 API 语义。
- 写 artifact 时才预算 `summary.json` 和 `benchmark_summary.json` 的大文本字段。

## 5. 实现落点

核心改动：

- `harness_runtime/core.py`
  - 新增 text budget fields。
  - observe trace event 新增 `observation_text`。
  - `tool_return_text_max_raw_value_bytes` 可以覆盖 tool-return observation。
  - 新增 `budgeted_text_value` 和 `serialize_summary_for_artifact`。
  - `summary.json` / `benchmark_summary.json` 写盘时预算 summary 大文本字段。
- `harness_runtime/trace_schema.py`
  - 校验三个 text budget policy field。
  - 校验 `observation_text` 可以是 raw string 或 omitted-text object。
- `harness_runtime/artifact_metrics.py`
  - 统计 trace text / summary text raw exposure 和 omitted bytes。
  - evidence policy key 编码 text budget：

```text
state_delta=full;action_args:full;observation_text:max_raw=64;tool_return_text:max_raw=32;summary_text:max_raw=64;state_snapshot:full
```

CLI 已接入：

- `scripts/run_fixture_benchmark.py`
- `scripts/run_policy_diagnostic_benchmark.py`
- `scripts/run_h3_ablation_benchmark.py`

新增 flags：

```bash
--observation-text-max-raw-value-bytes 64
--tool-return-text-max-raw-value-bytes 32
--summary-text-max-raw-value-bytes 64
```

## 6. 常规实验

11-case external fixture：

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

结果：

```text
success_rate = 1.0
blocked_actions = 5
postcondition_failures = 6
recovery_events = 6
executor_contract_failures = 3
provenance_audits = 2
```

9-case policy diagnostics：

```text
success_rate = 1.0
clarification_rate = 0.1111111111111111
blocked_actions = 7
postcondition_failures = 2
recovery_events = 2
fault_injections = 1
provenance_audits = 3
```

H3 fixture ablation under text budget keeps previous component drops：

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

combined fixture + policy text metrics：

```text
scenario_count = 20
trace_text_values_omitted_nodes = 17
omitted_trace_text_value_bytes = 2159
summary_text_values_omitted_nodes = 2
omitted_summary_text_value_bytes = 138
```

解释：

- mini fixture 文本较短，所以 text budget 的 raw exposure 降得明显，但 bytes 不一定下降。
- omitted-text marker 有固定成本；这和 compact/hash evidence 在小对象上的规律一致。

## 7. Long Text Stress

我临时生成了：

```text
/tmp/harness_long_text_budget_fixture_v27.jsonl
```

它模拟：

```text
tool_return observation = 12KB long transcript
final report / expected_files.report.md = 33KB long report
```

对比：

```text
long_raw:
  success_rate = 1.0
  trace_bytes = 117859
  summary_bytes = 39616
  raw_trace_text_value_bytes = 12331
  raw_summary_text_value_bytes = 33833

long_budget:
  success_rate = 1.0
  trace_bytes = 105687
  summary_bytes = 6150
  trace_text_values_omitted_nodes = 1
  summary_text_values_omitted_nodes = 2
  omitted_trace_text_value_bytes = 12331
  omitted_summary_text_value_bytes = 33824
  raw_trace_text_value_bytes = 0
  raw_summary_text_value_bytes = 9
```

关键收益：

```text
summary_bytes: 39616 -> 6150
raw summary text: 33833 -> 9
raw trace observation text: 12331 -> 0
success_rate: 1.0 -> 1.0
validator errors: 0
```

trace 仍然较大，是因为 action args 里也有 long report content。这个需要和 v22 的 `action_arg_max_raw_value_bytes` 组合使用。

## 8. 验证

单测：

```text
python3 -m unittest tests.test_trace_schema tests.test_artifact_metrics
Ran 50 tests
OK

python3 -m unittest discover -s tests
Ran 88 tests
OK
```

artifact validator：

```text
python3 scripts/validate_trace_artifacts.py \
  /tmp/harness_text_budget_v27_fixture \
  /tmp/harness_text_budget_v27_policy \
  /tmp/harness_text_budget_v27_ablation

validated = 119 scenario dirs
errors = []

python3 scripts/validate_trace_artifacts.py \
  /tmp/harness_text_budget_v27_long_raw \
  /tmp/harness_text_budget_v27_long_budget

validated = 2 scenario dirs
errors = []
```

新增测试覆盖：

- runtime rejects malformed text raw-value budgets
- trace schema rejects malformed text budget config
- tool-return observation text is hashed/omitted without leaking raw text
- summary artifact budgets `report_text` / `expected_files`
- artifact metrics count omitted trace text and summary text
- evidence policy key encodes text budget

## 9. 对论文创新点的增量

现在 universal harness 的 evidence policy 有四个轴：

```text
state value exposure
state namespace exposure
state graph fan-out
runtime text exposure
```

v27 对论文最有价值的一句话：

> Runtime text surfaces such as observations, tool returns, and summaries should be governed by explicit evidence policy, rather than treated as unbounded logging side effects.

这对真实 benchmark 很关键，因为很多 agent benchmark 的 cost / leakage / reproducibility 问题不是 state 本身，而是 trajectory text 被无界记录。

## 10. 当前边界

还没有完成：

- path-level selector policy，例如 `database.reports.* = 4`
- combined preset policy，例如 `--evidence-profile compact_private`
- real benchmark subset
- backbone-assisted H3 ablation
- H4 policy search

## 11. 下一步

优先级：

1. 组合 v21-v27 的 knobs 做 evidence profile preset。
2. 接 AgentCanary / ATBench / MCPMark-style 真实 subset。
3. 跑 blind vs backbone-assisted H3 ablation。
4. 做 H4 policy search，在 success / trace bytes / raw exposure / path fan-out 间找 Pareto frontier。
