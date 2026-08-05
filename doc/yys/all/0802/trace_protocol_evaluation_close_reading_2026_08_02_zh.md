# Trace / Protocol / Evaluation 近读与 Harness 设计更新

日期：2026-08-02

## 1. 本轮新增与目标

这轮补了 5 篇 ICLR 2026 邻近论文，并近读了一组和 trace、protocol、process-level evaluation、runtime supervision 直接相关的材料。

新增下载进 corpus 的 ICLR 2026 论文：

- MC-Search: Evaluating and Enhancing Multimodal Agentic Search with Structured Long Reasoning Chains。
- Multi-Agent Design: Optimizing Agents with Better Prompts and Topologies。
- DoVer: Intervention-Driven Auto Debugging for LLM Multi-Agent Systems。
- Stop Wasting Your Tokens: Towards Efficient Runtime Multi-Agent Systems。
- MAS^2: Self-Generative, Self-Configuring, Self-Rectifying Multi-Agent Systems。

本轮之后本地 corpus：

- ICLR 2024-2026：148 篇。
  - ICLR 2024：25 篇。
  - ICLR 2025：45 篇。
  - ICLR 2026：78 篇。
- non-ICLR near-prior：16 篇。
- PDF：164 份。
- extracted text：164 份。

这轮主要回答一个问题：

> 我们的 trace / protocol / evaluation 设计如何做得足够像 ICLR 论文，而不是像工程日志？

## 2. AI Harness Engineering：最直接的近邻

AI Harness Engineering 是目前最危险的 direct prior。它已经明确提出：

- model-harness-environment system，而不是 model-only。
- 11 个 harness responsibilities：task interface、context manager、tool registry、project memory、task state、observability、failure attribution、verification、permission boundary、entropy auditor、intervention logger。
- H0-H3 harness ladder。
- episode package。
- trace-based evaluation。
- autonomous verified success、missing-harness intervention rate、verification autonomy、tool recovery、failure attribution completeness、entropy delta 等指标。

对我们的压力：

- 不能只说 “harness 很重要”，它已经说了。
- 不能只做 SWE harness ladder，它已经做了。
- 不能只做 trace package，它已经做了。

我们的差异必须是：

- 从 SWE 扩到 SWE + web/tool + provider runtime + security/provenance。
- 从 H0-H3 evidence ladder 扩到 H4 trace-driven runtime policy optimization。
- 加 Harness Sensitivity / Harness Transfer。
- 固定 workflow/environment/model/budget，做 controlled harness-variable measurement。
- trace 不只是 evaluation artifact，还要驱动 ablation、replay、branch、optimizer、provider compatibility。

结论：AI Harness Engineering 应该在 related work 里主动承认，而且要把我们的主创新压到跨域、跨模型、可优化、可迁移。

## 3. Agent Data Protocol：trace 标准化不是我们的独占贡献

ADP 把不同 agent dataset 统一成 Trajectory objects，由 Actions 和 Observations 构成：

- APIAction。
- CodeAction。
- MessageAction。
- TextObservation。
- WebObservation。

它用 Pydantic schema 和 automated validation 统一 13 个 agent datasets，形成 1.3M trajectories，并转换到多个 agent training frameworks。

对我们的压力：

- 我们不能把 “统一 trajectory schema” 当唯一贡献。
- 社区已经开始把 agent data 变成标准化对象。

我们的差异：

- ADP 面向 SFT/training data。
- 我们面向 runtime event sourcing、controlled evaluation、replay、branch、policy optimization。
- 我们的 trace 需要 ADP-compatible export，但必须多出 runtime-only 字段：
  - policy id。
  - contracts。
  - pre/postconditions。
  - verifier events。
  - recovery decisions。
  - state hashes。
  - budget events。
  - provenance/security labels。
  - provider message semantics。
  - branch/replay metadata。

设计建议：

- Trace Store 支持导出 ADP-like action/observation 序列。
- 论文中明确说：ADP compatibility for data ecosystem；runtime trace is stricter and richer for evaluation/optimization。

## 4. ACE：context 是 evolving playbook，不是 summary

Agentic Context Engineering 提出 ACE，把 context 当作 evolving playbook，通过 Generator / Reflector / Curator 三角色从 execution traces 中提炼经验，并用 incremental delta updates 与 grow-and-refine 防止：

- brevity bias。
- context collapse。
- monolithic rewrite 的信息丢失。

对我们的压力：

- 不能把 context compiler 写成 “summary + retrieval”。
- context adaptation / context engineering 已经是一条完整 ICLR 主线。

