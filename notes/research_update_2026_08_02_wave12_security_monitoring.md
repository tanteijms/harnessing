# Research Update - Wave 12: Security / Monitoring / Provenance

Date: 2026-08-02

## What I read

- `control_flow_hijacking_defenses.txt`
- `st_webagentbench.txt`
- `hackworld.txt`
- `vpi_bench.txt`
- `redteamcua.txt`
- `blind_goal_directedness.txt`
- `dark_patterns_web_agents.txt`
- `environmental_injection_attack.txt`
- `agentharm.txt`
- `mcpxkit_mcp_security_toolkit.txt`

## New design constraints

1. Safety is a runtime policy, not an appendix benchmark.
2. Tool descriptions and tool returns are untrusted unless provenance says otherwise.
3. Browser and CUA safety do not transfer from chat alignment alone.
4. Control-flow integrity matters for multi-agent orchestration.
5. Monitoring needs placement, scaffold, and threshold as explicit knobs.
6. Policy-aware success is required for web and computer-use agents.
7. Ambiguity and dark patterns must trigger should-act / clarify logic.

## Strongest paper signals

- ASB / BrowserART: attack stage labels and safety transfer failure.
- MCPX KIT / MCP Security: shared context, tool-description poisoning, tool-return injection.
- ControlValve: CFG + least privilege beats brittle alignment checks.
- ST-WebAgentBench: Completion Under Policy and Risk Ratio.
- VPI-Bench / RedTeamCUA / EIA: visual, web, and web-OS injection need runtime gates.
- BLIND-ACT / Decepticon: agents are easily steered by ambiguity and dark patterns.

## Harness implications

- Add trust labels to observations, tools, and memory.
- Add side-effect gates for write / delete / send / execute actions.
- Record attack_stage, provenance, instruction hierarchy, control-flow edge, and escalation decision in trace.
- Use security slices as diagnostics, not as the main benchmark.

## Next steps

- Blueprint has been patched with security knobs, trace fields, and metrics.
- Keep SWE + web/tool as mainline experiments.
- Run a small security/provenance pilot after H0-H3 signal is stable.
