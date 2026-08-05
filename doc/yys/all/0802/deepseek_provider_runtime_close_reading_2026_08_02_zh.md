# DeepSeek Provider Runtime / Harness 近读

日期：2026-08-02

## 1. 为什么要单独看 DeepSeek

用户前面提到的 “dpsk harness” 我理解主要是 DeepSeek 这类 provider 公开材料里透露出的 agent runtime / harness 方向。结论很明确：

> DeepSeek 不是只在发布裸模型能力，它已经把 tool-call interface、thinking/context semantics、sandbox execution、trajectory replay、coding-agent integration、in-house agent evaluation 都做成 model/runtime co-design 的一部分。

这对我们很重要，因为它给了一个工业侧强信号：未来 agent 能力不是模型 API 单独决定的，而是通过 provider runtime surface 被释放和约束。我们的论文可以把这个事实变成 controlled research：固定模型和预算，测 harness policy 的 sensitivity 和 transfer。

参考来源：

- DeepSeek-V4 technical report: <https://arxiv.org/abs/2606.19348>
- DeepSeek Coding Agents docs: <https://api-docs.deepseek.com/guides/coding_agents/>
- DeepSeek Function Calling docs: <https://api-docs.deepseek.com/guides/function_calling/>
- DeepSeek Thinking Mode docs: <https://api-docs.deepseek.com/guides/thinking_mode/>
- DeepSeek-V3.2 release notes: <https://api-docs.deepseek.com/news/news251201/>

## 2. DeepSeek 公开材料里的 runtime 设计信号

### 2.1 Tool-call schema 是稳定性变量

DeepSeek-V4 报告里定义了 DSML / XML-style tool-call schema，用专门 token 包裹 tool invocation，并要求参数区分 string 与 JSON 类型。报告明确说这种 XML 格式能减少 escaping failures 和 tool-call errors。

对我们的启发：

- tool-call format 不是实现细节，而是 harness variable。
- provider adapter 需要把不同模型的 tool-call 输出归一到 Action IR。
- tool-call error rate、malformed argument rate、wrong-tool-name rate 应该是主指标。
- H1/H3 不只是 parser，不同 schema 的严格性会影响结果。

我们设计里的对应项：

- Model Adapter：OpenAI/Anthropic/DeepSeek/Qwen/local model -> canonical Action IR。
- Action IR：保留 raw provider output、normalized action、parse error、repair decision。
- Tool Contract Registry：schema 不只给模型看，也给 runtime verifier 用。

### 2.2 Thinking/context semantics 已经进入 provider runtime

DeepSeek-V4 报告区分 tool-calling 场景和普通对话场景的 thinking retention：tool-calling 场景保留 reasoning content across rounds，普通对话场景则保持更简洁的上下文策略。报告还提醒，如果 agent framework 把 tool interaction 模拟成 user messages，可能无法触发 tool-calling context path。

这句话非常关键：同一个模型，如果外部 framework 把工具返回包装成不同消息类型，模型行为可能不同。

对我们的启发：

- provider message semantics 是 harness variable。
- 不能只说“我们用同一个 model”，还要固定 message protocol。
- context compiler 需要记录哪些内容进入了 provider 的 tool path，哪些只是 user-message simulation。
- DeepSeek-style thinking retention 是 H2 context policy 的一个现实动机。

我们设计里的对应项：

- Trace 字段加 `provider_message_type`、`reasoning_retention_policy`、`tool_context_path`。
- Context Compiler 区分 tool observation、user text、system policy、internal state。
- Provider Compatibility 实验比较：
  - native tool-call channel。
  - simulated tool-as-user-message。
  - normalized Action IR + provider-specific renderer。

### 2.3 Sandbox 是 agent runtime 的基础设施，不是附属工具

DeepSeek-V4 报告介绍 DSec sandbox：一个 production-grade agentic AI sandbox platform，统一 function call、container、microVM、fullVM 四类 execution substrates，并抽象出 command execution、file transfer、TTY access 这样的公共 API。它还强调大规模并发、镜像加载、生命周期、preemption/resumption。

对我们的启发：

- SWE / terminal / code agent 的 runtime 不是“调用 bash”这么简单。
- execution substrate、isolation level、state snapshot、resource budget 都会影响结果。
- sandbox choice 也应该进入 trace。

我们设计里的对应项：

- Environment Adapter：local process / container / VM / remote sandbox。
- Trace 字段加 `sandbox_id`、`substrate_type`、`image_digest`、`state_hash_before/after`、`resource_limit`。
- H3/H4 的 policy gate 要能基于 side effect 和 isolation level 决策。

### 2.4 Trajectory logging / replay 是 provider 级需求

DeepSeek-V4 报告里 DSec 对每个 sandbox 维护 globally ordered trajectory log，记录 command invocation 和 results。它的用途包括 preemption-safe resumption、provenance、deterministic replay。

这和我们的 replayable runtime trace 完全同向。

对我们的启发：

- trace 不是 debug log，而是 runtime system 的核心数据结构。
- replay 需要记录 action + result + state change origin，不只是 prompt/response。
- 非幂等操作不能靠重跑恢复，必须有 cached result / state-aware replay。

我们设计里的对应项：

- Trace Store 支持 episode replay、fast-forward、branch、state hash。
- Recovery Layer 对非幂等工具采取保守策略。
- Optimizer 用 trace 中的 failure/recovery/provenance 字段调 harness knobs。

### 2.5 In-house harness 已经用于 code/search/white-collar 评估

DeepSeek-V4 报告里 code agent tasks 使用内部 evaluation framework，最小工具包括 bash 和 file-edit，最大 500 interaction steps、512K context。search agent tasks 使用 in-house harness with websearch and Python tool。white-collar task 也用包含 Bash 和 web search 的 in-house agent harness。