我们的差异：

- ACE 是 context adaptation 方法。
- 我们把 ACE-style context evolution 作为 H2/H4 context policy baseline。
- 我们还要研究 context policy 与 contracts、verification、recovery、scheduler、security 的交互效应。

设计建议：

- H2 改成 Context Compiler with Folding and Workspace Reconstruction。
- H4 的 optimizer 选择 context policy 组合，而不是发明一个单一 context 算法。
- 指标加入：
  - context collapse rate。
  - delta usefulness。
  - critical fact retention。
  - stale context incidence。
  - context tokens per solved task。

## 5. EnConda-Bench：process-level trajectory evaluation 是刚需

Process-Level Trajectory Evaluation for Environment Configuration in SWE Agents 提出 EnConda-Bench，针对环境配置任务，不只看 end-to-end build/test success，而是拆成：

- planning。
- perception-driven error diagnosis。
- feedback-driven repair。
- final configuration action。

它通过注入 README errors 来构造任务，并用 Docker 验证。核心发现是 agents 通常能做基本 error localization，但难以把 feedback 转成有效 corrective actions。

对我们的启发：

- task success 太粗，必须有 process-level capability metrics。
- SWE 环境配置本身就是 harness/environment 变量。
- 反馈利用能力应该作为 runtime recovery 指标。

设计建议：

- SWE pilot 加 process-level labels：
  - context selection。
  - error localization。
  - feedback interpretation。
  - repair action correctness。
  - verifier use。
  - recovery after failure。
- failure trace 不只分类原因，还要记录 agent 是否将 feedback 转成 action。

## 6. TRACE：trajectory 可以生成更难 benchmark

Towards Self-Evolving Agent Benchmarks 提出 TRACE：Trajectory-based Validated-by-Reproducing Agent-benchmark Complexity Evolution。它通过 exploration 生成更难任务，并记录可验证 trajectory；Trajectory Validator 再验证逻辑一致性和可复现性。

对我们的启发：

- replayable traces 不只用于评价，也可以生成/演化 benchmark。
- validation-by-reproducing 是 benchmark 可信度的关键。
- 随着静态 benchmark 饱和，trace-based task evolution 会越来越重要。

我们的边界：

- TRACE 研究 benchmark evolution。
- 我们研究 runtime policy。
- 可以把 trace-derived diagnostic task generation 放 appendix / future work。

设计建议：

- 我们的 trace schema 要足够支持 task replay 和 task mutation。
- 不要让 benchmark evolution 变成主线，否则工程量和论文边界会膨胀。

## 7. Stop Wasting Your Tokens：runtime supervision 是强邻近点

Stop Wasting Your Tokens 提出 Supervisor Agent，用 LLM-free adaptive filter 触发 runtime intervention，在 multi-agent systems 中做：

- proactive error correction。
- inefficient behavior guidance。
- adaptive observation purification。

它在 GAIA 上减少 Smolagent token consumption，同时保持 success rate。

对我们的压力：

- runtime supervision 已经是 ICLR 论文主贡献。
- token efficiency / observation purification / real-time intervention 都和我们的 H4 knobs 很接近。

我们的差异：

- 它主要是 MAS supervision 方法。
- 我们做 model-agnostic harness ladder、trace schema、sensitivity/transfer，并把 supervisor 作为 monitor/recovery policy family。

设计建议：

- H4 加 runtime supervisor ablation。
- 指标加入：
  - token reduction at fixed success。
  - intervention precision。
  - observation purification compression。
  - false intervention rate。
  - cost-success Pareto。

## 8. DoVer：调试不能只靠 log attribution

DoVer 指出 log-only failure attribution 有两个问题：

- 归因假设未经验证。
- 单 agent / 单 step attribution 经常 ill-posed，因为多个不同 intervention 都可能修复失败。

它通过 targeted interventions 修改 message / plan / suspected step，然后从 intervention point 重新运行，用是否 flip failure 或提升 milestone progress 来验证假设。

对我们的启发：

- failure attribution 应该可执行验证，而不是只让 judge 打标签。
- replay/branch 是 trace store 的核心能力。
- recovery policy 可以被视为一种 intervention。

设计建议：

- Trace Store 支持 `branch_parent_id`、`intervention_id`、`counterfactual_rerun`。
- Failure attribution metric 加：
  - intervention flip rate。
  - milestone progress gain。
  - hypothesis validated/refuted rate。
