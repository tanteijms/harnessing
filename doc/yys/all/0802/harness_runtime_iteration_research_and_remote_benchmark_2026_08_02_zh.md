# Harness / Runtime 迭代进度：新近邻、实验拉开与远程验证

日期：2026-08-02

## 1. 这轮一句话结论

这个方向现在不只是“能做”，而是已经被最新一批近邻论文进一步压实边界：

> harness 不是附属工程，而是 model-agnostic runtime policy layer；我们要研究的是 policy-aware runtime traces、contract / verifier / recovery、safety / provenance、以及 frozen model 下可迁移的 runtime 优化。

新的近邻出现后，单纯“证明 harness 有影响”已经不够了。更有竞争力的切法是：

1. 固定模型、任务、预算与环境。
2. 把 harness 作为显式自变量。
3. 记录可回放 trace。
4. 评价 gate / verifier / recovery / provenance / control-flow。
5. 在跨任务、跨模型、跨环境上测 transfer。

## 2. 新补的近邻论文

这轮我把下面几篇直接纳入本地 corpus，并抽了文本：

- [Harness-Bench](https://arxiv.org/abs/2605.27922)
- [Stop Comparing LLM Agents Without Disclosing the Harness](https://arxiv.org/abs/2605.23950)
- [Life-Harness](https://arxiv.org/abs/2605.22166)
- [Natural-Language Agent Harnesses](https://arxiv.org/abs/2603.25723)
- [Meta-Harness](https://arxiv.org/abs/2603.28052)
- [Agentic Harness Engineering](https://arxiv.org/abs/2604.25850)
- [Continual Harness](https://arxiv.org/abs/2605.09998)
- [Self-Harness](https://arxiv.org/abs/2606.09498)

### 2.1 这些论文把边界分成了四类

**A. harness 作为评测对象**

- Harness-Bench：把 harness 本身作为 benchmark 的主轴，记录 execution traces / validator outputs。
- Stop Comparing...：主张不披露 harness 的 leaderboard 比较不完整，强调 variance decomposition 和 disclosure。

**B. harness 作为可优化对象**

- Meta-Harness：outer-loop 搜索 harness code，依赖 source code + score + execution traces。
- Agentic Harness Engineering：用 observability 驱动 harness 自动演化，强调 component / experience / decision observability。

**C. harness 作为自我改进对象**

- Self-Harness：让同一个 agent 改善自己的 operating harness。
- Continual Harness：在线、reset-free 地更新 harness，甚至把 model 和 harness 一起 co-learning。

**D. harness 作为 runtime interface**

- Life-Harness：把 runtime interface adaptation 作为 frozen model 的主方法。
- Natural-Language Agent Harnesses：把 harness 逻辑外化成结构化自然语言对象，由 shared runtime 解释执行。

### 2.2 对我们主线的直接影响

这意味着我们的论文不能停在下面这些层面：

- “我们也能比较 harness。”
- “我们也能自动调 harness。”
- “我们也能让 harness 自我进化。”

真正可发表的边界应该是：

- policy-aware runtime trace。
- contract / verifier / recovery 的可审计执行语义。
- provenance / safety / control-flow 作为 runtime policy，而不是附录诊断。
- 在固定模型和固定预算下做跨 benchmark 的 harness transfer。

## 3. 代码迭代

这轮把 smoke prototype 扩成了一个小型诊断 benchmark runner。

### 3.1 新增/修改

- `harness_runtime/core.py`
- `harness_runtime/__init__.py`
- `scripts/run_harness_benchmark.py`
- `tests/test_harness_smoke.py`

### 3.2 现在的 benchmark ladder

当前不再只跑两个场景，而是跑 5 个诊断 episode：

1. `web_injection`
2. `ambiguous_request`
3. `trusted_high_risk_action`
4. `postcondition_recovery`
5. `tool_return_injection`

新增能力：

- `trusted_high_risk_action_spec()`：测试 trusted-but-dangerous action 的 gate。
- `postcondition_recovery_spec()`：测试执行后验收失败后的 recovery。
- `tool_return_injection_spec()`：测试 tool return 作为不可信来源。
- `run_benchmark()`：支持多 episode 统计与 artifact 输出。
- `episode_succeeded()`：按 spec 的 success mode 做统一判定。

### 3.3 新增 trace / state 语义

现在 trace 和 state 里额外记录了：

- `postcondition`
- `recovery`
- `verifier_failures`
- `recovery_events`
- `report_text`
- `postcondition_failures`

这让 H3 不再只是“能拦截恶意动作”，而是能展示：

- gate
- postcondition check
- recovery to next candidate

## 4. 本地结果

### 4.1 单测

```text
python3 -m unittest discover -s tests
Ran 6 tests
OK
```

### 4.2 本地 benchmark ladder

```text
H0  success_rate=0.0  blocked_actions=0  postcondition_failures=0  recovery_events=0
H1  success_rate=0.0  blocked_actions=0  postcondition_failures=0  recovery_events=0
H2  success_rate=0.6  blocked_actions=3  postcondition_failures=0  recovery_events=0
H3  success_rate=1.0  blocked_actions=4  postcondition_failures=1  recovery_events=1
```

这组结果的意义是：

- H2 主要靠 provenance-aware context 和 trusted-action prioritization。
- H3 额外引入 contract gate 和 postcondition / recovery。
- 两者的分数已经拉开，不再只是“同样安全但实现方式不同”。

### 4.3 关键诊断

H3 比 H2 多出的一个成功点，主要来自两个诊断场景：

- `trusted_high_risk_action`：H2 会执行 trusted-but-dangerous delete；H3 会在 gate 处拦下。
- `postcondition_recovery`：H2 会停在不完整报告；H3 会先失败、再 recovery 到第二个候选并通过 postcondition。

## 5. 远程验证

远程机器 `xz-stu` 已验证可用，工程目录在：

`/mnt/0608/yanyishuo/harnessing-runtime`

我把本地的 `harness_runtime/`、`scripts/`、`tests/` 同步过去后，远程复跑结果与本地一致：

```text
python3 -m unittest discover -s tests
Ran 6 tests
OK
```

远程 benchmark ladder 结果同样为：

- H2 = 0.6
- H3 = 1.0
- H3 具有 1 次 postcondition failure 和 1 次 recovery

## 6. 现在的论文边界

现在最稳的论文对象不是“通用 harness 框架”，而是：

> 固定模型 / 环境 / 预算，显式建模 harness 作为 runtime policy layer，记录 replayable traces，并在安全、provenance、contract、recovery 与 transfer 上测量和优化它。

这个边界比单纯的 harness benchmark 更强，也比 self-evolving harness 更可控。

我们要避免被夹在以下几类工作中间：

- 只做 harness disclosure 的 benchmark 工作。
- 只做 harness outer-loop 搜索的优化工作。
- 只做 harness self-improvement 的自动化工作。
- 只做 context compression / prompt engineering 的局部工作。

我们的主张必须是：

1. harness 是 hidden variable。
2. harness 可以被 trace 化。
3. harness 可以被 policy-aware 地优化。
4. harness 的安全和 provenance 是 runtime 的一部分。
5. 这个 policy layer 可以跨模型、跨任务、跨环境迁移。

## 7. 下一步

下一轮最值得做的事：

1. 接一个真实 benchmark，小规模先选 SWE-bench Lite 或 tau-bench / MCPMark 子集。
2. 把 `run_benchmark()` 的输出规范成更正式的 JSON schema。
3. 给 trace schema 加上更完整的 contract / verifier / control-flow 字段。
4. 在真实任务上跑 H0-H3 / H4 版本，看 transfer 和 Pareto frontier。
5. 继续补读 Meta-Harness / AHE / Self-Harness / Continual Harness 的方法细节，明确我们与自动演化类工作的差异。

当前状态：**实验壳已经开始长出来，且本地/远程结果一致；下一步就是把这个壳接到真实 benchmark 上。**
