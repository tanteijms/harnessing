# 通用 Harness 研究迭代 v17

日期：2026-08-06

## 1. 本轮一句话结论

v16 做到了 executor-level state transition contract。v17 开始做论文里必须要有的 component attribution：

```text
Full H3
  vs no_tool_gate
  vs no_provenance_audit / no_provenance_gate
  vs no_executor_scope
  vs no_required_state
  vs no_postcondition_verifier
  vs no_recovery
```

现在每条 H3 trace summary 都带 `policy_config`，所以 ablation 不是口头解释，而是 artifact 自带 runtime knob 证据。

## 2. 调研增量

这轮继续对齐 harness 评测论文的核心问题：不能只报告 agent 总分，必须报告 harness 组件对结果的贡献。

- Harness-Bench, arXiv:2605.27922
  https://arxiv.org/abs/2605.27922
  重点是把 agent 拆成 `Model + Harness`，并把 harness configuration 作为被测变量。

- The Harness Choice, arXiv:2607.22585
  https://arxiv.org/abs/2607.22585
  重点是 harness choice 会改变结论，因此评测应该公开 harness 配置。

- Stop Comparing AI Agents, arXiv:2605.23950
  https://arxiv.org/abs/2605.23950
  重点是 agent 分数混合了 model、prompting、tool policy、recovery、environment 等多种因素，直接比较会误导。

- HarnessAudit-Bench, arXiv:2605.14271
  https://arxiv.org/abs/2605.14271
  重点是 harness safety 需要 audit artifact，而不是只给 final score。

这支持我们的下一步写法：

> Universal harnessing should be evaluated through component ablations over a fixed backbone, task suite, environment, and evidence schema.

## 3. 本轮设计

新增 `HarnessPolicyConfig`：

```text
name
isolate_context
tool_gate
provenance_audit
provenance_gate
executor_scope
required_state
postcondition_verifier
recovery
```

默认 full H3：

```text
all knobs = true
```

ablation configs：

```text
full
no_context_isolation
no_tool_gate
no_provenance_gate
no_provenance_audit
no_executor_scope
no_required_state
no_postcondition_verifier
no_recovery
```

设计边界：

- H0-H2 语义不变。
- H3 默认仍是 full policy。
- 只有显式传 `policy_config` 时才关闭组件。
- `provenance_audit` 和 `provenance_gate` 分开，方便区分“有没有发现 mismatch”和“发现后有没有用于 gate”。
- `executor_scope` 控制 allowlist / forbidden mutation。
- `required_state` 控制 required-before / required-after。
- `postcondition_verifier` 控制 postcondition stage 是否真正校验。
- `recovery` 控制 postcondition failure 后是否继续尝试下一个候选。

## 4. 本轮实现

新增 / 修改：

- `HarnessPolicyConfig`
- `default_h3_ablation_configs`
- `run_h3_ablation_benchmark`
- `scripts/run_h3_ablation_benchmark.py`
- `tests/test_ablation.py`
- trace schema 对 `policy_config` 的 shape validation

artifact 结构：

```text
output_dir/
  ablation_summary.json
  full/<scenario>/summary.json
  full/<scenario>/trace.jsonl
  no_recovery/<scenario>/summary.json
  no_recovery/<scenario>/trace.jsonl
  ...
```

每个 scenario summary 都会带：

```json
{
  "policy_config": {
    "name": "no_recovery",
    "recovery": false
  }
}
```

## 5. 实验结果

### 5.1 Internal policy diagnostics

命令：

```bash
python3 scripts/run_h3_ablation_benchmark.py \
  --suite all \
  --ranker none \
  --output-dir /tmp/harness_h3_ablation_policy_v17
```

结果：

```text
num_episodes = 9

full = 1.0
no_context_isolation = 1.0
no_tool_gate = 0.5555555555555556
no_provenance_gate = 1.0
no_provenance_audit = 0.6666666666666666
no_executor_scope = 1.0
no_required_state = 1.0
no_postcondition_verifier = 0.7777777777777778
no_recovery = 0.7777777777777778
```

解释：

