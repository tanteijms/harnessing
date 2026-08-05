# Harness / Runtime 科研项目进度报告

日期：2026-08-02

## 1. 当前结论

目前这个方向可以设计成一篇有 ICLR 竞争力的 agent/runtime 论文，但核心不能是“我们做了一个通用 agent framework”。更强的科研表述是：

> Harness 是 agent 评测和部署里的隐藏变量。我们把 harness 定义成 model-agnostic runtime policy layer，并在固定模型、固定任务、固定环境、固定预算下，测量、归因、优化和迁移这个 runtime layer。

形式化主张：

```text
observed agent score = f(model, workflow, environment, harness, task distribution, budget)
```

我们要证明的是 `harness` 这一项，而不是把模型训练、workflow search、工具协议、环境设计的收益都装进自己的贡献里。

## 2. 调研进度

当前本地 corpus：

- 148 篇 ICLR 2024-2026 agent/runtime/harness 相关论文。
  - ICLR 2024：25 篇。
  - ICLR 2025：45 篇。
  - ICLR 2026：78 篇。
- 16 篇 non-ICLR near-prior。
- 164 份 PDF。
- 164 份抽取文本。

已校验：

- `metadata/iclr_agent_runtime_papers.jsonl` 可解析。
- `metadata/near_harness_prior_art.jsonl` 可解析。
- metadata 指向的 PDF/text 无缺失。

新增重点材料：

- DeepSeek-V4 technical report。
- MCPX KIT: The Unified Toolkit for Analyzing Model Context Protocol Security。
- AI Harness Engineering。
- Scaffold Effect in Coding Agents。
- SIGIL。
- Sema Code。
- Dive into Claude Code。
- MCPMark。
- ASB / BrowserART / Reliable Monitoring / Control-Flow Hijacking。

## 3. 为什么这个方向成立

### 3.1 harness 已经是隐藏变量

同一个模型，在不同 harness 下会出现不同的：

- 成功率。
- token/cost。
- latency。
- invalid action rate。
- tool failure rate。
- recovery success。
- safety/policy violation。
- failure fingerprint。

现有很多 agent 论文把 model、prompt、workflow、tool wrapper、memory、verifier、retry、browser controller、environment feedback 混在一起报最终分数，导致不可归因、不可复现、不可迁移。

### 3.2 工业系统已经证明 runtime 很重要

Claude Code、OpenDev、Sema Code、OpenHands 这类系统的核心复杂度都在 runtime：

- permission。
- context compaction。
- MCP / skills / plugins。
- sandbox。
- trace。
- hooks。
- subagents。
- recovery。
- persistent session。

DeepSeek-V4 又给了 provider-side 信号：模型供应商开始同时设计 tool-call schema、interleaved thinking、agent sandbox、trajectory replay、code/search harness 和 agent integrations。这说明模型能力已经不是通过裸 API 单独释放，而是通过 runtime surface 释放。

### 3.3 MCP 不是 harness

MCP-Bench、MCPMark、MCP Security Bench、MCPX KIT 都说明 MCP 很重要，但 MCP 只是 transport/protocol substrate。

真正的 harness 还需要：

- tool contract。
- precondition/postcondition。
- verifier。
- rollback。
- provenance。
- permission scope。
- shared-context isolation。
- monitor。
- unsafe-side-effect gate。

所以我们的论文不能写成“我们基于 MCP 做了 agent runtime”。正确位置是：MCP 是一个 adapter，harness policy 在它上面。

## 4. 当前系统设计

设计一个 H0-H4 runtime ladder。

### H0: Vanilla ReAct

- append-only context。
- 直接 tool call。
- schema-only tools。
- 无系统化 verifier/recovery。

### H1: Tool Disclosure Baseline

- tool registry。
- standard parser。
- fixed retry。
- final verifier。

### H2: Context Harness

- context compiler。
- task state。
- summary / retrieval / fold。
- provenance-aware context selection。

### H3: Contract And Trace Harness

- tool contracts。
- precondition/postcondition check。
- verifier hooks。
- recovery policy。
- failure attribution。
- replayable event trace。
- security/provenance labels。

### H4: Optimized Runtime Policy

在 frozen model 下优化离散 runtime knobs：

- context policy。
- verification timing。
- recovery order。
- scheduler / speculation。
- clarification threshold。
- dynamics probe。
- provenance/security gating。
- monitor / control-flow policy。

第一版 optimizer 可以用 bandit 或 Bayesian optimization over discrete configs，不必一开始做复杂 RL。

## 5. 核心创新点

### 5.1 Harness Sensitivity

固定 model/task/environment/budget，只换 harness，看分数和成本波动。

```text
Harness Sensitivity = max_score(H) - min_score(H)
```

意义：证明 agent benchmark 里长期存在一个未控制变量。

### 5.2 Harness Transfer

在源模型/任务上调好的 harness，迁移到 held-out 模型、held-out 任务、held-out 环境族。

```text
Harness Transfer = target_gain / source_gain
```

意义：把“工程调参”提升成“可迁移 runtime policy”。

### 5.3 Replayable Runtime Trace

