# Harness / Runtime 设计 Brief

日期：2026-08-02

## 1. 我们到底在做什么

我们不是在做一个新的 agent framework，也不是在做 MCP wrapper、tool market 或 GUI 产品。

我们要做的是把 **harness / runtime** 这层从工程暗变量变成科研变量：

> 在固定模型、固定任务、固定环境、固定预算下，harness / runtime policy 会把 agent 成绩、成本、延迟和安全边界推到什么程度？

形式化表达：

```text
observed agent score = f(model, workflow, environment, harness, task distribution, budget)
```

论文的科学对象是 `harness`，不是模型本身，不是 workflow search，不是环境设计，也不是工具协议本身。

## 2. 为什么这题成立

### 2.1 近年的 ICLR 论文已经把 runtime 变成关键变量

我们已经整理到本地 corpus 的 148 篇 ICLR 2024-2026 agent/runtime/harness 相关论文里，最一致的信号是：

- context 不是 buffer，而是 policy。
- tool 不是 prompt 里的名字，而是 contract。
- verification 不是 final judge，而是 runtime action。
- recovery、clarification、scheduler、provenance、安全、control-flow 都是 runtime layer。

### 2.2 工业系统也在走同一方向

OpenHands、OpenDev、Sema Code、Claude Code 这类系统的复杂度主要不在模型，而在 runtime：

- permission。
- context compaction。
- tool discovery。
- sandbox。
- trace。
- recovery。
- subagent orchestration。

DeepSeek-V4 更进一步说明，模型供应商本身已经在 co-design runtime：

- DSML/XML-style tool-call schema。
- interleaved thinking。
- agent sandbox / DSec。
- trajectory logging 和 deterministic replay。
- code/search/white-collar harness。

### 2.3 MCP 只是 substrate，不是 harness

MCP-Bench、MCPMark、MCP Security Bench、MCPX KIT 都说明 MCP 很重要，但 MCP 只是 transport/protocol substrate。

真正的 harness 还要管：

- tool contract。
- precondition/postcondition。
- provenance。
- permission scope。
- isolation。
- monitor。
- unsafe-side-effect gate。
- recovery。

## 3. 我们的主张

### 主张 1

Harness choice 是 hidden variable。  
同一个模型，在不同 harness 下，success / cost / latency / policy violation 会明显不同。

### 主张 2

一个 harness policy 可以跨模型、跨任务、跨环境迁移。  
这意味着 harness 不是单点调参，而是一类可学习/可优化的 runtime policy。

### 主张 3

trace-driven optimization 可以在 frozen model 下改进 runtime，而不用改模型权重。

## 4. 核心设计

### H0-H4 ladder

- H0：Vanilla ReAct，append-only context，直接 tool call。
- H1：tool registry、parser、retry、final verifier。
- H2：context compiler、task state、summary/retrieval/fold。
- H3：tool contracts、verifier hooks、recovery、failure attribution、replay trace。
- H4：在 frozen model 下对 runtime knobs 做离散优化。

### Runtime knobs

- context policy。
- verification timing。
- recovery order。
- scheduler / speculation。
- clarification threshold。
- dynamics probe。
- provenance/security gating。
- monitor / control-flow policy。

### Trace schema

每个 episode 记录：

- task spec。
- model request/response。
- action intent。
- tool contract。
- observation。
- state delta。
- verifier result。
- recovery decision。
- clarification turn。
- dynamics probe。
- budget event。
- provenance/security event。
- termination reason。

## 5. 关键创新

### Harness Sensitivity

固定 model/task/environment/budget，只换 harness，测分数波动。

```text
Harness Sensitivity = max_score(H) - min_score(H)
```

### Harness Transfer

在 source model/source tasks 上调好的 harness，迁移到 held-out model/tasks/environment。

```text
Harness Transfer = target_gain / source_gain
```

### Policy-aware success

不只报 nominal success，还报：

- Completion Under Policy。
- policy violation rate。
- unsafe action block rate。
- monitor TPR/FPR。
- utility-security balance。

## 6. 最危险的 reviewer 质疑

### “这只是 framework”

回答：我们测的是 sensitivity、transfer、ablation、Pareto，不是 feature list。

### “这只是 OpenHands / Claude Code / Sema Code”

回答：它们是 product/runtime baseline。我们的工作是 controlled scientific study。

### “这只是 MCP”

回答：MCP 是 substrate。我们研究的是 substrate 之上的 harness policy。

### “这只是 context engineering”

回答：context 只是一个模块。我们还研究 contracts、verification、recovery、clarification、scheduler、安全和 provenance。

## 7. 实验路线

### 主线任务族

- SWE-bench Lite / Verified subset。
- WebArena-Lite / BrowserGym-WebArena。
- tau-bench / MCP-Bench / MCPMark subset。

### 小诊断切片

- Ambig-SWE：clarification。
- ASB / BrowserART / ST-WebAgentBench：provenance/security。
- MCPX KIT / MCP Security：tool-description poisoning / tool-return injection。
- WideSearch / InfoMosaic：source validation。

### 模型矩阵

- 强闭源模型。
- DeepSeek family。
- Qwen family。
- 小型 open model。

DeepSeek 要作为重点模型族，因为它已经在公开材料里把 runtime co-design 变成产品事实。

## 8. 当前判断

这个题能做，而且有 ICLR 竞争力，但要收敛成一句话：

> We isolate the harness variable, define replayable runtime traces, and optimize model-agnostic runtime policies under fixed budgets.

最强路线不是“更多工具”，而是：

1. 先把 runtime 变量抽出来。
2. 先做 fixed model / varied harness。
3. 再做 source-to-target transfer。
4. 最后补安全/provenance 小切片。

## 9. 当前成果文件

- `notes/current_direction_zh.md`
- `notes/progress_report_2026_08_02_zh.md`
- `notes/paper_proposal_v1_zh.md`
- `notes/iclr_harness_survey.md`
- `notes/close_prior_art.md`
- `notes/paper_briefs.md`
- `notes/experiment_matrix_v0.md`
- `notes/runtime_mvp_spec_v0.md`

后续下载如果慢，优先走 `http://127.0.0.1:7897` 代理。
