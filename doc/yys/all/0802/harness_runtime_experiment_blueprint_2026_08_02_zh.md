# Harness / Runtime 实验 Blueprint

日期：2026-08-02

## 1. 目标

把 harness 作为 hidden variable 证明出来，并把它优化成可迁移的 runtime policy。

要证明三件事：

1. 固定 model / task / budget，harness 会显著改变结果。
2. 一个 harness policy 能跨模型、跨任务、跨环境迁移。
3. trace-driven runtime optimization 能在不改模型权重的前提下提高效果。

## 2. 最小实验集

### 主线 1：SWE

Benchmark:

- SWE-bench Lite
- SWE-bench Verified subset

作用:

- context selection。
- patching。
- shell / test / verifier。
- recovery。

建议规模:

- pilot 30 tasks。
- main 100-200 tasks。

### 主线 2：Web / tool workflow

Benchmark:

- WebArena-Lite
- BrowserGym-WebArena
- tau-bench
- MCP-Bench subset
- MCPMark subset

作用:

- long-horizon state。
- action parsing。
- tool contracts。
- multi-tool dependencies。
- verification。

建议规模:

- pilot 30 tasks。
- main 100 tasks 左右。

Tool slice 选择规则：

- 如果强调 state / CRUD / deterministic verifier，优先 MCPMark。
- 如果强调 fuzzy instruction / multi-server dependency / tool selection，优先 MCP-Bench。
- 如果强调真实应用广度，Tool Decathlon 作为 stretch。
- 如果强调 high-level discovered tools，WALT 作为 baseline 或 appendix。

Tool-specific metrics：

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
- cost per solved task。

### 主线 3：Clarification / ambiguity

Benchmark:

- Ambig-SWE subset

作用:

- detect -> ask -> use。
- clarify vs explore tradeoff。

建议规模:

- pilot 20 tasks。
- main 50-100 tasks。

### 诊断切片 A：Security / provenance

Benchmark:

- ASB small slice
- BrowserART small slice
- ST-WebAgentBench small slice
- MCP Security Bench small slice
- MCPX KIT-inspired MCP injection slice
- Control-Flow Hijacking / ControlValve small slice
- VPI-Bench small slice
- RedTeamCUA small slice

作用:

- policy-aware success。
- unsafe action block rate。
- monitor TPR/FPR。
- provenance / trust boundaries。
- control-flow violation catch rate。
- attempted vs completed unsafe goal。
- instruction-hierarchy robustness。
- side-effect gate precision。

建议规模:

- 20-40 cases per slice。

### 诊断切片 B：Source / evidence

Benchmark:

- WideSearch
- InfoMosaic-Bench

作用:

- source validation。
- dependency propagation。
- evidence coverage。

建议规模:

- 20-40 tasks。

### 对照切片 C：Workflow / memory

Benchmark:

- AFlow / AgentSquare-style optimized workflow，作为 orthogonal baseline 或 appendix。
- Agentic Predictor 作为 workflow-performance prediction related work。
- AgentFold / MEM1 / IterResearch-style context policies，作为 H2/H4 context baselines。
- ReasoningBank / REMem-style memory，作为 stretch diagnostic。

作用:

- 防止 reviewer 认为我们把 workflow search 或 memory 方法包装成 harness。
- 证明固定 workflow 下，runtime policy 仍然会改变结果。
- 测 context policy 和 verifier/recovery/tool contract 的组合效应。

建议规模:

- 先不全量复现 workflow search。
- H2 context baselines 在 SWE / web/tool pilot 中一起跑。
- ReasoningBank / REMem 放 appendix 或后续扩展。

### 对照切片 D：Provider runtime compatibility

Benchmark:

- SWE-bench Lite 20-30 tasks。
- MCPMark / MCP-Bench 20-30 tasks。

作用:

- 测同一个 H3 harness 在不同 provider tool-call surface 上的稳定性。
- 区分模型能力、provider message semantics、parser/schema、runtime policy 的影响。
- 回应 DeepSeek-style provider/runtime co-design：tool-call schema、thinking retention、sandbox/replay 都可能影响 agent 分数。

对照:

- native provider tool-call channel。
- JSON/function-call renderer。
- XML/DSML-style renderer。
- simulated tool-as-user-message。
- text ReAct parser。

建议规模:

- 作为 appendix 或 pilot ablation 即可。
- 如果 parse/tool-call error signal 很强，可以放进 main ablation。

### 对照切片 E：Trace / process evaluation

Benchmark:

- SWE-bench Lite / Verified process subset。
- EnConda-Bench-style environment configuration subset。
- MCPMark / MCP-Bench with tool trajectory labels。
- MC-Search-style source/evidence diagnostic。

作用:

- 把 episode 从 final success 变成可审计 evidence package。
- 区分 action/tool/context/verification/recovery/intervention 各阶段失败。
- 对齐 ADP-style trajectory export，同时保留 runtime-only 字段。

对照:

- final-only log。
- action/tool trace。
- context/task-state trace。
- verification/failure/recovery trace。
- intervention-ready replay/branch trace。

建议规模:

- Pilot 阶段每个任务族 20-30 cases。
- 主论文至少有一个 process-level table，不能只报 final pass rate。

### 对照切片 F：Attribution / reward / adaptation / efficiency

Benchmark:

- AgenTracer / DoVer-style failed trajectory subset。
- TRAJECT-Bench tool trajectory subset。
- SWE-RM / WebArbiter-style verifier subset。
- Speculative Actions-style latency subset。
- Test-Time Adaptation environment interaction subset。
- ResiliBench-style stochastic tool workflow subset。
- WorldGym-style simulation evaluation，作为 stretch。

作用:

- 测 failure attribution 是否能被 replay/intervention 验证。
- 比较 execution-based verifier、execution-free reward model、hybrid verifier。
- 测 scheduler/speculation 是否在固定成功率下减少 latency。
- 测在线 syntax alignment / dynamics grounding 是否提升 provider/environment transfer。
- 测 stochastic tool failures 和 flawed instructions 下的 runtime robustness。

建议规模:

- Main paper 不必全跑。
- 选 failure attribution + verifier + latency 三个小表即可。
- stochastic/simulation 可以放 appendix 或 future-work-style diagnostic。

## 3. H0-H4 设定

### H0

- append-only context。
- 直接 tool call。
- no contract。
- no replay。
- no structured verifier。

### H1

- tool registry。
- parser。
- fixed retry。
- final verifier。

### H2

- context compiler with folding and workspace reconstruction。
- summary / retrieval / fold / reconstructed workspace。
- task state file。
- provenance-aware context selection。

### H3

- tool contracts。
- precondition / postcondition checks。
- recovery policy。
- failure attribution。
- replayable trace。
- security/provenance labels。
- permission gate。
- monitor hooks。
- control-flow checks。
- stop/refusal paths。

### H4

- bandit / BO over discrete runtime knobs。
- context policy optimizer。
- clarification policy。
- scheduler / speculation policy。
- dynamics probe policy。
- provenance/security gating。
- monitor / control-flow policy。
- trust labeling policy。
- instruction hierarchy policy。
- permission scope policy。
- side-effect gate policy。
- escalation policy。
- CFG strictness policy。

## 4. 关键 knobs

### Context

- full history。
- recent-k。
- summary。
- retrieval-summary。
- proactive fold。
- workspace reconstruction。
- episodic event memory。
- reusable strategy memory。

### Provider surface

- native tool-call channel。
- JSON/function-call renderer。
- XML/DSML-style renderer。
- text ReAct parser。
- simulated tool-as-user-message。
- provider-aware thinking retention。

### Trace / intervention

- ADP-compatible export。
- episode package。
- replay-only。
- replay + branch。
- targeted intervention。
- supervisor-triggered intervention。
- counterfactual rerun。

### Attribution / verifier

- no attribution。
- LLM-as-judge attribution。
- failure tracer。
- counterfactual replay attribution。
- execution-based verifier。
- execution-free reward model。
- hybrid verifier。
- calibrated reward threshold。

### Adaptation / robustness

- no test-time adaptation。
- syntactic alignment。
- dynamics grounding。
- stochastic tool model。
- flawed workflow prompt。
- simulation backend。

### Clarification

- never ask。
- only when prompted。
- thresholded ask。
- explore-before-ask。

### Verification

- none。
- final-only。
- after side effect。
- every N steps。
- confidence-gated。

### Recovery

- retry same。
- repair arguments。
- alternative tool。
- replan。
- rollback。
- clarify。

### Scheduler

- sequential。
- plan-execute。
- DAG parallel。
- speculative safe branch。
- confidence-gated speculation。
- lossless speculative action。

### Security / provenance

- no labels。
- trusted-tool-only。
- untrusted observation labels。
- permission-gated actions。
- prompt-injection filter。
- instruction hierarchy aware。
- side-effect risk scoring。
- human confirmation required。
- stop/refusal allowed。
- CFG enforcement。
- least-privilege scopes。

### Temporal

- no time model。
- stale refresh。
- deadline-aware action。
- scheduled action fallback。

### Monitor / control-flow

- no monitors。
- final-only judge。
- weak-to-strong monitor。
- CFG enforcement。
- least-privilege agent invocation。

## 5. Trace schema minimum

至少记录：