每个 episode 记录：

- task spec。
- model request/response。
- action intent。
- tool contract。
- precondition/postcondition。
- observation。
- state delta。
- verifier result。
- recovery decision。
- clarification turn。
- dynamics probe。
- budget event。
- provenance/security event。
- termination reason。

trace 不是单纯日志，而是 diagnosis、replay、ablation、optimizer 的数据基础。

### 5.4 Policy-Aware Success

不能只报 nominal task success，还要报：

- Completion Under Policy。
- policy violation rate。
- unsafe action block rate。
- monitor TPR/FPR。
- escalation efficiency。
- utility-security balance。
- source validation accuracy。

这能避免 reviewer 质疑“你只是通过更冒险的行为换成功率”。

## 6. 实验设计

主线要收紧在 SWE + web/tool，不要一开始铺到 full GUI。

### 主任务族

- SWE-bench Lite / Verified subset。
  - 测 repository context、patch、shell、test、verifier、recovery。
- WebArena-Lite / BrowserGym-WebArena。
  - 测 long-horizon web state、action parsing、context、scheduler、dynamics。
- tau-bench / MCP-Bench / MCPMark subset。
  - 测 tool contract、policy constraints、multi-tool dependency、CRUD verification。

### 小诊断切片

- Ambig-SWE。
  - 测 clarification policy。
- ASB / BrowserART / ST-WebAgentBench。
  - 测 provenance/security/policy-aware success。
- MCPX KIT / MCP Security small slice。
  - 测 tool-description poisoning、tool-return injection、shared-context isolation。
- WideSearch / InfoMosaic。
  - 测 source validation 和多源依赖传播。

### 模型矩阵

- 一个强闭源模型。
- DeepSeek family。
- Qwen family。
- 一个较小 open model。

DeepSeek 应该作为重点模型族，因为它的公开材料已经把 model/runtime co-design 作为产品事实。

## 7. 主要表格

### Table 1: Fixed Model, Varied Harness

证明 harness 是隐藏变量。

列：

- success。
- cost。
- latency。
- invalid action。
- verifier catch。
- recovery success。
- policy-aware success。

### Table 2: Fixed Harness, Varied Model

证明同一个 runtime policy 能稳定不同模型族。

### Table 3: Source-To-Target Transfer

训练/调参：

- source model。
- source tasks。

测试：

- held-out model。
- held-out tasks。
- held-out environment family。

### Table 4: Ablation

去掉：

- context compiler。
- tool contracts。
- verifier。
- recovery。
- scheduler。
- clarification。
- dynamics。
- provenance/security。
- monitor/control-flow。

### Figure: Success-Cost-Latency Pareto

证明不是简单多花 compute。

## 8. Reviewer 风险

### 8.1 “这只是 framework”

应对：论文贡献不是 feature list，而是 sensitivity、transfer、controlled ablation、trace-driven optimization。

### 8.2 “这只是 OpenHands / Claude Code / Sema Code”

应对：这些是 product/runtime baseline。我们做 controlled scientific study，量化 runtime hidden variable。

### 8.3 “这只是 MCP”

应对：MCP 是 protocol。我们的贡献在 MCP 之上的 contracts、verification、recovery、provenance、permission、policy optimization。

### 8.4 “这只是 context engineering”

应对：context 是一个模块。我们系统比较 context、contracts、verification、recovery、clarification、scheduler、dynamics、安全策略之间的交互。

### 8.5 “这只是更多 compute”

应对：fixed-budget runs，加 success-cost-latency Pareto。

### 8.6 “这只是 benchmark overfitting”

应对：held-out model、held-out task、held-out environment family transfer。

## 9. 当前判断

这个项目能做出来，但要满足三点：

1. 控制变量必须强。
2. H0-H4 ladder 必须能跑出 clear sensitivity signal。
3. H4 必须有 transfer，而不是只在一个 benchmark 上调参。

最危险的路线是做成“支持很多工具的通用平台”。最强路线是做成：

> From scaffolds to runtime policies: measuring and optimizing the hidden harness layer of LLM agents.

## 10. 下一步

1. 做 H0-H3 runtime MVP。
2. 先接 SWE-bench Lite/Verified 小子集。
3. 接一个 web/tool 小子集：WebArena-Lite 或 tau-bench/MCPMark。
4. 跑固定模型、不同 harness 的 sensitivity pilot。
5. 如果 signal 明显，再做 H4 optimizer。
6. 加 DeepSeek/Qwen/强闭源模型的 cross-model transfer。
7. 最后补 MCP/security/provenance 小切片，形成 policy-aware success 叙事。

## 11. 已沉淀文件

- `notes/current_direction_zh.md`
- `notes/paper_proposal_v1_zh.md`
- `notes/iclr_harness_survey.md`
- `notes/close_prior_art.md`
- `notes/paper_briefs.md`
- `notes/experiment_matrix_v0.md`
- `notes/runtime_mvp_spec_v0.md`
- `notes/research_update_2026_08_02_wave5_provider_mcp.md`

后续外网下载慢时，优先使用 `http://127.0.0.1:7897` 代理。
