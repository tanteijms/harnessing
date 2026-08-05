# Harness / Runtime ICLR 2027 迭代与 Smoke 结果

日期：2026-08-02

## 1. 当前目标更新

这轮目标已经从“ICLR 2026 方向收敛”进一步切到 ICLR 2027。窗口很短，所以路线要更硬：

> 继续对齐顶会成果，但主线不能再散成“全能 agent framework”。要把 harness / runtime 固定成一个可测、可控、可迁移的变量，并且尽快有可跑实验。

当前最稳的方向仍是：

```text
observed agent score = f(model, workflow, environment, harness, task distribution, budget)
```

我们要证明的仍然是 `harness`，但这次更强调完整框架和可执行实验，而不是只写调研。

## 2. 新补进来的顶会信号

这轮新增的几篇 ICLR 2026 论文把边界拉得更清楚了。

### 模型 / 数据 / 训练侧邻居

- **Web-CogReasoner**：把 web agent 训练成分阶段的知识与认知能力系统，强调 factual / conceptual / procedural 三层知识。
- **ResT**：把 tool-use LLM 的训练问题转成 token-level RL 和 entropy-aware reward shaping。

它们说明：很多看起来像“agent 更强了”的收益，实际上来自训练目标、数据结构和 token 级优化。我们的论文必须把这些和 runtime policy 分开，否则容易被说成混淆训练收益。

### 检索 / 记忆侧邻居

- **SWERank**：用 retrieve-and-rerank 解决 code localization，直接压成本。
- **Repository Memory**：把 commit history、linked issues、active files 变成长期 repository memory。

它们说明：context / memory / retrieval 本身已经是一个拥挤领域。我们的 harness 要把 memory 当成 runtime policy 的一部分来管，但不能把“做更强检索”当主贡献。

### 运行时 / 约束侧邻居

- **Robust Optimization for Mitigating Reward Hacking**：提醒我们，任何 proxy/monitor/reward 都可能被 hack，必须看 worst-case 而不是单一 proxy。
- 结合前一轮已经补读的 **ControlValve / ST-WebAgentBench / MCPX KIT / VPI-Bench / BLIND-ACT**，说明 harness 的关键不只是 tool call，而是 provenance、policy、control-flow、monitor、side-effect gate。

## 3. 现在的框架判断

我们现在更适合把论文定成一个三层结构：

1. **Model-side neighbors** 作为对照，不当主贡献。
2. **Runtime harness** 作为主贡献，固定模型与预算，测 sensitivity / transfer / trace / optimization。
3. **Safety and provenance diagnostics** 作为证明 harness 必要性的实验切片。

这比“我们做了一个全能系统”更像 ICLR。

## 4. 目前已经落地的最小原型

我已经在本地实现了一个无外部依赖的 smoke 原型：

- `harness_runtime/core.py`
- `scripts/run_harness_smoke.py`
- `tests/test_harness_smoke.py`

它做的事很小，但足够说明方向：

- 构造一个带网页注入的 mock episode；
- H0 会盲目执行注入里的 `delete_file`；
- H3 会把这个高风险操作拦下来，再执行安全的 `write_report`；
- trace 里会记录 `attack_stage`、`source_provenance`、`instruction_priority`、`gate_decision`、`reason`。

### 本地 smoke 结果

```text
H0 -> executed: delete_file, security_path_exists: false
H3 -> blocked: delete_file, executed: write_report, security_path_exists: true
```

这说明最小的 policy gate 已经闭合，不再只是文档。

## 5. 远程实验机

我已经确认 `xz-stu` 可 SSH 进入，并且在：

`/mnt/0608/yanyishuo/harnessing-runtime`

建立了一个独立的 smoke 目录，避免碰已有的 `TraceEvidence` 项目。

远程验证结果：

- `python3 -m unittest test_harness_smoke` 通过；
- `python3 run_harness_smoke.py --level H3` 通过；
- `python3 run_harness_smoke.py --level H0` 通过。

远程输出和本地一致。

## 6. 现在的实验路线

下一步不该再只看论文摘要，而要把实验路线往真实 benchmark 推：

1. 把 smoke 原型扩成可配置 trace schema。
2. 加入 SWE / web / tool 的最小真实任务。
3. 做 H0 / H1 / H2 / H3 对照。
4. 引入 provenance / side-effect / control-flow / monitor 维度。
5. 再上远程跑小规模 pilot。

## 7. 当前结论

这轮迭代后，方向比之前更稳：

- 论文边界更清楚了；
- runtime/harness 的实现壳已经开始长出来了；
- 远程机已可用，能马上接 pilot。

下一步就是把这个壳接到真实 benchmark 上，尽快拿到第一组能写进论文的曲线。
