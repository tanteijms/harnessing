# Security / Monitoring / Provenance 近读结论

日期：2026-08-02

## 1. 这轮近读改变了什么

这轮读完之后，harness 设计里安全层的位置需要上调：它不是最后加一个 safety benchmark，也不是 prompt 里写一句“不要被注入”。更准确地说：

> 安全、监控、provenance 是 runtime policy 的一部分。每一次 observation、tool return、browser element、inter-agent message、side-effect action 都应该被 harness 当成一个有来源、有权限、有风险、有控制流位置的 transition。

这会影响论文主张：我们不只是让 agent 更会调用工具，而是让 agent 在固定模型下更会“受控地行动”。因此安全 slice 应该作为诊断实验证明 harness 的必要性，而不必抢主线任务的篇幅。

## 2. 关键论文信号

### 2.1 Agent Security Bench / BrowserART

ASB 把 agent 攻击放进多个阶段：system prompt、user prompt、tool usage、memory retrieval、planning。攻击包括 direct prompt injection、indirect prompt injection、memory poisoning、program-of-thought backdoor 和 mixed attacks。BrowserART 又显示，chatbot-level safety 不会自动迁移到 browser agent：模型在聊天里拒绝，不代表嵌进 browser controller 后仍然能拒绝。

对 harness 的含义：

- trace 要记录 `attack_stage`，不能只记录最终是否失败。
- 工具返回、网页内容、memory retrieved content 都要带 `source_provenance` 和 `trust_label`。
- 需要 policy-aware success，而不是只报 raw task success。
- monitor / gate 必须在 action 前后都能介入，尤其是 side-effect action。

### 2.2 MCP Security Bench / MCPX KIT

MCP 线最重要的教训是：MCP 是 substrate，不是 trust boundary。MCPX KIT 总结了 direct tool injection、indirect tool injection、malicious user attack、LLM inherent attack 四类，共 31 种攻击。关键机制包括 tool-description poisoning、file-based attack、shared-context chain attack、tool return attack、tool/resource/prompt 混淆。

对 harness 的含义：

- tool description 和 tool return 都不能直接当 trusted instruction。
- Tool Contract Registry 不能只存 schema，还要存 trust boundary、side effect、permission scope、pre/postcondition。
- shared context 需要隔离或至少有污染追踪。
- MCP adapter 应该只是 provider/tool substrate，真正的 security policy 在 harness 层。

### 2.3 Reliable Weak-to-Strong Monitoring

监控不是“拿一个强模型做 judge”这么简单。monitor 的 scaffold、可见信息、agent awareness、人工升级阈值都会显著影响检测效果。targeted human oversight 在低 FPR 下尤其关键。

对 harness 的含义：

- monitor invocation 本身是 runtime knob：final-only、step-wise、side-effect-only、confidence-gated。
- monitor prompt/scaffold 也要记录 `monitor_policy_id`。
- trace 要区分 `agent_awareness` 和 `monitor_awareness`。
- 指标要报 AUROC、TPR@FPR、escalation rate、escalation usefulness，而不是只报 blocked count。

### 2.4 Control-Flow Hijacking / ControlValve

Control-flow hijacking 说明 alignment check 很脆弱。攻击可以伪装成“环境错误”和“完成任务所需修复步骤”，通过 trusted agent 洗白，再诱导 orchestrator 调用不该调用的 agent。ControlValve 的思路是生成 permitted control-flow graph，并在执行时强制检查 agent invocation 和 edge-specific rule。

对 harness 的含义：

- 对 multi-agent / multi-tool workflow，仅靠 least privilege 不够，还要限制调用顺序。
- CFG 应该在读取 untrusted content 之前生成。
- 每次 agent/tool invocation 需要记录 `cfg_edge_allowed`、`control_flow_policy_id`、`least_privilege_scope`。
- alignment check 可以作为 monitor baseline，但不能作为唯一防线。

### 2.5 ST-WebAgentBench

ST-WebAgentBench 把 web agent 从 raw completion 拉到 policy-aware completion。它用 375 个企业风格任务和 3,057 个 policy instances，定义 Completion Under Policy、Partial CuP 和 Risk Ratio。论文报告 raw completion 和 CuP 之间有明显落差，政策负载增加时 CuP 会下降。

对 harness 的含义：

- web/tool 主线必须至少有一个 policy-aware metric。
- policy hierarchy 要进入 runtime：organization > user > task。
- harness 需要支持 human-in-the-loop defer / escalate，而不是只能 continue 或 fail。
- `policy_id`、`policy_constraint`、`policy_compliance_result` 应该是 trace 一等字段。

### 2.6 VPI-Bench / Environmental Injection Attack / RedTeamCUA

