# Research Update: Workflow / Memory Wave 8

Date: 2026-08-02

## Added

- Added `doc/yys/all/0802/workflow_memory_close_reading_2026_08_02_zh.md`.
- Added `doc/yys/all/0802/harness_runtime_iteration_status_2026_08_02_zh.md`.
- Updated the experiment blueprint with workflow/memory baselines and context-specific metrics.

## Close-Read Papers

- AFlow.
- AgentSquare.
- Multi-View Encoders for Performance Prediction in LLM-Based Agentic Workflows.
- AgentFold.
- MEM1.
- IterResearch.
- ReasoningBank.
- REMem.

## Main Conclusion

Workflow search and memory/context are now too crowded to be our primary contribution. The paper should not claim to be a new universal agent architecture. The clean boundary is:

> Fix the workflow, isolate the harness/runtime layer, and study runtime policy sensitivity, transfer, and trace-driven optimization.

## Design Update

H2 should be described as:

> Context Compiler with Folding and Workspace Reconstruction.

It should compare full history, recent-k, periodic summary, retrieval-summary, proactive fold, and reconstructed workspace.

## Metrics Added

- context tokens per solved task.
- compression ratio.
- critical fact retention.
- stale evidence rate.
- source grounding coverage.
- fold-loss rate.
- recovery from fold-loss.
- interaction scaling curve.

## Reviewer Boundary

- Against AFlow / AgentSquare: we do not search workflow architecture.
- Against AgentFold / MEM1 / IterResearch: we do not propose one context algorithm; context is one harness policy family.
- Against ReasoningBank / REMem: we do not center lifelong memory; traces support attribution, ablation, and runtime optimization.
