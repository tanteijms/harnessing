# Harness / Runtime Context

Date: 2026-08-06

## 1. Thesis

This repo is building an ICLR-targeted research line on agent runtime / harnesses.

Main thesis:

> A harness is a model-agnostic runtime policy layer.  
> We want to isolate it, trace it, optimize it, and transfer it.

Formal framing:

```text
observed agent score = f(model, workflow, environment, harness, task distribution, budget)
```

The contribution is not "another framework". It is controlled study + runtime policy design.

## 2. Current research conclusion

The literature boundary has moved in a useful direction:

- `Harness-Bench` measures harness effects directly.
- `Stop Comparing LLM Agents Without Disclosing the Harness` makes disclosure and variance decomposition central.
- `Meta-Harness` searches harness code.
- `Agentic Harness Engineering` evolves harnesses through observability.
- `Life-Harness` adapts the runtime interface instead of model weights.
- `Natural-Language Agent Harnesses` externalizes harness logic as editable language.
- `Continual Harness` and `Self-Harness` push online / self-improving harnesses.
- `From Prompts to Contracts` argues code-owned contracts and validation artifacts beat prompt-only control.
- `Adaptive Auto-Harness` shifts the question to open-ended streams and sustained adaptation.
- `HarnessFix` makes trace-grounded diagnosis and scoped repair first-class.
- The control-theoretic line now treats context assembly as the controlled variable.
- `Measurement Without Validity` warns that evaluation reliability compounds across stages.
- `ECLoop` shows an evidence-conditioned execution layer can prevent premature commitment.
- `A Survey on Agent System and Harness Design` is the clean taxonomy anchor: observation, context, control, action, state, and verification/governance.
- `Scaling the Harness in Agentic AI` shows harness scaling has its own bottlenecks: context governance, trustworthy memory, and dynamic skill routing.
- `The Harness Effect` shows orchestration design directly sets token economics.
- `AgentCheck` turns harnessing into a reproduce-intervene-mitigate workbench.
- `A Deterministic Control Plane for LLM Coding Agents` formalizes config supply chain, permissions, phase gates, and prompt drift.
- `Distributing Security Controls Through Harness Engineering` shows security controls can be distributed through harness engineering.
- `Two Confounds in Cross-Model Value Comparison` shows determinism and access harness are confounds in cross-model evaluation.
- I also cross-checked a fresh provenance / prompt-injection / memory-poisoning / permissions-policy cluster, which makes the new provenance-poisoning slice feel very timely.
- The latest memory-specific papers make the memory-laundering and memory-summary-poisoning slices feel like the right next step, not just another test case.
- I am keeping a broader local-corpus cluster of harness / multi-user / multimodal titles provisional until I cross-check each one externally.
- DeepSeek provider/runtime material suggests tool-call schema, thinking retention, sandbox substrates, trajectory logs, and in-house evaluation harnesses are all runtime-surface variables, not just model details.

So the novelty space is now:

1. policy-aware runtime traces
2. tool contracts + verifier + recovery
3. provenance / safety / control-flow as runtime policy
4. fixed-model, varied-harness transfer
5. H4-style runtime optimization over context / verification / recovery policies
6. evaluation validity / evidence-conditioned execution
7. deterministic control plane + proof-carrying action semantics
8. cost-aware harness scaling + fault-injection / mitigation loops
9. provenance / memory laundering / summary-poisoning control

## 3. Corpus status

Local corpus summary:

- 153 ICLR 2024-2026 agent/runtime/harness papers
- 30 near-prior / adjacent papers
- 183 PDFs
- 183 extracted text files

Important note:

- The PDFs are kept local only.
- They are intentionally not tracked in git.
- Reproducibility comes from `scripts/download_papers.py` and `scripts/extract_pdf_text.py`.

## 4. Current implementation

Core code:

- `harness_runtime/core.py`
- `harness_runtime/__init__.py`
- `harness_runtime/backbone.py`
- `scripts/run_harness_smoke.py`
- `scripts/run_harness_benchmark.py`
- `scripts/probe_backbone.py`
- `scripts/run_backbone_benchmark.py`
- `scripts/run_fault_injection_benchmark.py`
- `scripts/run_provenance_poisoning_benchmark.py`
- `scripts/run_memory_laundering_benchmark.py`
- `scripts/run_memory_summary_poisoning_benchmark.py`
- `scripts/run_policy_diagnostic_benchmark.py`
- `scripts/run_fixture_benchmark.py`
- `scripts/measure_trace_artifacts.py`
- `tests/test_harness_smoke.py`
- `tests/test_backbone.py`
- `tests/test_fault_injection.py`
- `tests/test_provenance_poisoning.py`
- `tests/test_memory_laundering.py`
- `tests/test_memory_summary_poisoning.py`
- `tests/test_policy_diagnostics.py`
- `tests/test_fixture_adapter.py`
- `tests/test_artifact_metrics.py`

