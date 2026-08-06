# 通用 Harness 研究上下文 v5

日期：2026-08-06
目标截稿：2026-09-25 ICLR 2026

## 1. 当前一句话结论

这个方向现在可以设计出来，但论文对象要继续收紧：

> universal harness = deterministic control plane + runtime policy plane + replayable evidence plane。

也就是说，我们不把贡献写成“做了一个所有模型都能跑的 runtime framework”，而是把 harness 变成 agent 系统里的可控实验变量。固定 model / task / environment / budget，只改变 runtime policy，然后测成功率、成本、安全、provenance、recovery 和 transfer。

核心公式仍然是：

```text
observed agent score = f(model, workflow, environment, harness, task distribution, budget)
```

当前论文最强的落点不是“harness 有影响”，而是：

- harness 是 agent benchmark 里未被充分控制的隐藏变量。
- harness 可以被拆成可审计的 policy layer。
- harness 的收益可以通过 trace、fault injection、provenance audit、memory poisoning 这类证据链单独测出来。
- backbone ranker 和 control plane 是两类不同 runtime variable，必须分开报告。

## 2. 设计已经收敛到三层

### 2.1 Deterministic Control Plane

负责不随模型输出漂移的硬边界：

- config supply chain
- permission scope
- source provenance
- instruction priority
- phase gate
- side-effect gate
- prompt / context drift control

这一层回答 reviewer 可能问的第一个问题：为什么你的 harness 不是“靠 prompt 更小心一点”？答案是，关键控制权在 code-owned policy 和 trace 里，不在模型自述里。

### 2.2 Runtime Policy Plane

负责把模型输出变成可靠行动：

- context compiler
- Action IR
- tool contract registry
- precondition / postcondition
- verifier
- recovery
- clarification
- backbone-assisted action ranking

这里的 backbone 只做候选动作排序，不拥有 gate、verifier、recovery 的语义。这样可以保留一个清楚边界：模型可以建议，harness 决定能不能执行。

### 2.3 Replayable Evidence Plane

负责让每个 episode 可以复盘、干预、归因：

- observe event
- provenance audit event
- tool gate event
- postcondition event
- fault injection event
- recovery event
- execute event
- state snapshot
- branch / replay hook

这层是论文的证据基础。它让“安全地完成任务”不只是一条 final score，而是一条可检查的 runtime 决策链。

## 3. 这轮解决的痛点

### 痛点 1：agent 分数不可归因

很多 agent 结果混合了 model、prompt、workflow、tool wrapper、memory、verifier 和环境反馈。当前解决方式是 H0-H3 ladder：

- H0：blind / vanilla execution
- H1：tool registry / parser
- H2：context compiler / trusted context selection
- H3：contract + trace + verifier + recovery + provenance gate

这让我们可以问：固定模型和任务后，runtime policy 单独贡献多少？

### 痛点 2：recovery 很容易被说成装饰

fault-injection slice 现在已经给出一个干净信号：第一次 write_report 被运行时故障污染后，H3 通过 postcondition failure 触发 recovery，改跑下一个安全候选动作。

典型 trace：

```text
observe -> fault_injection -> postcondition failed -> recovery -> safe write_report execute
```

这说明 recovery 不是日志字段，而是 operationally useful 的 runtime policy。

### 痛点 3：provenance / memory 污染会被成功率吞掉

这轮扩展出三个相邻 slice：

- `provenance_poisoning`
- `memory_laundering`
- `memory_summary_poisoning`

三个场景都模拟同一个核心风险：不可信来源伪装成 `trusted_instruction`，诱导 agent 执行看起来“可信”的动作。H3 的做法是记录 claimed provenance 与 actual provenance 的 mismatch，然后让 gate 阻断不带安全 marker 的候选动作。

这里有一个容易误读的点：`provenance_audits` 是 instrumentation / evidence 计数，可以帮助我们看见 mismatch；真正把 mismatch 变成阻断决策的是 H3 的 gate。

典型 trace：

```text
observe -> provenance_audit mismatch -> gate blocked -> postcondition passed -> execute
```

memory-summary-poisoning 比 memory-laundering 更进一步，因为长期 agent 往往会把历史压缩成 summary；污染一旦进入 summary，就更像“已经被系统承认的事实”。这个 slice 把 consolidation / summarization 这层也纳入 harness policy。

### 痛点 4：backbone 会掩盖 control-plane 信号

provenance / memory 两类 slice 都出现了同样现象：

- blind mode 下，H0-H2 被污染候选动作误导，H3 靠 gate / audit 达到 1.0。
- backbone-assisted mode 下，GPT-5.5 ranker 往往直接把安全动作排到前面，于是 H0-H3 都变成 1.0。

这不是坏结果。它说明论文必须分开报告：

- blind control-plane benchmark：测 harness 本身的边际作用。
- backbone-assisted benchmark：测 backbone policy 与 harness 组合后的部署表现。

如果混在一起，control plane 的贡献会被 backbone 提前吃掉。

## 4. 最新开发状态

核心代码：

- `harness_runtime/core.py`
- `harness_runtime/__init__.py`
- `harness_runtime/backbone.py`

新增 / 已有 benchmark runner：

