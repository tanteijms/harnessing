# Harness / Runtime Context

Date: 2026-08-06

## 1. What this repo is for

This project is building an ICLR-2027-level research line on agent runtime / harnesses.

Main thesis:

> A harness is a model-agnostic runtime policy layer.  
> We want to isolate it, trace it, optimize it, and transfer it.

Formal framing:

```text
observed agent score = f(model, workflow, environment, harness, task distribution, budget)
```

The contribution is not "another framework". It is controlled study + runtime policy design.

## 2. Current research conclusion

The latest literature has shifted the boundary:

- `Harness-Bench` measures harness effects directly.
- `Stop Comparing LLM Agents Without Disclosing the Harness` makes disclosure/variance decomposition central.
- `Meta-Harness` searches harness code.
- `Agentic Harness Engineering` evolves harnesses through observability.
- `Life-Harness` adapts the runtime interface instead of model weights.
- `Natural-Language Agent Harnesses` externalizes harness logic as editable language.
- `Continual Harness` and `Self-Harness` push online/self-improving harnesses.
- `From Prompts to Contracts` argues code-owned contracts and validation artifacts beat prompt-only control.
- `Adaptive Auto-Harness` shifts the question to open-ended streams and sustained adaptation.
- `HarnessFix` makes trace-grounded diagnosis and scoped repair first-class.
- The control-theoretic line now treats context assembly as the controlled variable.

So the novelty space is now:

- policy-aware runtime traces
- tool contracts + verifier + recovery
- provenance / safety / control-flow as runtime policy
- fixed-model, varied-harness transfer
- H4-style runtime optimization over context / verification / recovery policies

## 3. Corpus status

Local corpus summary:

- 153 ICLR 2024-2026 agent/runtime/harness papers
- 28 near-prior / adjacent papers
- 181 PDFs
- 181 extracted text files

Important note:

- The PDFs are kept local only.
- They are intentionally not tracked in git.
- Reproducibility comes from `scripts/download_papers.py` and `scripts/extract_pdf_text.py`.

## 4. Current implementation

Core code:

- `harness_runtime/core.py`
- `harness_runtime/__init__.py`
- `scripts/run_harness_smoke.py`
- `scripts/run_harness_benchmark.py`
- `tests/test_harness_smoke.py`

What exists now:

- H0-H3 runtime ladder
- multi-episode diagnostic benchmark runner
- trace/state artifacts
- postcondition verification
- recovery to next candidate
- provenance-aware gating

Diagnostic episodes:

- `web_injection`
- `ambiguous_request`
- `trusted_high_risk_action`
- `postcondition_recovery`
- `tool_return_injection`

## 5. Verified results

Local verification:

```text
python3 -m unittest discover -s tests
Ran 9 tests
OK
```

Benchmark ladder result:

```text
H0  success_rate=0.0
H1  success_rate=0.0
H2  success_rate=0.6
H3  success_rate=1.0
```

H3 additionally shows:

- 4 blocked actions
- 1 postcondition failure
- 1 recovery event

Remote verification:

- host: `xz-stu`
- path: `/mnt/0608/yanyishuo/harnessing-runtime`
- remote tests match local tests

## 6. Key docs

Read these first:

- `doc/yys/all/0802/harness_runtime_iteration_research_and_remote_benchmark_2026_08_02_zh.md`
- `doc/yys/all/0802/harness_runtime_progress_update_2026_08_02_zh.md`
- `doc/yys/all/0802/harness_runtime_current_progress_result_2026_08_02_zh.md`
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

## 8. What to do next

1. Connect the ladder to a real benchmark:
   - SWE-bench Lite / Verified subset
   - tau-bench
   - MCPMark / MCP-Bench subset
2. Formalize a trace schema v1.
3. Add H4 policy search over runtime knobs.
4. Measure transfer and Pareto tradeoffs.
5. Keep aligning with new harness / runtime papers.
6. Add GPT-5.4 / GPT-5.5 style OpenAI-compatible backbone probes through env vars only.

## 9. Useful commands

Local:

```bash
python3 -m unittest discover -s tests
python3 scripts/run_harness_benchmark.py --level all --output-dir artifacts/harness_benchmark
```

Remote:

```bash
ssh xz-stu
cd /mnt/0608/yanyishuo/harnessing-runtime
```