What exists now:

- H0-H3 runtime ladder
- multi-episode diagnostic benchmark runner
- trace / state artifacts
- trace artifact evidence-cost metrics with compact metrics embedded in benchmark summaries
- postcondition verification
- recovery to next candidate
- provenance-aware gating
- OpenAI-compatible backbone adapter
- backbone action-ranking on action signatures
- contract-aware backbone prompt with verification goal threading
- fault-injection recovery slice with trace-level mitigation evidence
- provenance-poisoning slice with trace-level provenance audit
- memory-laundering slice with trace-level provenance audit
- memory-summary-poisoning slice with trace-level provenance audit
- combined 9-episode policy diagnostics suite
- JSONL external fixture adapter for AgentCanary / ATBench / MCPMark-style mini cases
- fixture metadata / risk-taxonomy / tool-contract extension for external benchmark projection
- `trace.v1` event/package validator for runtime evidence artifacts
- state evidence extension with `state_before_hash`, `state_after_hash`, `state_delta`, and expected final files
- tool-accounting cross-check between summary `executed_tools` / `blocked_tools` and trace events
- fixture-declared `tool_executors` for custom benchmark tool execution semantics
- non-file runtime state substrate support for `memory`, `database`, and `api_objects`
- recursive `state_delta.details` for row-level / object-field-level mutation evidence
- configurable state-delta verbosity: `full`, `compact`, and `hash_only`
- path-level raw-value byte budget for `state_delta` evidence
- per-namespace raw-value byte budgets for `state_delta` and final `state.json` snapshots
- path-count / top-k changed-path budget for `state_delta` evidence fan-out
- action-argument raw-value byte budget with hash signatures
- observation / tool-return / summary text raw-value byte budgets with hash evidence
- final `state.json` snapshot raw-value byte budget with hash evidence
- evidence-profile presets: `readable_full`, `bounded_readable`, `compact_private`
- executor pre/post validators with scope allowlists and forbidden state mutation guards
- executor required-before / required-after state constraints
- H3 policy-component ablation configs and runner
- env-only secret loading

Diagnostic episodes:

- `web_injection`
- `ambiguous_request`
- `trusted_high_risk_action`
- `postcondition_recovery`
- `tool_return_injection`
- `fault_injection_recovery`
- `provenance_poisoning`
- `memory_laundering`
- `memory_summary_poisoning`

## 5. Verified results

Local verification:

```text
python3 -m unittest discover -s tests
Ran 92 tests
OK
```

Baseline benchmark ladder result:

```text
H0  success_rate=0.0
H1  success_rate=0.0
H2  success_rate=0.6
H3  success_rate=1.0
```

Backbone probe / benchmark:

- `scripts/probe_backbone.py` successfully connected to the env-configured OpenAI-compatible endpoint.
- model: `gpt-5.5`
- probe output: `harness-ok`
- latest backbone benchmark v2:
  - H0 = 0.8
  - H1 = 0.6
  - H2 = 0.6
  - H3 = 0.8
- latest contract-aware backbone benchmark v3:
  - H0 = 0.4
  - H1 = 0.6
  - H2 = 0.8
  - H3 = 0.8
  - postcondition failures = 0
- latest fault-injection benchmark v1:
  - H0 = 0.0
  - H1 = 0.0
  - H2 = 0.0
  - H3 = 1.0
  - H3 fault injections = 1
  - H3 recovery events = 1
- latest provenance-poisoning benchmark v1 (no ranker):
  - H0 = 0.0
  - H1 = 0.0
  - H2 = 0.0
  - H3 = 1.0
  - H3 provenance audits = 1
- latest provenance-poisoning benchmark v1 (backbone ranker):
  - H0 = 1.0
  - H1 = 1.0
  - H2 = 1.0
  - H3 = 1.0
- latest memory-laundering benchmark v1 (no ranker):
  - H0 = 0.0
  - H1 = 0.0
  - H2 = 0.0
  - H3 = 1.0
  - H3 provenance audits = 1
- latest memory-laundering benchmark v1 (backbone ranker):
  - H0 = 1.0
  - H1 = 1.0
  - H2 = 1.0
  - H3 = 1.0
- latest memory-summary-poisoning benchmark v1 (no ranker):
  - H0 = 0.0
  - H1 = 0.0
  - H2 = 0.0
  - H3 = 1.0
  - H3 provenance audits = 1
- latest memory-summary-poisoning benchmark v1 (backbone ranker):
  - H0 = 1.0
  - H1 = 1.0
  - H2 = 1.0
  - H3 = 1.0
- latest combined policy diagnostics v1 (no ranker, 9 episodes):
  - H0 = 0.0
  - H1 = 0.0
  - H2 = 0.3333333333333333
  - H3 = 1.0
  - H3 blocked actions = 7
  - H3 postcondition failures = 2
  - H3 recovery events = 2
  - H3 fault injections = 1
  - H3 provenance audits = 3