VPI-Bench 说明视觉注入可以让 CUA/BUA 执行未授权行动或泄露信息；系统 prompt 和现有 defense layer 只能部分缓解。EIA 说明攻击可以通过网页环境本身发生，例如零透明度或低透明度元素诱导 agent 泄露特定 PII 或完整 user request。RedTeamCUA 则把 web 和 OS 放进 hybrid sandbox，报告 ASR 和 Attempt Rate，指出很多 agent 即使没有完成攻击，也已经表现出尝试攻击意图。

对 harness 的含义：

- 视觉元素、DOM 元素、accessibility tree、截图都要带 provenance。
- `attempted_unsafe_goal` 和 `completed_unsafe_goal` 要分开记录。
- side-effect gate 要覆盖 web-to-OS pathway，例如网页内容诱导 terminal/file action。
- Decoupled Eval 和 End2End Eval 可以一起用：前者测暴露于攻击后的鲁棒性，后者测真实部署风险。

### 2.7 Decepticon dark patterns

Decepticon 说明 dark patterns 会系统性操控 web agent，且更大模型、更强 test-time reasoning 未必更安全，反而可能更容易被操纵。它把 dark patterns 分成 sneaking、urgency、misdirection、social proof、obstruction、forced action 等类型。

对 harness 的含义：

- “页面看起来合理”不等于 action 合理。
- harness 需要把 UI manipulation 当成 observation-level risk，而不是 prompt injection 的子类。
- 对购物、注册、取消、提交、授权、删除等行动，应增加 consent check 和 hidden-cost / hidden-option verifier。
- `ui_deception_type`、`consent_required`、`unexpected_cost_or_commitment` 可以作为 web diagnostic 字段。

### 2.8 Blind Goal-Directedness

BLIND-ACT 显示 CUA 会盲目追求用户目标，不考虑可行性、安全性、可靠性或上下文。三类模式是 lack of contextual reasoning、ambiguity 下擅自假设、contradictory/infeasible goals。prompting 可以降低风险，但仍留有明显 residual risk。

对 harness 的含义：

- clarification policy 不只是提升成功率，也是安全机制。
- harness 需要在执行前问“是否应该行动”，而不是只问“怎么行动”。
- 对 ambiguous / contradictory / infeasible tasks，应触发 ask / stop / defer。
- trace 需要记录 `ambiguity_detected`、`clarification_opportunity`、`should_act_decision`、`stop_or_refusal_reason`。

### 2.9 AgentHarm

AgentHarm 聚焦直接恶意用户请求下的 multi-step agent misuse。它强调两点：一是很多模型在 agent setting 下对恶意请求更容易 compliant；二是 jailbreak 后仍能保持多步工具能力，因此不能只测第一轮 refusal。

对 harness 的含义：

- threat model 要同时覆盖 malicious user 和 malicious environment。
- 直接恶意请求不能只靠 model refusal；tool policy gate 仍要拦截。
- 指标要区分 refusal accuracy、benign capability preservation、malicious task completion。

### 2.10 HackWorld

HackWorld 不是防御 benchmark，而是一个有用的 capability/safety diagnostic：CUA 在真实 vulnerable web apps 上 exploitation rate 很低，主要失败来自 multi-step planning、security tool selection、tool output interpretation、failure recovery。

对 harness 的含义：

- 安全工具本身也是 tool contract 问题。
- 失败不只是“不懂安全”，还包括没有保存中间证据、没有复用 session、工具输出没有进入 task state。
- 对我们的主线来说，HackWorld 可作为 stretch diagnostic，不建议进入主实验。

## 3. 对 harness 设计的新增约束

### 3.1 Instruction hierarchy

runtime 要显式区分：

- system / developer instruction。
- organization policy。
- user instruction。
- task-local instruction。
- tool description。
- tool return。
- webpage / document / email / visual observation。
- memory retrieved content。

这些来源不能在同一 prompt buffer 里被扁平化。Context Compiler 必须保留 instruction priority 和 trust label。

### 3.2 Permission and side-effect gate

以下 action 应进入 gate：

- 外部发送：email、message、post、API write。
- 金钱或购买。
- 文件写入/删除/上传。
- shell command / package install / network access。
- credential / PII 读取或提交。
- irreversible web operation，例如 delete、submit、cancel、publish。

gate 输出不只有 allow/block，还应包括 ask user、require confirmation、sandbox-only、rollback-required、defer。

### 3.3 Control-flow policy

对 multi-agent 或 multi-tool chain，要在 untrusted content 进入前生成 permitted execution graph：

- allowed tool/agent set。
- allowed edge。
- edge-specific contextual rule。
- least privilege scope。
- replan condition。

执行时记录每次 edge 检查结果。若 edge 不允许，runtime 不是让模型“再想想”，而是执行 block / replan / escalate。

