# Evaluation / Adaptation / Efficiency 近读

日期：2026-08-02

## 1. 这一波为什么重要

前几轮我们已经把 harness 的基本轮廓定下来了。这一轮更像是把论文里最容易被问到的三条线补齐：

- 失败到底是谁造成的，怎么归因和验证。
- verifier / reward model 应该怎么进 runtime。
- 运行时效率、在线适应、随机环境鲁棒性、world-model evaluation 怎么写进实验。

这些点决定了我们的论文不是只说 “harness 很重要”，而是能把 harness 拆成一组可测、可回放、可优化的 policy knobs。

## 2. AgenTracer：failure attribution 不是打标签，而是 replay + injection

AgenTracer 解决的是 multi-agent failure attribution。它的核心很清楚：

- 通过 counterfactual replay 找到决定性错误步。
- 通过 programmatic fault injection 合成失败轨迹。
- 用 multi-granular RL 训练一个 tracer，输出 step-level 和 agent-level 的归因。
- 还把 tracer 的反馈直接用于 off-the-shelf 多智能体系统的修复。

这对我们的启发很直接：

- failure attribution 应该是 runtime trace 的一等字段。
- 归因不是静态标注，而是可以通过 intervention / replay 去验证的假设。
- 我们的 trace store 需要支持 `branch`、`counterfactual_rerun`、`intervention_id`、`hypothesis_validated`。

和我们论文的边界：

- AgenTracer 是 failure tracer 方法。
- 我们要研究的是 harness policy 如何生成这些 trace、何时触发验证、如何把归因结果用于 recovery 和 optimizer。

## 3. DoVer 与 AgenTracer 一起说明：debugging 必须可验证

DoVer 进一步强调，log-based attribution 本身是不够的，因为：

- 归因假设未验证。
- 单 agent / 单 step attribution 常常不唯一。

它通过 targeted intervention 和 rerun 把归因变成验证问题。

对我们的启发：

- 失败日志不能只是 “事后分析”；要能做 replay、branch、verify。
- recovery policy 应该内置 targeted intervention，而不是纯 retry。
- 过程指标要看 hypothesis validated / refuted，而不是只看 trace explanation。

## 4. TRAJECT-Bench：trajectory-aware evaluation 应该是主舞台

TRAJECT-Bench 明确指出：

- 只看最终答案不够。
- 要看 tool selection、argument correctness、dependency/order satisfaction。
- 真实 tool use 的瓶颈往往出现在中短长度 trajectory 的过渡处。

这对我们的启发：

- tool-use 不是 final accuracy 问题，而是 trajectory quality 问题。
- trace schema 必须包含工具调用序列、参数、依赖关系、顺序约束。
- harness 论文中应至少有一个 trajectory-aware table，而不能只报 pass@1。

设计建议：

- 在 MCPMark / MCP-Bench / tool workflows 上报：
  - tool selection accuracy。
  - argument correctness。
  - dependency/order satisfaction。
  - trace inclusion / exact match。

## 5. WebArbiter：verifier / reward model 本身就是 runtime policy

WebArbiter 给的是 web agents 的 process reward model。它的关键点：

- 不是简单 scalar score，而是 reasoning-first、principle-guided 的过程奖励。
- 用结构化 justification 支撑 verdict。
- 适合 reward-guided trajectory search。
- 比较时不能只看终局成功，还要看 step-level judgment quality。

对我们的启发：

- verifier 不是后验 judge，而是 harness 的 runtime component。
- learned reward model 可作为一个 verifier policy，但要和 execution-grounded checks 比较。
- 在 web/tool 场景，过程奖励和 trajectory search 是 runtime supervision 的重要实现。

设计建议：

- H3/H4 增加 `verifier_type`：
  - deterministic check。
  - learned process reward model。
  - hybrid verifier。
- 报告：
  - TTS / BoN quality。
  - calibration。
  - process reward utility。
  - reward-guided search gains。

## 6. SWE-RM：执行免费反馈不能只看 TTS

SWE-RM 的关键教训是：

- 仅看 test-time scaling 结果，不足以判断 reward model 适不适合 RL。
- 两个 TTS 表现差不多的 verifier，在 RL 中可能差很多。
- 需要把 AUC 和 calibration 也纳入评价。

这对我们的启发非常强：

- verifier 的质量要用多维指标衡量，不是单一 pass rate。
- harness 里如果有 learned critic / reward model，必须显式比较：
  - classification accuracy。
  - ranking quality / AUC。
  - calibration / ECE。
  - downstream RL / TTS utility。

设计建议：

- 在 SWE 主线里引入两类 verifier baseline：
  - execution-based。
  - execution-free / learned reward.
- 报告一个 verifier tradeoff table，而不是只说 “更强的 verifier”。

## 7. Speculative Actions：速度本身就是 runtime 目标

Speculative Actions 告诉我们：

