# Research Update: Trace / Protocol / Evaluation Wave 10

Date: 2026-08-02

## Added Papers

Added 5 ICLR 2026 papers to `metadata/iclr_agent_runtime_papers.jsonl`, downloaded PDFs, and extracted text:

- `iclr2026-mc-search`
- `iclr2026-multi-agent-design`
- `iclr2026-dover-multi-agent-debugging`
- `iclr2026-stop-wasting-your-tokens`
- `iclr2026-mas2-self-configuring-multi-agent`

Corpus now:

- 148 ICLR 2024-2026 papers.
- 16 non-ICLR near-prior papers.
- 164 PDFs.
- 164 extracted text files.

## Added Document

- `doc/yys/all/0802/trace_protocol_evaluation_close_reading_2026_08_02_zh.md`

## Close-Read Thread

Read and synthesized:

- AI Harness Engineering.
- Agent Data Protocol.
- Agentic Context Engineering.
- Process-Level Trajectory Evaluation / EnConda-Bench.
- TRACE self-evolving benchmarks.
- Stop Wasting Your Tokens.
- DoVer.
- MC-Search.
- Multi-Agent Design / MASS.
- MAS^2.
- Tune the Environment.

## Main Update

Trace is not an appendix log. It should be a first-class object:

- defines experimental variables.
- supports replay and branch.
- supports failure attribution.
- supports intervention debugging.
- drives policy optimization.
- exports to ADP-like trajectory data.

## Design Update

Add to trace schema:

- `episode_package_id`
- `adp_export_id`
- `branch_parent_id`
- `intervention_id`
- `counterfactual_rerun`
- `hypothesis_validated`
- `milestone_progress`
- `verification_autonomy`
- `missing_harness_intervention`
- `entropy_delta`
- `context_collapse_detected`
- `environment_feedback_type`
- `process_stage`

Add metrics:

- Autonomous Verified Success Rate.
- Missing-Harness Intervention Rate.
- intervention flip rate.
- milestone progress gain.
- hypothesis validated/refuted rate.
- token reduction at fixed success.
- replay / branch fidelity.
- feedback-to-action conversion rate.

## Framing Update

Strongest current sentence:

> We isolate harness as a runtime policy variable and operationalize it through replayable, intervention-ready episode traces that support sensitivity measurement, transfer evaluation, and trace-driven optimization.