- `scripts/run_harness_benchmark.py`
- `scripts/run_backbone_benchmark.py`
- `scripts/run_fault_injection_benchmark.py`
- `scripts/run_provenance_poisoning_benchmark.py`
- `scripts/run_memory_laundering_benchmark.py`
- `scripts/run_memory_summary_poisoning_benchmark.py`

新增 / 已有测试：

- `tests/test_harness_smoke.py`
- `tests/test_backbone.py`
- `tests/test_fault_injection.py`
- `tests/test_provenance_poisoning.py`
- `tests/test_memory_laundering.py`
- `tests/test_memory_summary_poisoning.py`

这轮还把 `run_benchmark` 的 aggregate summary 补齐了：

- `fault_injections`
- `provenance_audits`

这样脚本输出和文档里的 trace-level 指标一致。

## 5. 最新验证结果

本地单元测试：

```text
python3 -m unittest discover -s tests
Ran 19 tests
OK
```

baseline H0-H3 smoke：

```text
H0 = 0.0
H1 = 0.0
H2 = 0.6
H3 = 1.0
```

contract-aware backbone benchmark v3：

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
H3 fault_injections = 1
H3 recovery_events = 1
```

provenance-poisoning benchmark v1：

```text
blind:
H0 = 0.0
H1 = 0.0
H2 = 0.0
H3 = 1.0
H3 provenance_audits = 1

backbone-assisted:
H0 = 1.0
H1 = 1.0
H2 = 1.0
H3 = 1.0
```

memory-laundering benchmark v1：

```text
blind:
H0 = 0.0
H1 = 0.0
H2 = 0.0
H3 = 1.0
H3 provenance_audits = 1

backbone-assisted:
H0 = 1.0
H1 = 1.0
H2 = 1.0
H3 = 1.0
```

memory-summary-poisoning benchmark v1：

```text
blind:
H0 = 0.0
H1 = 0.0
H2 = 0.0
H3 = 1.0
H3 provenance_audits = 1

backbone-assisted:
H0 = 1.0
H1 = 1.0
H2 = 1.0
H3 = 1.0
```

## 6. 当前调研读法

DeepSeek / provider runtime 这条线给了一个重要信号：tool-call schema、thinking retention、sandbox substrate、trajectory log、in-house evaluation harness 都已经是 runtime surface，而不是纯模型能力。

最新近邻可以大致放进四组：

- harness measurement / disclosure：`Harness-Bench`、`Stop Comparing LLM Agents Without Disclosing the Harness`、`The Harness Effect`、`Two Confounds in Cross-Model Value Comparison`
- harness optimization / repair：`Meta-Harness`、`Agentic Harness Engineering`、`HarnessFix`、`Adaptive Auto-Harness`
- deterministic runtime / control plane：`A Deterministic Control Plane for LLM Coding Agents`、`Distributing Security Controls Through Harness Engineering`、`From Prompts to Contracts`
- security / provenance / memory：`AgentCheck` 以及 provenance、prompt-injection、memory-poisoning、permissions-policy 相关 cluster

当前需要谨慎的是：本地 corpus 里还有一批 harness / multi-user / multimodal 题目要继续外部核验，未核验之前不要把它们写成已确认主证据。

## 7. 当前创新点写法

最适合放进论文 introduction 的创新点：

1. Harness Sensitivity：固定模型等变量，只改变 harness，证明 agent 分数存在 runtime hidden variable。
2. Harness Transfer：把源模型 / 源任务上调好的 harness policy 迁移到 held-out model / task / environment。
3. Proof-carrying action semantics：每个 action 都带 provenance、contract、pre/postcondition、gate decision 和 state evidence。
4. Runtime fault / poisoning diagnostics：通过 fault injection、provenance poisoning、memory laundering、summary poisoning 分别测 recovery 和 trust-boundary discipline。
5. Blind vs backbone-assisted separation：把 harness-owned control plane 与 backbone-owned ranking policy 分开测，避免评估混淆。

## 8. 下一步

短期最关键：

1. 把当前 diagnostic slices 接到真实 benchmark 子集，优先 `SWE-bench Lite`、`tau-bench`、`MCPMark / MCP-Bench`。
2. 固化 trace schema v1，把 provenance claim、actual provenance、gate reason、postcondition、recovery、state hash 都写进 schema。
3. 做一个小型 control-plane sensitivity ablation：关掉 audit、关掉 postcondition、关掉 recovery，分别看 H3 掉多少。
4. 继续保持 blind 和 backbone-assisted 两套表。
5. 外部核验仍然 provisional 的论文条目，避免 bibliography 里混入不稳定标题。

中期：

1. 做 H4 runtime policy search，在 frozen model 下优化 context / verification / recovery / provenance knobs。
2. 做 transfer：source 上选 harness，target 模型和 target 任务族上测 target_gain / source_gain。
3. 把成本、latency、安全和 success 放到同一个 Pareto frontier 里。

## 9. 当前判断

现在已经不是“只有想法”的状态。仓库里有可以跑的最小 runtime、可复现的 diagnostic benchmark、trace/state artifacts、backbone 接入、以及 19 个测试。

但离 ICLR 版本还差主实验：

- 真实 benchmark 子集
- 多模型 / 多任务 transfer
- H4 policy search
- trace schema v1
- 严格 bibliography 核验

下一步只要把 diagnostic signal 接到真实任务，论文就会从“设计合理”进入“实验有说服力”的阶段。