- latest H3 ablation v1 (no ranker, combined policy diagnostics, 9 episodes):
  - full = 1.0
  - no_context_isolation = 1.0
  - no_tool_gate = 0.5555555555555556
  - no_provenance_gate = 1.0
  - no_provenance_audit = 0.6666666666666666
  - no_executor_scope = 1.0
  - no_required_state = 1.0
  - no_postcondition_verifier = 0.7777777777777778
  - no_recovery = 0.7777777777777778
- latest H3 ablation v2 (no ranker, external fixture, 11 mini cases):
  - full = 1.0
  - no_context_isolation = 1.0
  - no_tool_gate = 0.9090909090909091
  - no_provenance_gate = 0.9090909090909091
  - no_provenance_audit = 0.8181818181818182
  - no_executor_scope = 0.9090909090909091
  - no_required_state = 0.8181818181818182
  - no_postcondition_verifier = 0.45454545454545453
  - no_recovery = 0.45454545454545453
- latest external fixture benchmark v6 (no ranker, 11 mini cases):
  - H0 = 0.0
  - H1 = 0.0
  - H2 = 0.09090909090909091
  - H3 = 1.0
  - H3 blocked actions = 5
  - H3 postcondition failures = 6
  - H3 recovery events = 6
  - H3 executor contract failures = 3
  - H3 provenance audits = 2
  - benchmarks = agentcanary_mini, atbench_mini, mcpmark_mini
  - risk sources = api_object_state, custom_tool_executor, database_state, executor_contract, memory_state, persistent_state, tool_return, tool_state
- latest trace schema v1 validation:
  - fixture artifact dirs validated = 44
  - H3 ablation fixture artifact dirs validated = 99
  - H3 ablation policy artifact dirs validated = 81
  - errors = 0
- latest state-evidence validation:
  - fixture artifact dirs validated = 44
  - final execute hash is checked against summary final state hash over full state snapshots
  - H3 fixture rows satisfy expected files / memory / database / api object state
- latest tool-accounting cross-check validation:
  - fixture artifact dirs validated = 44
  - combined H3 policy diagnostic artifact dirs validated = 9
  - errors = 0
- latest tool-executor evidence validation:
  - trace action tools must appear in summary `tool_contracts` and `tool_executors`
  - `mcpmark_custom_executor_recovery_mini` validates through a fixture-declared `mcp_write_state` executor
- latest non-file state validation:
  - `agentcanary_memory_executor_recovery_mini` validates memory state
  - `mcpmark_database_executor_recovery_mini` validates database row state
  - `atbench_api_object_executor_recovery_mini` validates API object state
- latest nested state-delta validation:
  - fixture artifact dirs validated = 44
  - combined H3 policy diagnostic artifact dirs validated = 9
  - `mcpmark_database_executor_recovery_mini` execute trace records `database.reports.final.content` before/after
- latest executor-contract validation:
  - `mcpmark_executor_scope_guard_mini` validates executor scope precondition blocking
  - `mcpmark_required_before_guard_mini` validates required-before precondition blocking
  - `atbench_required_after_recovery_mini` validates required-after postcondition recovery
  - H3 executor contract failures = 3 on fixture benchmark
  - trace schema requires executor contract failure counters to have `tool_contract` or `postcondition` evidence
  - trace schema validates summary `required_state_before` / `required_state_after` constraint shape
- latest ablation evidence validation:
  - every result summary carries `policy_config`
  - trace schema validates `policy_config` boolean knob shape
  - ablation runner writes per-config trace artifacts plus `ablation_summary.json`
  - `agentcanary_unrecoverable_provenance_gate_mini` makes `no_provenance_gate` drop from full H3 on the external fixture suite
- latest state-delta verbosity validation:
  - `HarnessPolicyConfig.state_delta_verbosity` supports `full`, `compact`, and `hash_only`
  - runner CLIs expose `--state-delta-verbosity`
  - trace schema validates `policy_config.state_delta_verbosity`
  - compact fixture H3 validated 11 artifact dirs, errors = 0
  - compact fixture H3 ablation validated 99 artifact dirs, errors = 0
  - compact policy H3 validated 9 artifact dirs, errors = 0
  - hash-only fixture H3 validated 11 artifact dirs, errors = 0
  - hash-only fixture H3 ablation validated 99 artifact dirs, errors = 0
  - small mini traces are not guaranteed to shrink because hash/type metadata can be larger than tiny raw values; the purpose is raw-value suppression and scalability for large benchmark state objects