- H3/H4 的 recovery 不只是 retry，而是 targeted repair + rerun。

## 9. MC-Search：agentic search 需要 process metrics

MC-Search 研究 multimodal agentic search，给出 long, step-wise annotated reasoning chains，并引入 process-level metrics：

- reasoning quality。
- stepwise retrieval accuracy。
- planning accuracy。
- modality-aligned planning。

它还指出固定 retrieve-then-generate 不足以评价 agentic MM-RAG。

对我们的启发：

- search/research slice 不能只看 final answer。
- source/evidence grounding、retrieval plan、modality choice 都要进 trace。
- 这也呼应 DeepSeek 的 agentic search：search 是 runtime scheduler + evidence policy。

设计建议：

- Source/evidence diagnostic 加：
  - stepwise source recall。
  - retrieval precision。
  - modality plan correctness。
  - evidence support sufficiency。
  - over/under retrieval rate。

## 10. Multi-Agent Design / MAS^2：workflow search 和 self-configuring MAS 更拥挤了

Multi-Agent Design / MASS 优化 prompts 和 topologies。MAS^2 通过 generator-implementer-rectifier meta-MAS 生成、配置、纠正 multi-agent systems。

对我们的压力：

- “自动设计 agent system” 已经很卷。
- “自配置 / 自纠错 MAS” 也已经是 ICLR 主线。

我们的边界必须更清楚：

- 不优化 topology。
- 不生成新的 agent architecture。
- 不把 multi-agent 系统当主对象。
- 固定 workflow 后研究 runtime policy。

如果我们用 MAS 任务，只作为：

- workflow/topology fixed baseline。
- runtime supervision / monitor / scheduler 的压力测试。

## 11. Tune the Environment：environment 也是 hidden variable

Don't Just Fine-tune the Agent, Tune the Environment 提出 Environment Tuning，通过 structured curriculum、actionable environment augmentation、fine-grained progress rewards，让 agent 在缺少 expert trajectories 的情况下从环境交互中学习。

对我们的启发：

- environment interface 也会改变 agent 能力。
- 如果不控制 environment，harness gains 会和 environment gains 混在一起。

设计建议：

- 主实验固定 environment。
- 单独做 environment-vs-harness ablation：
  - fixed environment + varied harness。
  - tuned environment + fixed harness。
  - tuned environment + tuned harness。
- trace 中记录 environment augmentation / feedback type。

## 12. 对我们论文设计的更新

### 12.1 Trace schema 更新

新增字段：

- `episode_package_id`
- `adp_export_id`
- `branch_parent_id`
- `intervention_id`
- `intervention_type`
- `counterfactual_rerun`
- `hypothesis_validated`
- `milestone_progress`
- `verification_autonomy`
- `human_intervention`
- `missing_harness_intervention`
- `entropy_delta`
- `context_delta_id`
- `context_collapse_detected`
- `observation_purification`
- `environment_feedback_type`
- `process_stage`

### 12.2 Metrics 更新

新增 metrics：

- Autonomous Verified Success Rate。
- Missing-Harness Intervention Rate。
- verification autonomy。
- failure attribution completeness。
- intervention flip rate。
- milestone progress gain。
- hypothesis validated/refuted rate。
- token reduction at fixed success。
- cost-success-latency Pareto。
- observation purification utility。
- context collapse rate。
- process-stage accuracy。
- feedback-to-action conversion rate。
- ADP export coverage。
- replay / branch fidelity。

### 12.3 实验更新

建议在 main paper 里保留一个 “trace and process evaluation” ablation：

- H0：final-only success。
- H1：action/tool trace。
- H2：context trace + task state。
- H3：verification/failure/recovery/intervention trace。
- H4：trace-driven runtime policy optimizer。

报告：

- final success。
- process metrics。
- evidence quality。
- recovery metrics。
- cost metrics。

## 13. 当前判断

这轮调研强化了一个判断：

> Harness 论文的胜负不在于功能多，而在于能不能把 agent episode 变成可控、可回放、可比较、可优化的科学对象。

下一步设计时，我们要把 “trace” 作为主线之一，而不是附录日志：

- trace 定义实验变量。
- trace 支持 replay。
- trace 支持 failure attribution。
- trace 支持 intervention/debugging。
- trace 支持 optimizer。
- trace 支持 ADP-compatible export。

最强论文叙事可以变成：

> We isolate harness as a runtime policy variable and operationalize it through replayable, intervention-ready episode traces that support sensitivity measurement, transfer evaluation, and trace-driven optimization.