对我们的启发：

- frontier provider 的 agent benchmark 结果并不是裸模型结果。
- “minimal tools” 仍然是 harness，因为它定义了 action surface、budget、context limit、tool semantics。
- evaluator 应该报告 harness config，否则结果不可比较。

我们设计里的对应项：

- Paper 里明确报告每个 benchmark 的 harness config。
- Main result 不说“model score”，而说“model + fixed workflow + Hk harness under budget”。
- Harness Sensitivity 就是在揭示这类 hidden variable。

### 2.6 Agentic Search 表明 retrieval 也在 runtime 化

DeepSeek 官方材料和 V4 报告都把 agentic search 与普通 RAG 区分开：前者让模型在预算内迭代调用 search/fetch/Python 等工具，并优化 response accuracy under thinking budget。

对我们的启发：

- search/research agent 不是 RAG pipeline，而是 runtime scheduler + budget policy。
- thinking budget、tool-call parallelism、source validation、fetch strategy 都应该是 knobs。

我们设计里的对应项：

- Scheduler knob：sequential / DAG / parallel / safe speculation。
- Budget event：thinking tokens、tool calls、wall time、search/fetch/Python calls。
- Source/evidence slice：WideSearch / InfoMosaic / BrowseComp-like tasks。

## 3. DeepSeek 给我们的论文定位

弱定位：

> 我们做一个兼容 DeepSeek 的 agent harness。

这个不够强，也容易像工程项目。

强定位：

> DeepSeek 等 provider 已经开始 co-design model and runtime surfaces；我们把这种 runtime surface 抽象成可控 harness policy，并在固定模型/任务/环境/预算下测量、优化、迁移。

这能避开两个坑：

- 不声称知道 DeepSeek 内部计划。
- 不把自己写成 provider clone。

## 4. 对我们系统设计的直接修改

### 4.1 Provider Adapter 必须是一等模块

最小支持：

- OpenAI-like tool call。
- Anthropic-like tool use。
- DeepSeek-compatible API / DSML-style rendering。
- Qwen / local model text-to-tool parser。

统一输出：

- raw provider output。
- parsed provider action。
- normalized Action IR。
- parse/repair metadata。
- provider message semantics。

### 4.2 Trace schema 增补字段

建议加入：

- `provider`
- `model`
- `provider_message_type`
- `tool_call_schema`
- `raw_tool_call`
- `normalized_action_ir`
- `parse_error`
- `repair_attempt`
- `reasoning_retention_policy`
- `tool_context_path`
- `sandbox_substrate`
- `sandbox_image_digest`
- `state_hash_before`
- `state_hash_after`
- `non_idempotent_action`
- `replay_mode`
- `budget_policy_id`

### 4.3 Provider compatibility experiment

新增一个小实验轴：

- 同一个 H3 harness。
- 同一个任务子集。
- 不同 provider adapters：
  - native provider tool-call channel。
  - JSON/function-call renderer。
  - XML/DSML-style renderer。
  - text ReAct parser。

指标：

- parse success。
- malformed call rate。
- recovery-after-parse-error。
- task success。
- cost / latency。
- context retention stability。
- replay fidelity。

这可以作为 appendix 或 main ablation。如果 signal 很强，它会非常有说服力：不同 provider surface 本身就是 harness sensitivity 的来源。

## 5. 对实验路线的建议

### Pilot

先做 SWE-bench Lite 30 tasks：

- H0：text ReAct + append-only。
- H1：provider-native tool call + parser + fixed retry。
- H2：context compiler with provider-aware tool observation rendering。
- H3：contracts + verifier + replay trace。

至少跑两个 provider/model family：

- DeepSeek family。
- 一个 OpenAI/Anthropic-like strong closed model 或 Qwen family。

### Main

DeepSeek 不要只作为“被测模型”，要作为 provider-runtime co-design 的 motivation 和 transfer target：

- 在 source provider 上调 H4 runtime knobs。
- 在 DeepSeek provider surface 上测试 transfer。
- 或反过来，在 DeepSeek 上调，迁移到其他 provider。

### Appendix

做 provider-adapter ablation：

- same model where possible。
- native tool path vs simulated user-message tool path。
- strict schema vs loose parser。

## 6. Reviewer 可能怎么问

### 问题 1：这是不是 DeepSeek 已经做了？

回答：DeepSeek 是 provider 技术报告和产品 runtime，它说明这个方向重要；我们的贡献是 controlled scientific isolation、sensitivity/transfer metrics、model-agnostic replay trace 和 runtime policy optimization。

### 问题 2：你们是不是只是在适配多个 provider？

回答：provider adapter 只是 Action IR 的输入层。主实验固定 provider 后也比较 H0-H4，证明 harness policy 本身产生变化；跨 provider 只是 transfer / robustness 轴。

### 问题 3：DeepSeek 有 1M context，你们 context compiler 还有意义吗？

回答：长上下文降低硬上限压力，但不消除 noise contamination、cost、provenance、tool observation rendering、state abstraction、verification timing 的问题。AgentFold/MEM1/IterResearch 也说明 append-only 不是最优。

## 7. 当前结论

DeepSeek 给我们最强的信号不是“它有什么神秘 harness”，而是：

> provider 正在把 tool-call protocol、thinking/context semantics、sandbox/replay、agentic search、coding integrations 统一进 runtime surface。

因此我们的论文要做的是把这个 surface 科研化：

- 抽象成 Action IR + Trace + Contracts + Context Compiler + Verifier/Recovery + Scheduler。
- 在固定模型和预算下测 Harness Sensitivity。
- 在不同 provider/model/task 上测 Harness Transfer。
- 用 trace-driven optimizer 证明 runtime policy 可优化，而不是一次性工程堆料。