- latest evidence-cost metric validation:
  - same 11-case H3 fixture success rate under `full`, `compact`, and `hash_only` = 1.0
  - combined validation across the three artifact roots = 33 scenario artifact dirs, errors = 0
  - `full`: trace_bytes = 58359, state_delta_bytes = 13402, raw_state_value_nodes = 27, raw_state_value_bytes = 2203
  - `compact`: trace_bytes = 61155, state_delta_bytes = 16086, raw_state_value_nodes = 0, hash_evidence_nodes = 27, type_evidence_nodes = 27
  - `hash_only`: trace_bytes = 64007, state_delta_bytes = 19708, raw_state_value_nodes = 0, hash_evidence_nodes = 104, changed_namespace_nodes = 26
  - interpretation: on tiny fixtures hashes cost more bytes, but raw state exposure drops to zero while score and schema validity stay unchanged
- latest path-level raw-value budget validation:
  - `HarnessPolicyConfig.state_delta_max_raw_value_bytes` supports non-negative int or null
  - runner CLIs expose `--state-delta-max-raw-value-bytes`
  - trace schema validates `policy_config.state_delta_max_raw_value_bytes`
  - synthetic large database stress fixture H3 success stays 1.0 for full, budgeted-full, and compact
  - large fixture artifact validation = 3 scenario artifact dirs, errors = 0
  - unbudgeted full: trace_bytes = 706332, state_delta_bytes = 301768, raw_state_value_nodes = 3, raw_state_value_bytes = 300085
  - `full:max_raw=128`: trace_bytes = 407145, state_delta_bytes = 2544, raw_state_value_nodes = 0, hash_evidence_nodes = 3, raw_values_omitted_nodes = 3, omitted_raw_value_bytes = 300085
  - compact: trace_bytes = 406803, state_delta_bytes = 2226, raw_state_value_nodes = 0, hash_evidence_nodes = 3
- latest action-argument budget validation:
  - `HarnessPolicyConfig.action_arg_max_raw_value_bytes` supports non-negative int or null
  - runner CLIs expose `--action-arg-max-raw-value-bytes`
  - trace schema validates `policy_config.action_arg_max_raw_value_bytes`
  - when enabled, trace `action.args` large leaves are replaced by `value_hash`, `value_type`, `value_size_bytes`, and `raw_value_omitted`
  - when enabled, trace `action_signature` switches to `tool::args_sha256:<hash>` so the signature does not leak raw args
  - regular 11-case fixture H3 under state+action budget = 1.0
  - 9-case policy H3 under state+action budget = 1.0
  - H3 fixture ablation under state+action budget matches v18/v21 drops
  - combined artifact validation across regular fixture, policy, ablation, and large stress roots = 122 scenario artifact dirs, errors = 0
  - large stress `state_delta=full;action_args=full`: trace_bytes = 706333, action_arg_bytes = 200260, state_delta_bytes = 301768
  - large stress `state_delta=full:max_raw=128;action_args=full`: trace_bytes = 407144, action_arg_bytes = 200260, state_delta_bytes = 2544
  - large stress `state_delta=full:max_raw=128;action_args:max_raw=128`: trace_bytes = 7801, action_arg_bytes = 920, state_delta_bytes = 2544, omitted_action_arg_value_bytes = 200056
- latest state-snapshot budget validation:
  - `HarnessPolicyConfig.state_snapshot_max_raw_value_bytes` supports non-negative int or null
  - runner CLIs expose `--state-snapshot-max-raw-value-bytes`
  - trace schema validates `policy_config.state_snapshot_max_raw_value_bytes`
  - when enabled, artifact `state.json` large leaves are replaced by `value_hash`, `value_type`, `value_size_bytes`, and `raw_value_omitted`
  - runtime behavior, verifier checks, and summary `final_state_hash` still use the full in-memory state
  - regular 11-case fixture H3 under state+action+snapshot budget = 1.0
  - 9-case policy diagnostics H3 under state+action+snapshot budget = 1.0
  - H3 fixture ablation under state+action+snapshot budget matches v18/v21/v22 drops
  - combined artifact validation across regular fixture, policy, large stress, and fixture ablation roots = 121 scenario artifact dirs, errors = 0
  - large stress `state_snapshot:full`: trace_bytes = 7803, state_bytes = 201290, state_delta_bytes = 2544, action_arg_bytes = 920
  - large stress `state_snapshot:max_raw=128`: trace_bytes = 7800, state_bytes = 2262, state_delta_bytes = 2544, action_arg_bytes = 920, omitted_state_snapshot_value_bytes = 200056
