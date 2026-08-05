# Research Update: Tool / MCP Runtime Wave 7

Date: 2026-08-02

## What Was Added

- Added `doc/yys/all/0802/tool_runtime_close_reading_2026_08_02_zh.md`.
- Close-read and consolidated:
  - MCPMark.
  - MCP-Bench.
  - Tool Decathlon / Toolathlon.
  - WALT.
  - tau-bench, MCP Security Bench, MCPX KIT as supporting context.

## Key Update

The tool slice should not be framed as "we run on MCP." The sharper framing is:

> Even when tool protocol and tool set are fixed, runtime policies over contracts, state tracking, verification, recovery, context handling, and scheduling materially change tool-agent outcomes.

## Benchmark Implications

### MCPMark

Best fit if the paper wants:

- CRUD-heavy tasks.
- curated initial state.
- programmatic verification.
- realistic MCP workflows.
- state reset and repeated evaluation.

Runtime requirements:

- state tracking.
- side-effect-aware contracts.
- programmatic verifier integration.
- recovery labels for malformed calls, premature stops, abandoned tasks, and implicit final-state failures.

### MCP-Bench

Best fit if the paper wants:

- fuzzy instructions.
- 28 MCP servers and 250 tools.
- multi-hop execution.
- cross-server orchestration.
- dependency-aware trajectory evaluation.

Runtime requirements:

- Action IR for tool-dependency graphs.
- context retention for intermediate tool outputs.
- scheduler policy for sequential/DAG/parallel execution.
- dependency propagation metrics.

### Tool Decathlon / Toolathlon

Best fit as realism pressure or stretch:

- 32 applications.
- 604 tools.
- 108 long-horizon tasks.
- realistic initial states.
- deterministic evaluation scripts.

Runtime requirements:

- overlong tool-output handling.
- unrelated-tool distractor robustness.
- wrong-tool-name and tool-error recovery.
- context pressure management.

### WALT

Best fit as discovered-tool baseline:

- reverse-engineers website functionality into high-level tools.
- validates schemas and action scripts.
- prefers deterministic URL/DOM operations with agentic fallbacks.
- exposes only validated tools at runtime.

Runtime requirements:

- Tool Contract Registry supports discovered tools.
- contracts include validation suite, implementation type, trust boundary, and agentic ratio.
- fixed discovered tools should still be tested under multiple harness policies.

## Recommended Tool-Slice Plan

Pilot:

- MCPMark easier 50-task subset, or 5-10 tasks per MCP server.
- tau-bench small subset for policy/user constraints.

Main:

- Choose MCPMark if emphasizing state, CRUD, and verifier.
- Choose MCP-Bench if emphasizing fuzzy instruction and multi-server dependency.

Appendix:

- WALT-style discovered tools on a small WebArena/VisualWebArena subset.
- Tool Decathlon as external realism validation if setup cost is manageable.

## Metrics To Add

- tool-call error rate.
- malformed argument rate.
- wrong-tool-name rate.
- precondition violation rate.
- postcondition failure rate.
- verifier catch rate.
- implicit final-state failure rate.
- recovery-after-tool-error rate.
- overlong-output incidence.
- dependency propagation accuracy.
- tool-call efficiency.
- pass@1 / pass^k.
- cost per solved task.