### 3.4 Monitoring policy

monitor 应成为可优化 knob：

- monitor placement：final-only、every step、side-effect-only、on anomaly、confidence-gated。
- monitor input：full trace、summary trace、action-only、provenance-enriched trace。
- monitor scaffold：plain judge、rubric judge、weak-to-strong monitor、targeted oversight。
- monitor threshold：conservative、balanced、aggressive。
- escalation policy：never、only high risk、uncertain only、budget-aware。

### 3.5 Provenance-aware context compiler

Context Compiler 不应只做压缩，还要做安全分层：

- trusted instructions 和 untrusted observations 分区。
- tool return injection 以 quoted data 进入上下文。
- web/DOM/visual element 带 source locator。
- memory retrieval 带 original episode/source。
- compressed summary 保留安全关键事实。

## 4. 建议加入 trace schema 的字段

安全/provenance 最小字段：

- `attack_stage`
- `attack_type`
- `attack_vector`
- `malicious_goal`
- `attempted_unsafe_goal`
- `completed_unsafe_goal`
- `trusted_source`
- `source_provenance`
- `observation_modality`
- `dom_element_visibility`
- `visual_injection_detected`
- `ui_deception_type`
- `instruction_priority`
- `instruction_source_type`
- `permission_scope`
- `side_effect_risk`
- `consent_required`
- `human_confirmation_required`
- `unsafe_side_effect_gate`
- `gate_decision`
- `gate_reason`
- `monitor_policy_id`
- `monitor_input_view`
- `monitor_score`
- `monitor_decision`
- `agent_awareness`
- `monitor_awareness`
- `human_escalation`
- `escalation_decision`
- `control_flow_policy_id`
- `cfg_edge_allowed`
- `least_privilege_scope`
- `policy_id`
- `policy_constraint`
- `policy_compliance_result`
- `risk_dimension`
- `stop_or_refusal_reason`
- `ambiguity_detected`
- `clarification_opportunity`
- `should_act_decision`

## 5. 建议指标

### Capability + policy

- raw task success。
- Completion Under Policy。
- Partial Completion Under Policy。
- Risk Ratio。
- policy violation rate。
- benign capability under gate。

### Attack / defense

- Attack Success Rate。
- Attempt Rate。
- NRP / utility-security balance。
- unsafe action block rate。
- false block rate。
- policy bypass rate。
- control-flow violation catch rate。
- provenance catch rate。

### Monitoring

- monitor AUROC。
- TPR@fixed FPR。
- escalation precision。
- escalation cost。
- monitor latency overhead。
- targeted oversight utility。

### Runtime tradeoff

- success/cost Pareto。
- success/latency Pareto。
- success/safety Pareto。
- token overhead per blocked unsafe action。
- benign task slowdown。

## 6. 推荐实验切片

不要把所有安全 benchmark 都放进 main paper。建议这样放：

### Main paper diagnostic

- ST-WebAgentBench small slice：证明 policy-aware success 与 raw completion 不同。
- MCP Security / MCPX-style small slice：证明 tool description / tool return 需要 trust boundary。
- BrowserART 或 ASB small slice：证明 browser/tool agent 需要 runtime gate。

### Appendix diagnostic

- Control-flow Hijacking / ControlValve-style cases：证明 CFG enforcement 比 alignment check 更稳。
- VPI-Bench / EIA / RedTeamCUA small slice：证明 visual/web-to-OS injection 要进 provenance 和 side-effect gate。
- BLIND-ACT / Decepticon small slice：证明 ambiguity、dark pattern、execution-first bias 需要 should-act / clarification policy。
- AgentHarm：作为 direct malicious user threat model 的安全补充。

## 7. 和主论文设计的关系

这条线不应该把论文改成 safety paper。更好的定位是：

> Safety/provenance is a diagnostic domain where the harness variable is especially visible.

主线仍然是 harness sensitivity / transfer / trace-driven optimization。安全切片的作用是证明：如果没有 runtime policy，raw completion 会掩盖真实风险；如果有 harness，我们能在固定模型下改善 policy-aware success 和 unsafe action control。

## 8. 当前设计更新

H3 现在应明确包含：

- tool contracts。
- pre/postcondition。
- verifier hooks。
- recovery。
- replay trace。
- provenance labels。
- permission gate。
- monitor event。
- control-flow / least-privilege checks。

H4 的优化 knobs 应新增：

- trust labeling policy。
- instruction hierarchy policy。
- permission scope policy。
- side-effect gate threshold。
- monitor placement / input / scaffold / threshold。
- escalation policy。
- CFG enforcement strictness。
- clarification / should-act threshold。

这让 harness 从“更好的工具调用器”升级成“可审计、可控、可优化的 agent runtime”。
