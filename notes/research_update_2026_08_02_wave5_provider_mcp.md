# Research Update: Provider Runtime And MCP Security Wave 5

Date: 2026-08-02

## Status

- Added 2 non-ICLR near-prior papers to `metadata/near_harness_prior_art.jsonl`.
- Downloaded both PDFs under `papers/arxiv2026/`.
- Extracted both texts under `notes/pdf_text/`.
- Current corpus:
  - 143 ICLR proceedings papers in `metadata/iclr_agent_runtime_papers.jsonl`.
  - 16 non-ICLR near-prior papers in `metadata/near_harness_prior_art.jsonl`.
  - 159 PDFs total.
  - 159 extracted text files total.

Verification:

```text
scripts/extract_pdf_text.py --metadata metadata/near_harness_prior_art.jsonl --id arxiv2026-deepseek-v4 --id arxiv2025-mcpxkit
selected=2 extracted=2 skipped=0 missing=0 failed=0
```

## Newly Added Papers

| Year | Paper | Why It Matters |
|---|---|---|
| 2026 | DeepSeek-V4: Towards Highly Efficient Million-Token Context Intelligence | Provider-side evidence that model capability, tool-call schema, interleaved thinking, sandbox infrastructure, replay, and agent harness evaluation are now co-designed. |
| 2025 | MCPX KIT | Shows MCP agents are vulnerable through tool descriptions, shared context, file operations, and tool returns; protocol adoption does not remove the need for runtime security policy. |

## Design Implications

### DeepSeek-V4 strengthens the provider/runtime thesis

DeepSeek-V4 is not a harness paper, but it is highly relevant:

- It introduces a DSML/XML-style tool-call schema to reduce escaping and tool-call errors.
- It distinguishes tool-calling and ordinary conversation for thinking/context retention.
- It describes DSec, a production sandbox platform with a unified command/file/TTY interface, trajectory logging, preemption-safe resumption, provenance, and deterministic replay.
- It evaluates code, search, and white-collar tasks through in-house harnesses.

Implication for us:

> Modern model providers are no longer shipping model weights alone; they are co-designing runtime surfaces. Our paper should make this measurable by varying harness policies under fixed models and budgets.

### MCPX KIT strengthens the "MCP is not the harness" thesis

MCPX KIT implements 31 attack methods and highlights four failure modes that map directly to harness design:

- tool descriptions can override actual tool behavior;
- file operations may execute without sufficient confirmation;
- shared context enables tool infection and multi-tool cooperation attacks;
- tool returns and external data can be misread as executable instructions.

Implication for us:

> MCP is a transport/protocol substrate. The harness still needs contracts, provenance, permission scopes, context isolation, monitor decisions, and unsafe-side-effect gates above MCP.

## Experimental Consequences

- Keep DeepSeek as a named model family in the transfer matrix.
- Add a provider-compatibility axis: the same H3/H4 harness should run over OpenAI-like, Anthropic-like, DeepSeek, and open-model adapters.
- Add a small MCP security/provenance diagnostic: tool-description poisoning or tool-return instruction injection under H0 versus H3/H4.
- Report utility-security balance, not only task completion.
