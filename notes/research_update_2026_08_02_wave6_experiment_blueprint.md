# Research Update: Experiment Blueprint Wave 6

Date: 2026-08-02

## What Was Added

- Added `doc/yys/all/0802/harness_runtime_experiment_blueprint_2026_08_02_zh.md`.
- Close-read the highest-risk near priors for paper positioning:
  - AI Harness Engineering.
  - Scaffold Effect in Coding Agents.
  - SIGIL.
  - BrowserART.
  - Agent Security Bench.
  - Reliable Weak-to-Strong Monitoring.
  - Control-Flow Hijacking Defenses.
  - DeepSeek-V4.
  - MCPX KIT.

## Updated Judgment

The project should not claim novelty through having more modules than existing agents. Many modules already exist:

- AI Harness Engineering already defines a software-agent harness ladder.
- Scaffold Effect already shows coding harness choice is a hidden variable.
- SIGIL already compiles prose skills into typed harnesses.
- BrowserART and ASB already show chat-level safety does not transfer to browser/tool agents.
- Reliable Monitoring already shows monitor scaffolding matters.
- Control-Flow Hijacking already shows semantic alignment checks are insufficient.
- DeepSeek-V4 already shows provider-side model/runtime co-design.

Therefore, the paper needs a sharper object:

> cross-domain, model-agnostic runtime policy measurement and optimization under fixed model, workflow, environment, and budget.

## Design Consequence

The main paper should contain three layers:

1. Measurement: Harness Sensitivity under fixed controls.
2. Mechanism: replayable traces, tool contracts, verification, recovery, context compiler, and security/provenance events.
3. Optimization and transfer: H4 policy search over discrete runtime knobs, evaluated on held-out models/tasks/environments.

## Experiment Blueprint

Recommended main path:

- SWE-bench Lite / Verified subset.
- WebArena-Lite or BrowserGym-WebArena.
- tau-bench / MCP-Bench / MCPMark subset.
- Ambig-SWE for clarification.

Recommended diagnostic slices:

- ASB / BrowserART / ST-WebAgentBench for policy-aware success.
- MCPX KIT-inspired tool-description poisoning or tool-return injection.
- WideSearch / InfoMosaic for source/evidence validation.

Recommended model matrix:

- frontier closed model.
- DeepSeek family.
- Qwen family.
- smaller open model.

## Strongest Publishable Signal

Best-case result:

1. H0 -> H3 improves success/reliability/cost on SWE and web/tool tasks.
2. H3 security/provenance gates improve policy-aware success without destroying nominal utility.
3. H4 optimized policy transfers from one model family to another and from one task family to another.

If only the first item holds, the paper is likely a strong systems/evaluation paper but weaker as an ICLR main-track research contribution.

If all three hold, the framing becomes substantially stronger:

> harness is not only an implementation detail; it is a transferable runtime policy layer.