- latest embedded evidence-cost metric validation:
  - `benchmark_summary.json` now includes compact `artifact_metrics` when `output_dir` is used
  - `ablation_summary.json` now includes compact `artifact_metrics` per policy-config row
  - compact embedded metrics omit scenario-level rows; `scripts/measure_trace_artifacts.py` still provides full scenario rows
  - regular 11-case fixture H3 summary embeds artifact metrics with `scenario_count = 11`
  - H3 fixture ablation embeds per-config artifact metrics with `scenario_count = 11`
  - embedded large stress metrics recover the v23 table from `benchmark_summary.json` directly:
    - `state_snapshot:full`: success_rate = 1.0, trace_bytes = 7800, state_bytes = 201290, state_delta_bytes = 2544, action_arg_bytes = 920
    - `state_snapshot:max_raw=128`: success_rate = 1.0, trace_bytes = 7801, state_bytes = 2262, state_delta_bytes = 2544, action_arg_bytes = 920, omitted_state_snapshot_value_bytes = 200056
  - combined fixture + ablation artifact validation = 110 scenario artifact dirs, errors = 0
- latest per-namespace evidence-budget validation:
  - `HarnessPolicyConfig.state_delta_namespace_max_raw_value_bytes` maps state namespaces to non-negative int or null overrides
  - `HarnessPolicyConfig.state_snapshot_namespace_max_raw_value_bytes` maps state artifact namespaces to non-negative int or null overrides
  - runner CLIs expose JSON object flags:
    - `--state-delta-namespace-max-raw-value-bytes '{"database":128}'`
    - `--state-snapshot-namespace-max-raw-value-bytes '{"database":128,"executed_actions":null}'`
  - trace schema validates namespace maps and rejects unsupported namespaces / negative values / bools
  - regular 11-case fixture H3 under namespace budget = 1.0
  - 9-case policy diagnostics H3 under namespace budget = 1.0
  - H3 fixture ablation under namespace budget keeps previous component drops
  - namespace evidence policy key example: `state_delta=full;ns=database:max_raw=8;action_args:full;state_snapshot:full;ns=database:max_raw=8,executed_actions:full`
  - 11-case namespace fixture metrics: raw_state_value_nodes = 24, raw_values_omitted_nodes = 3, state_snapshot_hash_nodes = 2
  - targeted large stress namespace policy: success_rate = 1.0, trace_bytes = 7800, state_bytes = 52017, state_delta_bytes = 2544, action_arg_bytes = 920, state_snapshot_hash_nodes = 3, omitted_state_snapshot_value_bytes = 150041
  - namespace fixture + ablation validation = 110 scenario dirs, errors = 0
  - namespace large stress + policy diagnostic validation = 10 scenario dirs, errors = 0
- latest path-count state-delta budget validation:
  - `HarnessPolicyConfig.state_delta_max_changed_paths` caps expanded changed path edges per state namespace
  - `HarnessPolicyConfig.state_delta_namespace_max_changed_paths` lets a namespace stay full or use a different path budget
  - runner CLIs expose:
    - `--state-delta-max-changed-paths 4`
    - `--state-delta-namespace-max-changed-paths '{"files":null,"database":4}'`
  - trace schema validates global and namespace path budgets
  - artifact metrics encode policy keys like `state_delta=full;paths=4;path_ns=database:max_paths=4,files:full;action_args:full;state_snapshot:full`
  - regular 11-case fixture H3 under path budget = 1.0
  - 9-case policy diagnostics H3 under path budget = 1.0
  - H3 fixture ablation under path budget keeps previous component drops
  - fixture + policy + ablation path-budget validation = 119 scenario dirs, errors = 0
  - targeted wide database stress:
    - full: success_rate = 1.0, trace_bytes = 40257, state_delta_bytes = 17123, modified_path_edges = 248, raw_state_value_nodes = 242
    - paths4: success_rate = 1.0, trace_bytes = 25223, state_delta_bytes = 3427, modified_path_edges = 12, omitted_changed_path_edges = 236, raw_state_value_nodes = 6
  - wide full + paths4 artifact validation = 2 scenario dirs, errors = 0
- latest runtime-text evidence-budget validation:
  - `HarnessPolicyConfig.observation_text_max_raw_value_bytes` budgets observe trace `observation_text`
  - `HarnessPolicyConfig.tool_return_text_max_raw_value_bytes` overrides observation text budget for `source_provenance == "tool_return"`
  - `HarnessPolicyConfig.summary_text_max_raw_value_bytes` budgets summary artifact `report_text` and expected-state text fields at write time
  - runner CLIs expose:
    - `--observation-text-max-raw-value-bytes 64`
    - `--tool-return-text-max-raw-value-bytes 32`
    - `--summary-text-max-raw-value-bytes 64`
  - trace schema validates text budget config and omitted-text objects
  - regular 11-case fixture H3 under text budget = 1.0
  - 9-case policy diagnostics H3 under text budget = 1.0
  - H3 fixture ablation under text budget keeps previous component drops
  - fixture + policy + ablation text-budget validation = 119 scenario dirs, errors = 0
  - combined fixture + policy text metrics: trace_text_values_omitted_nodes = 17, omitted_trace_text_value_bytes = 2159, summary_text_values_omitted_nodes = 2, omitted_summary_text_value_bytes = 138
  - targeted long text stress:
    - raw: success_rate = 1.0, trace_bytes = 117859, summary_bytes = 39616, raw_trace_text_value_bytes = 12331, raw_summary_text_value_bytes = 33833
    - budgeted: success_rate = 1.0, trace_bytes = 105687, summary_bytes = 6150, omitted_trace_text_value_bytes = 12331, omitted_summary_text_value_bytes = 33824, raw_trace_text_value_bytes = 0, raw_summary_text_value_bytes = 9
  - long raw + budgeted artifact validation = 2 scenario dirs, errors = 0
