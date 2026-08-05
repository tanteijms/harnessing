# 通用 Harness 研究迭代 v2

日期：2026-08-06

## 1. 这一轮的更稳结论

我现在更愿意把这条线写成：

> universal harness = control plane + runtime policy plane + trace/evidence plane

而不是简单写成“又一个 agent framework”。最近一批论文把这个分层讲得更清楚了，而且它们很一致地指向三个问题：

1. harness 本身会塑造 token / cost / latency。
2. harness 可以作为故障注入、重放、干预和修复的对象。
3. harness 的治理和证据语义应该是确定性的、可审计的。

`A Survey on Agent System and Harness Design` 是一个很好的 taxonomy anchor，它把 harness 的职责自然串成：

- observation
- context
- control
- action
- state
- verification / governance

## 2. 这轮核实过的最新近邻

### 2.1 `Scaling the Harness in Agentic AI`

这篇的关键信号是：瓶颈已经从 model scaling 转向 system scaling。它把 harness 说成 foundation model 外围的第一类设计对象，重点是：

- auditable
- persistent
- modular
- verifiable

它还把 harness 的关键瓶颈收成三类：

- context governance
- trustworthy memory
- dynamic skill routing

这直接支持我们把 context、memory、skill routing 都放进 harness，而不是把它们当附属工程。

### 2.2 `The Harness Effect`

这篇把 token economics 直接摆到台前了。它明确说 harness 决定：

- 什么进 context
- 哪些 tools 可见
- 什么时候 retrieve
- 什么时候 retry
- 什么时候 delegate
- 什么时候 stop

这个结论很重要，因为它告诉我们：

> harness 不只是成功率变量，也是成本变量。

所以我们的实验不能只报 pass rate，还必须报 token / latency / orchestration cost。

### 2.3 `AgentCheck`

这篇和我们的方向非常贴。它做的是 `reproduce -> intervene -> mitigate`：

- 真实工具先跑一遍
- 记录 tool responses
- 再把 fault injector 打进去
- replay matching tool calls
- 等 agent 分叉后再放 live tools
- 观察 mitigation 是否真的让 failure 消失

它最有价值的地方不是“又一个 benchmark”，而是它把 harness 变成了一个 intervention surface。

这对我们意味着：

- trace 要支持故障注入
- replay 要支持缓存和 live 分叉
- mitigation 要能被反复确认
- postcondition / recovery 不应该只是日志字段，而应该是 workbench 的主循环

### 2.4 `A Deterministic Control Plane for LLM Coding Agents`

这篇把 coding harness 上面那层治理面说得很清楚：

- configuration supply chain
- permission boundaries
- phase state machine
- prompt/config drift

它的核心意思是：治理必须 deterministic，不能再交给更外层的 LLM 编排。

这个点对我们很有启发，但我不想把这个术语当成我们独占的命名。更稳的说法是：

> control plane 是 harness 之上的治理层，负责配置、权限、阶段和证据链。

### 2.5 `Distributing Security Controls Through Harness Engineering`

这篇说明 security controls 可以通过 harness 工程分发出去，而且还能保住效果。它的结论很直接：

- OS sandboxing
- skill scanning
- tool restriction

都可以被嵌进可分发 harness 里，并且通过 defence in depth 组合起来。

这意味着我们的安全线不能只是“拦截恶意动作”，而应该把安全控制做成 harness 可分发的 policy。

### 2.6 `Two Confounds in Cross-Model Value Comparison`

这篇虽然不是 agent harness 主论文，但它对我们很重要，因为它把两个 confound 摆明了：

- response determinism
- access harness

它的结论是，跨模型比较时，harness 会改变测量结果，系统 prompt / CLI harness / formatting 都可能改变 observed behavior。

这直接支持我们一直在说的那句话：

> harness 是 hidden variable，而且 measurement 本身也会被 harness 污染。

## 3. 对我们论文主线的直接影响

### 3.1 结构上

我们现在更适合写成三层：

1. Control plane
   - config supply chain
   - permissions
   - phase gates
   - audit / drift detection

2. Runtime policy plane
   - context compiler
   - tool contracts
   - verifier / monitor
   - recovery / clarification
   - scheduler / delegation

3. Trace / evidence plane
   - replay
   - fault injection
   - mitigation confirmation
   - branch / rollback
   - provenance / state hash

### 3.2 评价上

我们的指标也要更明确：

- success rate
- policy-aware success
- token cost
- latency
- recovery effectiveness
- replay fidelity
- transfer
- hidden-variable sensitivity

### 3.3 叙事上

现在最稳的 claim 不是“通用 harness 很有用”，而是：

> 固定 model / task / environment / budget 后，harness 作为 control/runtime/evidence layer 会显著改变结果，而且这个层可以被记录、干预、优化和迁移。

## 4. 当前开发状态

现在代码侧已经从纯 action ranking 往前推了一步：

- backbone prompt 里有 verification goal threading
- postcondition hint 已经进入 candidate ranking
- contract-aware ranking 已经跑出一次没有 postcondition failure 的结果
- 单测是 `11/11 OK`

最新 contract-aware backbone benchmark v3：

```text
H0 = 0.4
H1 = 0.6
H2 = 0.8
H3 = 0.8
postcondition_failures = 0
```

我的判断是：

- `postcondition_recovery` 的老短板已经被压下去了。
- 但小 benchmark 还不够稳定，H3 还没有在每次运行里稳定压过 H2。
- 所以下一步不能只继续加 prompt，而要把 control plane / replay / fault injection / mitigation loop 也做成体系。

## 5. 我现在更想做的实验

1. 给 harness 加一个更像 `AgentCheck` 的 fault-injection slice。
2. 把 control plane 字段显式写进 trace schema。
3. 接一个真实 benchmark 小子集，先从：
   - SWE-bench Lite
   - tau-bench
   - MCPMark / MCP-Bench subset
   里选一个最小可跑切片。
4. 对比不同 provider / access harness 的差异。
5. 看 contract-aware ranking 和 proof-carrying semantics 能不能保住 transfer。

## 6. 一句话收尾

我现在更倾向于把这条线写成：

> universal harness is a deterministic control plane, a runtime policy plane, and a replayable evidence plane.

这个版本比“通用 framework”更像论文，也更贴近现在真实的 harness frontier。