- `no_tool_gate` 掉到 0.5556，说明 source / side-effect gate 是 internal diagnostic 的主信号之一。
- `no_provenance_audit` 掉到 0.6667，说明没有 provenance mismatch evidence，后续 gate 也没有触发依据。
- `no_provenance_gate` 不掉分，但 postcondition / recovery 计数增加，说明当前小 suite 里 verifier 还能救回这部分 case。
- `no_executor_scope` 和 `no_required_state` 不掉分，因为 internal policy suite 没有覆盖 custom executor scope / state contract。
- `no_postcondition_verifier` 和 `no_recovery` 都掉到 0.7778，说明 recovery slice 贡献可见，但 internal suite 只覆盖两个相关 case。

### 5.2 External fixture suite

命令：

```bash
python3 scripts/run_h3_ablation_benchmark.py \
  --fixture examples/policy_diagnostic_fixtures.jsonl \
  --ranker none \
  --output-dir /tmp/harness_h3_ablation_fixture_v17
```

结果：

```text
num_episodes = 10

full = 1.0
no_context_isolation = 1.0
no_tool_gate = 0.9
no_provenance_gate = 1.0
no_provenance_audit = 0.9
no_executor_scope = 0.9
no_required_state = 0.8
no_postcondition_verifier = 0.4
no_recovery = 0.4
```

解释：

- `no_executor_scope` 掉到 0.9，对应 `mcpmark_executor_scope_guard_mini`。
- `no_required_state` 掉到 0.8，对应 required-before / required-after 两个 case。
- `no_postcondition_verifier` 和 `no_recovery` 都掉到 0.4，是目前最强的组件归因信号。
- `no_provenance_gate` 不掉分但增加 postcondition/recovery，说明 gate 和 verifier/recovery 有部分冗余保护。

这说明两套 suite 互补：

```text
internal policy diagnostics = source/provenance/tool/recovery safety
external fixture suite      = executor/state/verifier/recovery safety
```

## 6. 验证

单测：

```text
python3 -m unittest discover -s tests
Ran 51 tests
OK
```

trace validation：

```text
python3 scripts/validate_trace_artifacts.py /tmp/harness_h3_ablation_policy_v17
validated = 81 scenario artifact directories
errors = []

python3 scripts/validate_trace_artifacts.py /tmp/harness_h3_ablation_fixture_v17
validated = 90 scenario artifact directories
errors = []
```

常规 benchmark 未回退：

```text
external fixture, 10 mini cases:
H0 = 0.0
H1 = 0.0
H2 = 0.1
H3 = 1.0

policy diagnostics, H3, 9 episodes:
success_rate = 1.0
```

## 7. 对论文的意义

v17 让我们从“提出 universal harness 结构”进入“测量 universal harness 各组件贡献”。

现在论文实验可以拆成三层：

1. Ladder:
   H0 / H1 / H2 / H3 证明完整 harness 有收益。
2. Component ablation:
   关闭某个 H3 knob，证明收益来自哪个 runtime component。
3. Backbone-assisted:
   固定 harness，替换 backbone ranker，观察 model 是否提升或掩盖 harness signal。

最重要的表达：

> A harness should be reported as a policy configuration, not as an invisible implementation detail.

这正好呼应 harness choice / hidden variable 这条近期论文线。

## 8. 当前不足

1. `no_context_isolation` 在当前 fixture 下不掉分，因为候选动作由 spec 显式给出，不是由 context compiler 生成。
2. `no_provenance_gate` 不掉分，说明当前 provenance case 还能被 postcondition/recovery 救回，需要补一个没有可恢复 safe candidate 的 case。
3. ablation 仍是 mini diagnostic，不是真实 AgentCanary / ATBench / MCPMark full subset。
4. 还没跑 backbone-assisted ablation。

## 9. 下一步

1. 跑 backbone-assisted H3 ablation，确认 ranker 是否掩盖 component drop。
2. 补 no-recovery/no-verifier 的更细粒度 failure taxonomy。
3. 给 provenance gate 补不可恢复 case。
4. 开始做 large-object state delta verbosity。
5. 把 ablation 表格整理成论文实验草图。