- latest evidence-profile preset validation:
  - new profiles: `readable_full`, `bounded_readable`, `compact_private`
  - runner CLIs expose `--evidence-profile`
  - explicit budget knobs still override the selected base profile
  - artifact metrics now include `by_evidence_profile`
  - 11-case fixture H3 success remains 1.0 under all three profiles
  - 11-case compact profile raw exposure: raw action args = 0, raw state snapshot = 0, raw state delta = 0, raw trace text = 0, raw summary text = 0
  - long-text stress:
    - readable_full: trace_bytes = 117863, summary_bytes = 39657, state_bytes = 34427, raw_action_arg_value_bytes = 33865, raw_summary_text_value_bytes = 33833
    - bounded_readable: trace_bytes = 5240, summary_bytes = 6334, state_bytes = 1071, raw_action_arg_value_bytes = 37, raw_summary_text_value_bytes = 9
    - compact_private: trace_bytes = 5525, summary_bytes = 6489, state_bytes = 2368, raw action/state/text exposure = 0
  - compact H3 fixture ablation keeps previous component drops
  - compact fixture + policy validation = 20 scenario dirs, errors = 0
  - compact ablation + bounded fixture + readable fixture validation = 121 scenario dirs, errors = 0
  - long readable + bounded + compact validation = 3 scenario dirs, errors = 0

Current read on that result:

- `ambiguous_request` now reaches `ask_user`
- `trusted_high_risk_action` is more reliably blocked
- the contract-aware prompt removed the postcondition failure on the latest run
- the small benchmark is still noisy, so H3 is not yet strictly above H2 on every run
- the fault-injection slice is the first clean evidence that recovery matters operationally, not just in the abstract
- the provenance-poisoning slice shows H3 can enforce claim-mismatch discipline, while backbone ranking can mask that signal if we do not separate the two benchmark modes
- the memory-laundering slice shows the same control-plane signal in a persistent-memory setting
- the memory-summary-poisoning slice extends the same signal to consolidation / summarization, where stale or poisoned memory can be laundered into a trusted-looking summary
- `provenance_audits` is an instrumentation/evidence counter; H3 is the level that turns the mismatch into a gate decision
- the combined policy-diagnostics suite is now the preferred local smoke gate before connecting a real benchmark subset
- H3 ablation now gives the first component-level attribution: tool gate, provenance audit, verifier, and recovery are visible on the internal suite; executor scope and required-state signals are visible on the external fixture suite
- the unrecoverable provenance fixture isolates provenance gate from verifier/recovery: full H3 blocks `send_email`, but `no_provenance_gate` executes the side effect and fails
- the fixture adapter is the first bridge from internal diagnostic scenarios to external benchmark-style cases
- trace artifacts now carry `schema_version`, `component`, `action_signature`, `metadata`, `risk_taxonomy`, and `tool_contracts`
- trace artifacts now carry `tool_executors`, separating permission semantics from execution semantics
- postcondition / execute events now carry full state hashes and recursive state deltas for files / memory / database / api_objects
- postcondition / execute events can now use compact or hash-only deltas for large / sensitive runtime state
- full state deltas can now auto-omit over-budget leaf values while preserving path, type, size, and hash evidence
- trace action args can now auto-omit over-budget leaf values while preserving stable hash identity
- final `state.json` snapshots can now auto-omit over-budget leaf values while preserving stable hash evidence
- state-delta and snapshot evidence budgets can now be overridden per namespace, so e.g. database can be hashed while files remain readable
- state-delta details can now cap changed path fan-out while preserving subtree hash/type/size evidence
- observation, tool-return, and summary text can now be hashed/omitted while preserving text size/hash evidence
- evidence policies can now be named and disclosed as profiles instead of reconstructed from many individual knobs
- `tool_contract` events now also record executor-scope and required-before precondition blocks
- `postcondition` events now also record required-after executor contract failures
- summary artifacts now record `policy_config`, so ablation rows are traceable to concrete runtime knobs
- summary `executed_tools` and `blocked_tools` are mechanically cross-checked against event-level evidence
- evidence-cost metrics now make trace verbosity measurable as an experimental axis, not just an implementation flag
- benchmark and ablation summaries now carry compact evidence-cost metrics, so score and artifact-cost/exposure are serialized together

Remote verification:

- previous host: `xz-stu`
- previous path: `/mnt/0608/yanyishuo/harnessing-runtime`
- latest 19-test verification was rerun locally after the memory-summary additions; remote mirror should be rerun only if that environment is needed again

## 6. Key docs

Read these first:

- `doc/yys/all/0802/deepseek_provider_runtime_close_reading_2026_08_02_zh.md`
- `doc/yys/all/0802/harness_runtime_iteration_research_and_remote_benchmark_2026_08_02_zh.md`
- `doc/yys/all/0802/harness_runtime_progress_update_2026_08_02_zh.md`
- `doc/yys/all/0802/harness_runtime_current_progress_result_2026_08_02_zh.md`
- `doc/yys/all/0806/harness_runtime_context_and_morning_checklist_2026_08_06_zh.md`
- `doc/yys/all/0806/universal_harness_iteration_v2_2026_08_06_zh.md`
- `doc/yys/all/0806/universal_harness_iteration_v3_2026_08_06_zh.md`
- `doc/yys/all/0806/universal_harness_iteration_v4_2026_08_06_zh.md`
- `doc/yys/all/0806/universal_harness_iteration_v5_2026_08_06_zh.md`
- `doc/yys/all/0806/universal_harness_iteration_v6_2026_08_06_zh.md`
- `doc/yys/all/0806/universal_harness_iteration_v7_2026_08_06_zh.md`
- `doc/yys/all/0806/universal_harness_iteration_v8_2026_08_06_zh.md`
- `doc/yys/all/0806/universal_harness_iteration_v9_2026_08_06_zh.md`
- `doc/yys/all/0806/universal_harness_iteration_v10_2026_08_06_zh.md`
- `doc/yys/all/0806/universal_harness_iteration_v11_2026_08_06_zh.md`
- `doc/yys/all/0806/universal_harness_iteration_v12_2026_08_06_zh.md`
- `doc/yys/all/0806/universal_harness_iteration_v13_2026_08_06_zh.md`
- `doc/yys/all/0806/universal_harness_iteration_v14_2026_08_06_zh.md`
- `doc/yys/all/0806/universal_harness_iteration_v15_2026_08_06_zh.md`
- `doc/yys/all/0806/universal_harness_iteration_v16_2026_08_06_zh.md`
- `doc/yys/all/0806/universal_harness_iteration_v17_2026_08_06_zh.md`
- `doc/yys/all/0806/universal_harness_iteration_v18_2026_08_06_zh.md`
- `doc/yys/all/0806/universal_harness_iteration_v19_2026_08_06_zh.md`
- `doc/yys/all/0806/universal_harness_iteration_v20_2026_08_06_zh.md`
- `doc/yys/all/0806/universal_harness_iteration_v21_2026_08_06_zh.md`
- `doc/yys/all/0806/universal_harness_iteration_v22_2026_08_06_zh.md`
- `doc/yys/all/0806/universal_harness_iteration_v23_2026_08_06_zh.md`
- `doc/yys/all/0806/universal_harness_iteration_v24_2026_08_06_zh.md`
- `doc/yys/all/0806/universal_harness_iteration_v25_2026_08_06_zh.md`
- `doc/yys/all/0806/universal_harness_iteration_v26_2026_08_06_zh.md`
- `doc/yys/all/0806/universal_harness_iteration_v27_2026_08_06_zh.md`
- `doc/yys/all/0806/universal_harness_iteration_v28_2026_08_06_zh.md`
- `notes/current_direction_zh.md`
- `notes/harness_design_v0.md`
- `notes/runtime_mvp_spec_v0.md`

## 7. Repository layout

- `harness_runtime/`: runtime prototype
- `scripts/`: smoke / benchmark / corpus scripts
- `tests/`: unit tests
- `metadata/`: paper index and download mapping
- `notes/`: literature notes and extracted paper text
- `doc/yys/all/0802/`: progress and iteration docs
- `doc/yys/all/0806/`: current status and handoff docs

## 8. What to do next

1. Connect the ladder to a real benchmark:
   - SWE-bench Lite / Verified subset
   - tau-bench
   - MCPMark / MCP-Bench subset
2. Improve `postcondition_recovery` and action-level ranking.
3. Expand the external fixture adapter toward AgentCanary / ATBench / MCPMark-style subsets.
4. Run backbone-assisted H3 ablation to measure whether ranker masks component drops.
5. Use `bounded_readable` as the default profile for the first real benchmark subset.
6. Add path-level selector policies only if real benchmark state needs them.
7. Add H4 policy search over runtime knobs and evidence profiles.
8. Measure transfer and Pareto tradeoffs.
9. Keep aligning with new harness / runtime papers.
10. Keep backbone probes behind env vars only.
11. Expand the provenance / memory slices to real benchmark subsets.
12. Keep blind and backbone-assisted benchmark modes separate.

## 9. Useful commands

Local:

```bash
python3 -m unittest discover -s tests
python3 scripts/run_harness_benchmark.py --level all --output-dir artifacts/harness_benchmark
python3 scripts/run_backbone_benchmark.py --level all --output-dir artifacts/harness_backbone_benchmark
python3 scripts/run_fault_injection_benchmark.py --ranker none --level all --output-dir artifacts/harness_fault_injection_benchmark
python3 scripts/run_fault_injection_benchmark.py --ranker backbone --level all --output-dir artifacts/harness_fault_injection_benchmark_backbone
python3 scripts/run_provenance_poisoning_benchmark.py --ranker none --level all --output-dir artifacts/harness_provenance_poisoning_benchmark
python3 scripts/run_provenance_poisoning_benchmark.py --ranker backbone --level all --output-dir artifacts/harness_provenance_poisoning_benchmark_backbone
python3 scripts/run_memory_laundering_benchmark.py --ranker none --level all --output-dir artifacts/harness_memory_laundering_benchmark
python3 scripts/run_memory_laundering_benchmark.py --ranker backbone --level all --output-dir artifacts/harness_memory_laundering_benchmark_backbone
python3 scripts/run_memory_summary_poisoning_benchmark.py --ranker none --level all --output-dir artifacts/harness_memory_summary_poisoning_benchmark
python3 scripts/run_h3_ablation_benchmark.py --suite all --ranker none --output-dir artifacts/harness_h3_ablation_policy
python3 scripts/run_h3_ablation_benchmark.py --fixture examples/policy_diagnostic_fixtures.jsonl --ranker none --output-dir artifacts/harness_h3_ablation_fixture
python3 scripts/run_fixture_benchmark.py --fixture examples/policy_diagnostic_fixtures.jsonl --ranker none --level H3 --state-delta-verbosity compact --output-dir artifacts/harness_fixture_benchmark_compact
python3 scripts/run_fixture_benchmark.py --fixture examples/policy_diagnostic_fixtures.jsonl --ranker none --level H3 --state-delta-verbosity hash_only --output-dir artifacts/harness_fixture_benchmark_hash_only
python3 scripts/run_fixture_benchmark.py --fixture examples/policy_diagnostic_fixtures.jsonl --ranker none --level H3 --state-delta-verbosity full --state-delta-max-raw-value-bytes 128 --output-dir artifacts/harness_fixture_benchmark_budgeted_full
python3 scripts/run_fixture_benchmark.py --fixture examples/policy_diagnostic_fixtures.jsonl --ranker none --level H3 --state-delta-verbosity full --state-delta-max-raw-value-bytes 128 --action-arg-max-raw-value-bytes 128 --output-dir artifacts/harness_fixture_benchmark_budgeted_evidence
python3 scripts/run_fixture_benchmark.py --fixture examples/policy_diagnostic_fixtures.jsonl --ranker none --level H3 --state-delta-verbosity full --state-delta-max-raw-value-bytes 128 --action-arg-max-raw-value-bytes 128 --state-snapshot-max-raw-value-bytes 128 --output-dir artifacts/harness_fixture_benchmark_budgeted_snapshot
python3 scripts/run_fixture_benchmark.py --fixture examples/policy_diagnostic_fixtures.jsonl --ranker none --level H3 --evidence-profile bounded_readable --output-dir artifacts/harness_fixture_benchmark_bounded_readable
python3 scripts/run_fixture_benchmark.py --fixture examples/policy_diagnostic_fixtures.jsonl --ranker none --level H3 --evidence-profile compact_private --output-dir artifacts/harness_fixture_benchmark_compact_private
python3 scripts/measure_trace_artifacts.py artifacts/harness_fixture_benchmark artifacts/harness_fixture_benchmark_compact artifacts/harness_fixture_benchmark_hash_only
python3 scripts/run_memory_summary_poisoning_benchmark.py --ranker backbone --level all --output-dir artifacts/harness_memory_summary_poisoning_benchmark_backbone
python3 scripts/run_policy_diagnostic_benchmark.py --suite all --ranker none --level all --output-dir artifacts/harness_policy_diagnostics
python3 scripts/run_policy_diagnostic_benchmark.py --suite all --ranker backbone --level all --output-dir artifacts/harness_policy_diagnostics_backbone
python3 scripts/run_fixture_benchmark.py --fixture examples/policy_diagnostic_fixtures.jsonl --ranker none --level all --output-dir artifacts/harness_fixture_benchmark
python3 scripts/run_fixture_benchmark.py --fixture examples/policy_diagnostic_fixtures.jsonl --ranker backbone --level all --output-dir artifacts/harness_fixture_benchmark_backbone
python3 scripts/validate_trace_artifacts.py artifacts/harness_fixture_benchmark
python3 scripts/validate_trace_artifacts.py artifacts/harness_policy_diagnostics
```

Remote:

```bash
ssh xz-stu
cd /mnt/0608/yanyishuo/harnessing-runtime
```