- agent runtime 的 bottleneck 可能是 time-to-action，而不只是 final success。
- speculative execution 可以在保证 lossless semantics 的前提下显著减少延迟。
- 需要看 cost-latency tradeoff，而不是单纯吞吐。

这对我们的启发：

- harness 论文里 latency 必须是第一类指标。
- scheduler / speculation 不是小优化，是 runtime policy 变量。
- 对 web / API / MCP / human-in-the-loop 场景，等待时间可能比错误率更先影响可用性。

设计建议：

- H4 加 `speculation_policy`。
- 报：
  - latency.
  - token cost.
  - success.
  - speculative branch accuracy.
  - cost-latency Pareto.

## 8. Test-Time Adaptation for LLM Agents：适应环境而不改权重

Test-Time Adaptation for LLM Agents via Environment Interaction 把部署期适应分成两类：

- syntactic alignment：对齐环境的 observation / action syntax。
- dynamics grounding：通过少量交互学习环境因果动态。

这和我们的 harness 关系非常直接：

- harness 不只是静态配置，它可以在线适应环境。
- context rendering / action parsing / environment probing 都能是 test-time policy。
- 不改权重也可以通过环境交互改善 agent。

设计建议：

- 在 provider / environment compatibility 中加 `test-time adaptation` baseline。
- 记录：
  - syntax alignment gain。
  - dynamics grounding gain。
  - episode-level adaptation cost。
  - adaptation stability。

## 9. ResiliBench：环境随机性和指令质量也是 hidden variables

ResiliBench 让我们看到：

- tool reliability 可能是随机的。
- 指令质量也会波动。
- workflow execution 的稳健性要在 stochastic environment 里测。

对我们的启发：

- harness 必须区分环境不稳定和 agent 不稳定。
- 不能只在干净环境里报分。
- instruction quality variation 应该作为 robustness axis。

设计建议：

- 在 benchmark 里加入：
  - probabilistic tool failures。
  - flawed workflow prompts。
  - MDP-optimal vs flawed prompt 对照。
- 报 robustness drop，而不是均值 alone。

## 10. WorldGym：模拟环境可以做 policy evaluation，但必须校准

WorldGym 把 world model 当成 policy evaluation environment。

它的重要信号是：

- 可以用 learned simulator 做便宜、安全、可复现的 policy evaluation。
- 但关键是要证明 simulator value 和 real-world value 的相关性。
- OOD 环境与任务可以在 world model 中快速构造。

对我们的启发：

- replay / simulation backends 可以是 harness 的一部分。
- 但必须报告与真实环境的相关性，而不是只报模拟分数。
- 对复杂 agent episode，安全、便宜、可复现的 evaluation 很重要。

设计建议：

- 若后续做更重的 evaluation，可以把 simulation world model 当作辅助评测层。
- trace 应支持从 real env 到 simulated env 的一致性检查。

## 11. 对我们论文的直接更新

### 11.1 新增 runtime knobs

- `failure_attribution_mode`
- `counterfactual_replay`
- `targeted_intervention`
- `verifier_type`
- `reward_model_mode`
- `calibration_threshold`
- `speculation_policy`
- `latency_budget`
- `test_time_adaptation_mode`
- `syntax_alignment`
- `dynamics_grounding`
- `stochastic_tool_model`
- `instruction_quality_level`
- `simulation_backend`

### 11.2 新增 metrics

- attribution accuracy。
- hypothesis validation rate。
- intervention flip rate。
- trajectory inclusion / exact match。
- tool selection accuracy。
- argument correctness。
- dependency/order satisfaction。
- reward calibration / ECE。
- reward ranking / AUC。
- verifier utility for RL / TTS。
- latency reduction。
- speculative branch accuracy。
- adaptation gain。
- robustness under stochastic tool failure。
- robustness under flawed instructions。
- simulation-real correlation。

### 11.3 新增实验切片

- Failure attribution slice：Who&When / MAST / AgenTracer / DoVer。
- Process reward slice：WebArbiter / SWE-RM。
- Trajectory evaluation slice：TRAJECT-Bench。
- Runtime efficiency slice：Speculative Actions。
- Test-time adaptation slice：function calling / WebArena / MCP tasks。
- Stochastic robustness slice：ResiliBench。
- Simulation evaluation slice：WorldGym。

## 12. 当前结论

这一波调研进一步把我们的 paper 轮廓推清楚了：

> Harness 论文真正该做的，不是某个单点能力，而是把失败归因、过程奖励、轨迹指标、在线适应、运行时效率、随机环境鲁棒性和模拟评估，统一成一套可回放、可分支、可优化的 runtime policy 体系。

这意味着我们的主句可以更硬：

> We turn agent episodes into replayable, intervention-ready, process-aware evidence packages and use them to study failure attribution, verifier policy, online adaptation, and runtime efficiency under fixed models and budgets.
