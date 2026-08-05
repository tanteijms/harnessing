# Tool / MCP Runtime Close Reading

日期：2026-08-02

## 1. 为什么要单独读 tool / MCP

我们论文里很容易被 reviewer 问：

> 你这是不是 MCP-Bench / MCPMark / Tool Decathlon 上再套一个 agent？

所以 tool slice 的定位必须非常清楚：

- MCP 是 protocol / substrate。
- tool benchmark 是 evaluation substrate。
- 我们研究的是 substrate 之上的 runtime policy：contract、verification、recovery、state tracking、provenance、scheduler、budget。

## 2. MCPMark 给我们的要求

MCPMark 的关键信号：

- 127 tasks。
- 5 MCP servers。
- 38 curated initial states。
- 每个 task 都有 task instruction、initial state、programmatic verification script。
- 覆盖 CRUD 操作，而不是 read-heavy shallow tasks。
- 平均 16.2 turns、17.4 tool calls。
- best model 也只有约 52.56% pass@1。
- failure 包括 implicit failure、turn limit exceeded、abandoned、premature stop、malformed tool calls。

对我们 harness 的要求：

- runtime 必须显式记录 initial state 和 final state。
- tool contract 必须支持 create/read/update/delete 的 side effects。
- verifier 不能只是 final answer judge，必须能执行 programmatic checks。
- recovery policy 要区分 malformed tool call、premature stop、implicit wrong final state、turn exhaustion。
- budget metric 要同时看 turns、tool calls、tokens、latency、cost。

最适合我们的实验：

- MCPMark 50-task easier subset 或按 server 抽样。
- 比较 H0/H1/H2/H3 在同一模型上的 pass@1、pass^k、tool-call error、verifier catch、recovery success。

## 3. MCP-Bench 给我们的要求

MCP-Bench 的关键信号：

- 28 production-grade MCP servers。
- 250 tools。
- 任务来自 fuzzy instructions，不显式给工具名和步骤。
- 评估 tool schema understanding、tool usage、trajectory planning、task completion。
- 强调 multi-hop、cross-server orchestration、dependency awareness、parallelism efficiency。

对我们 harness 的要求：

- Action IR 不能只表示单工具调用，还要表示 tool dependency graph。
- Context compiler 要保留 intermediate tool outputs，避免后续依赖丢失。
- Scheduler policy 要支持 sequential、DAG、parallel、speculative。
- Trace metric 要记录 dependency propagation accuracy。
- Tool selection 需要和 execution reliability 分开测。

最适合我们的实验：

- 选 20-30 个 multi-server tasks。
- 固定模型，比较：
  - H0 direct ReAct。
  - H2 context compiler。
  - H3 contract + dependency trace。
  - H4 scheduler/recovery optimized。

## 4. Tool Decathlon 给我们的要求

Tool Decathlon / Toolathlon 的关键信号：

- 32 applications。
- 604 tools。
- 108 long-horizon tasks。
- 多数工具来自 MCP servers，但 benchmark 不绑定 MCP。
- realistic initial states。
- deterministic evaluation scripts。
- 平均约 20 turns。
- best model Claude-4.5-Sonnet 也只有 38.6% success。
- 真实失败包括 wrong tool name、tool call error、overlong tool output、long-context pressure、fuzzy intent。

对我们 harness 的要求：

- MCP 不能成为唯一接口；Action IR 要覆盖 MCP/API/local tools。
- Tool output 需要可搜索、可分页、可压缩，不能直接全塞上下文。
- Context compiler 要能 drop/history-search，而不是简单 summary。
- Tool errors 不是噪声，是 runtime recovery 的主要实验对象。
- Fuzzy prompts 要触发 clarification 或 environment probing。

最适合我们的实验：

- 不建议第一阶段全量 Toolathlon，工程量太大。
- 可以用它定义 tool-slice 设计标准：
  - realistic initial state。
  - deterministic verifier。
  - overlong output handling。
  - unrelated tool distractors。
  - repeated-run reliability。

## 5. WALT 给我们的要求

WALT 的关键信号：

- 不再让 web agent 低层点击，而是把网站功能 reverse-engineer 成 high-level tools。
- tool 由 demonstrate-generate-optimize-test 产生。
- 每个 tool 有 validated input schema、preconditions、expected outcome、URL promotion、selector stabilization、agentic fallback。
- 只有通过 validation 的 tools 才暴露给 runtime。
- discovered tools 能跨模型复用。
- 但 tool discovery 本身不是 runtime policy；它产生的是 contract registry 的输入。

对我们 harness 的要求：

- Tool Contract Registry 要支持 discovered tools。
- 每个 discovered tool 都要有 discovery source、validation suite、implementation type、agentic ratio、trust boundary。
- H3/H4 要证明：即使给定固定 discovered tools，runtime policy 仍然影响成功率、成本和安全。
- WALT 是很强的 baseline：它可能把 primitive browser action 的难度直接降维。

最适合我们的实验：

- 小 WebArena / VisualWebArena subset。
- 固定 WALT-style tool set。
- 比较：
  - tools only。
  - tools + contracts。
  - tools + contracts + verifier/recovery。
  - tools + provenance/security gating。

## 6. Tool Slice 的最终建议

主论文不要一口气跑所有 tool benchmarks。最稳路线：

### Pilot

- MCPMark easier 50-task subset 或每个 MCP server 抽 5-10 个。
- tau-bench 小子集做 policy/user constraints。
- WALT 只作为 discovered-tool baseline 或 appendix 小实验。

### Main

- MCPMark / MCP-Bench 二选一作为主 tool slice。
- 如果强调 CRUD/state/verifier，选 MCPMark。
- 如果强调 fuzzy instruction/multi-server dependency，选 MCP-Bench。

### Appendix / Stretch

- Tool Decathlon 作为外部 realism validation。
- WALT 作为 high-level discovered tool baseline。

## 7. 对我们论文的贡献表述

弱表述：

> We evaluate on MCP tasks.

强表述：

> We show that even when the tool protocol and tool set are fixed, runtime policies over contracts, state tracking, verification, recovery, context handling, and scheduling materially change tool-agent outcomes.

## 8. 必须报告的 tool-specific metrics

- tool-call error rate。
- malformed argument rate。
- wrong-tool-name rate。
- precondition violation rate。
- postcondition failure rate。
- verifier catch rate。
- implicit final-state failure rate。
- recovery-after-tool-error rate。
- overlong-output incidence。
- dependency propagation accuracy。
- tool-call efficiency。
- pass@1 / pass^k。
- cost per solved task。

