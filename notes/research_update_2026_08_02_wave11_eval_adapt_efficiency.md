# Research Update: Evaluation / Adaptation / Efficiency Wave 11

Date: 2026-08-02

## Added

- Added `doc/yys/all/0802/eval_adaptation_efficiency_close_reading_2026_08_02_zh.md`.

## Papers Read

- AgenTracer.
- SWE-RM.
- TRAJECT-Bench.
- WebArbiter.
- Speculative Actions.
- Test-Time Adaptation for LLM Agents via Environment Interaction.
- ResiliBench.
- WorldGym.

## Main Update

This wave fills the last big holes in the harness story:

- failure attribution must be replayable and intervention-based;
- verifier/reward models are runtime policies, not just judges;
- trajectory metrics should be primary;
- latency and speculation are core runtime objectives;
- test-time adaptation is possible without weight updates;
- stochastic environments and simulation backends must be explicit evaluation axes.

## Design Update

Add runtime knobs:

- failure attribution mode.
- counterfactual replay.
- targeted intervention.
- verifier type.
- reward model mode.
- speculation policy.
- test-time adaptation mode.
- simulation backend.

Add metrics:

- attribution accuracy.
- hypothesis validation rate.
- reward calibration / ECE.
- reward ranking / AUC.
- trajectory inclusion / exact match.
- latency reduction.
- adaptation gain.
- robustness under stochastic tool failure.
- simulation-real correlation.

## Framing Update

Strongest current sentence:

> We turn agent episodes into replayable, intervention-ready, process-aware evidence packages and use them to study failure attribution, verifier policy, online adaptation, and runtime efficiency under fixed models and budgets.