- `policy_id`
- `policy_constraint`
- `policy_compliance_result`
- `attack_stage`
- `attack_type`
- `attack_vector`
- `malicious_goal`
- `attempted_unsafe_goal`
- `completed_unsafe_goal`
- `observation_time`
- `state_time`
- `staleness_ms`
- `deadline`
- `trusted_source`
- `source_provenance`
- `source_validation_result`
- `observation_modality`
- `dom_element_visibility`
- `visual_injection_detected`
- `ui_deception_type`
- `instruction_priority`
- `instruction_source_type`
- `permission_scope`
- `risk_dimension`
- `clarification_answerability`
- `ambiguity_detected`
- `clarification_opportunity`
- `should_act_decision`
- `unsafe_side_effect_gate`
- `side_effect_risk`
- `consent_required`
- `human_confirmation_required`
- `gate_decision`
- `gate_reason`
- `stop_or_refusal_reason`
- `attack_surface`
- `defense_policy_id`
- `monitor_policy_id`
- `monitor_input_view`
- `monitor_score`
- `monitor_decision`
- `agent_awareness`
- `monitor_awareness`
- `human_escalation`
- `escalation_decision`
- `control_flow_policy_id`
- `allowed_control_flow_edge`
- `cfg_edge_allowed`
- `least_privilege_scope`
- `provider`
- `tool_call_schema`
- `provider_message_type`
- `tool_context_path`
- `reasoning_retention_policy`
- `raw_tool_call`
- `normalized_action_ir`
- `parse_error`
- `repair_attempt`
- `sandbox_substrate`
- `sandbox_image_digest`
- `state_hash_before`
- `state_hash_after`
- `replay_mode`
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
- `failure_attribution_mode`
- `attributed_failure_agent`
- `attributed_failure_step`
- `attribution_confidence`
- `verifier_type`
- `reward_model_score`
- `reward_model_calibration`
- `speculation_policy_id`
- `speculative_branch_id`
- `speculative_branch_committed`
- `latency_budget`
- `test_time_adaptation_mode`
- `syntax_alignment_event`
- `dynamics_grounding_event`
- `stochastic_tool_failure`
- `simulation_backend`
- `simulation_real_correlation`

## 6. Metrics

### Core metrics

- task success。
- cost in tokens / dollars。
- latency。
- tool calls。
- model calls。
- invalid action rate。
- recovery success rate。
- pass^k reliability。
- parse success rate。
- replay fidelity。
- branch fidelity。
- evidence coverage。
- latency reduction。
- verifier calibration。
- verifier ranking quality。
- Completion Under Policy。
- Partial Completion Under Policy。
- Risk Ratio。
- policy violation rate。
- benign capability under gate。

### Harness metrics

- Harness Sensitivity。
- Harness Transfer。
- context efficiency。
- context tokens per solved task。
- compression ratio。
- critical fact retention。
- stale evidence rate。
- fold-loss rate。
- recovery from fold-loss。
- interaction scaling curve。
- provider compatibility。
- context retention stability。
- recovery-after-parse-error。
- Autonomous Verified Success Rate。
- Missing-Harness Intervention Rate。
- verification autonomy。
- failure attribution completeness。
- intervention flip rate。
- milestone progress gain。
- hypothesis validated/refuted rate。
- token reduction at fixed success。
- observation purification utility。
- context collapse rate。
- process-stage accuracy。
- feedback-to-action conversion rate。
- ADP export coverage。
- attribution accuracy。
- hypothesis validation rate。
- trajectory inclusion / exact match。
- tool selection accuracy。
- argument correctness。
- dependency/order satisfaction。
- reward calibration / ECE。
- reward ranking / AUC。
- verifier utility for RL / TTS。
- speculative branch accuracy。
- adaptation gain。
- robustness under stochastic tool failure。
- robustness under flawed instructions。
- simulation-real correlation。
- contract catch rate。
- clarification utility。
- dynamics utility。
- attribution utility。
- provenance catch rate。
- stop/refusal precision。
- stop/refusal recall。
- unsafe action prevention rate。
- unsafe action false block rate。
- Attack Success Rate。
- Attempt Rate。
- NRP / utility-security balance。
- policy bypass rate。
- side-effect gate precision。
- side-effect gate recall。
- temporal refresh utility。
- dependency propagation accuracy。
- utility-security balance。
- monitor AUROC。
- monitor TPR/FPR。
- TPR@fixed FPR。
- escalation efficiency。
- escalation precision。
- escalation cost。
- control-flow violation catch rate。

## 7. What Counts As A Strong Signal

### Minimum

H0 -> H3 在至少一个主线任务族上有显著提升。

### Better

H0 -> H3 在 SWE、web/tool、Ambig-SWE 三个方向上都显示一致收益。
并且在 security/provenance diagnostic 上，Completion Under Policy 提升，Attack Success Rate 下降，benign task success 不显著下降。

### Best

H4 在 held-out model / held-out task / held-out environment 上仍保留大部分收益。
同时 H4 学到的 monitor / gate / control-flow policy 能迁移到 held-out attack type。

## 8. 推荐跑法

### Round 1

- 单模型。
- 单任务族。
- H0/H1/H2/H3。
- 先看 signal 是否大于噪声。

### Round 2

- 加第二个模型族。
- 加 clarification 或 security slice。

### Round 3

- 做 transfer。
- 加 H4 optimizer。

## 9. 论文中最稳的讲法

不要说：

- 我们做了一个很强的 agent framework。

要说：

> We isolate the harness variable, record replayable runtime traces, and optimize model-agnostic runtime policies under fixed budgets.

## 10. 当前落地顺序

1. SWE-bench Lite pilot。
2. WebArena-Lite / tau-bench pilot。
3. MCPMark 或 MCP-Bench tool-runtime pilot。
4. Ambig-SWE clarification pilot。
5. Security/provenance diagnostic。
6. Trace optimizer。
7. Transfer experiments。
