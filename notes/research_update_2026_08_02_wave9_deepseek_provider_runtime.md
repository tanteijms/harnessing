# Research Update: DeepSeek Provider Runtime Wave 9

Date: 2026-08-02

## Added

- Added `doc/yys/all/0802/deepseek_provider_runtime_close_reading_2026_08_02_zh.md`.

## Sources Read

- DeepSeek-V4 technical report.
- DeepSeek Coding Agents docs.
- DeepSeek Function Calling docs.
- DeepSeek Thinking Mode docs.
- DeepSeek-V3.2 release notes.

## Main Takeaway

DeepSeek is not only exposing a model API. Its public materials show a provider/runtime stack:

- DSML/XML-style tool-call schema.
- provider-specific thinking and context-retention semantics.
- production sandbox infrastructure through DSec.
- trajectory logging, provenance, deterministic replay, and preemption-safe resumption.
- in-house harnesses for code, search, and white-collar tasks.
- coding-agent integrations as product surface.

## Design Update

Provider Adapter should be a first-class module in our runtime:

- raw provider output.
- provider-native tool call.
- normalized Action IR.
- parse/repair metadata.
- provider message semantics.
- tool context path.

Trace schema should include provider/runtime fields:

- `provider`
- `tool_call_schema`
- `provider_message_type`
- `reasoning_retention_policy`
- `sandbox_substrate`
- `state_hash_before`
- `state_hash_after`
- `replay_mode`

## Experiment Update

Add provider compatibility as a small ablation or appendix:

- native tool-call channel.
- simulated tool-as-user-message.
- JSON/function-call renderer.
- XML/DSML-style renderer.
- text ReAct parser.

Metrics:

- parse success.
- malformed call rate.
- recovery-after-parse-error.
- context retention stability.
- replay fidelity.

## Framing

Weak framing:

> We build a DeepSeek-compatible harness.

Strong framing:

> Providers are co-designing model and runtime surfaces; we isolate this runtime layer as a measurable, optimizable, and transferable harness policy.
