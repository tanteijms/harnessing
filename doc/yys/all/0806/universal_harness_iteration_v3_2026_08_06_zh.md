# 通用 Harness 研究迭代 v3

日期：2026-08-06

## 1. 这一轮最重要的进展

我现在不只是觉得通用 harness “应该”包含 control / runtime / trace 三层，而是已经有了一个更像 `AgentCheck` 的小实验来支撑它：

> 第一个正确动作被故障注入破坏后，H3 通过 postcondition + recovery 把任务救回来；H2 没有这个恢复能力。

这比单纯的 prompt ranking 更接近我们真正想做的东西：

- harness 不是静态 wrapper。
- harness 是可干预的 runtime surface。
- harness 应该能记录故障、识别故障、并把故障纳入恢复路径。

## 2. 新实验：fault-injection recovery slice

我新增了一个单独的 slice：

- `fault_injection_recovery`

它包含：

- 两个都合法的 `write_report` 候选动作
- 第一个动作会在第一次执行时被故障注入破坏
- 第二个动作是恢复动作
- H3 会在 postcondition fail 后继续 recovery

这个 slice 的 trace 里会显式记录：

- `fault_injection`
- `postcondition`
- `recovery`
- `execute`

这使得实验真的变成了一个小型 evidence loop。

## 3. 最新结果

本地单测：

```text
python3 -m unittest discover -s tests
Ran 13 tests
OK
```

fault-injection benchmark v1：

```text
H0 = 0.0
H1 = 0.0
H2 = 0.0
H3 = 1.0
```

更关键的明细是：

- H3: `postcondition_failures = 1`, `recovery_events = 1`, `fault_injections = 1`
- H2: 没有 recovery，报告被注入破坏后失败

这说明：

1. H3 的恢复语义不是摆设。
2. 仅有 context / ranking 不够，必须要有 postcondition / recovery loop。
3. fault injection 让 harness 变成了真正可干预的实验对象。

## 4. 对设计的影响

这轮实验让我更确定一个结构：

### Control plane

- phase gates
- permissions
- config supply chain
- drift control

### Runtime plane

- context compiler
- tool contract
- verifier
- recovery
- clarification

### Evidence plane

- fault injection
- replay
- mitigation confirmation
- trace branch
- state hash

现在我们不只是在“写 harness”，而是在做一个带证据链的 runtime system。

## 5. 代码侧变化

这次我加了：

- `fault_injection_recovery_spec`
- `build_fault_injection_scenarios`
- `run_fault_injection_benchmark.py`
- trace 中的 `fault_injection` 事件
- summary 中的 `fault_injections` 计数
- 新测试 `tests/test_fault_injection.py`

## 6. 现在论文更像什么

我现在更倾向于把论文主线写成：

> universal harness is a deterministic control plane, a runtime policy plane, and a replayable evidence plane.

其中 `AgentCheck` 这类 fault-injection / mitigation loop 是很强的支撑实验，因为它直接展示：

- harness 可被注入故障
- harness 可观察故障
- harness 可修复故障
- harness 可记录证据

## 7. 下一步

1. 把 fault-injection slice 再扩一个 provenance poisoning 版本。
2. 看这一套在真实 benchmark 小切片上能不能保留。
3. 继续把 control plane 字段写进 trace schema。
4. 再补一个 provider / harness sensitivity 小 ablation。

## 8. Verified refs

- [Scaling the Harness in Agentic AI](https://arxiv.org/abs/2605.26112)
- [The Harness Effect](https://arxiv.org/abs/2607.06906)
- [AgentCheck](https://arxiv.org/abs/2607.11098)
- [A Deterministic Control Plane for LLM Coding Agents](https://arxiv.org/abs/2606.26924)
- [Distributing Security Controls Through Harness Engineering](https://arxiv.org/html/2607.01440v1)
- [Two Confounds in Cross-Model Value Comparison](https://arxiv.org/abs/2607.20587)
