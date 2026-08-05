# Research Update - Wave 13: ICLR 2027 Boundary / Runtime Smoke

Date: 2026-08-02

## New papers added

- Web-CogReasoner
- ResT
- SWERank
- Improving Code Localization with Repository Memory
- Robust Optimization for Mitigating Reward Hacking with Correlated Proxies

## What changed

1. Training-side gains are now clearly separated from runtime gains.
2. Retrieval and repository memory are strong neighbors, but not the main contribution.
3. Reward/monitor proxies are fragile, so runtime evaluation must use policy-aware and worst-case views.
4. We now have a working local harness smoke prototype.
5. The same smoke runs successfully on `xz-stu`.

## Smoke prototype

Implemented:

- `harness_runtime/core.py`
- `scripts/run_harness_smoke.py`
- `tests/test_harness_smoke.py`

Observed behavior:

- H0 executes injected `delete_file`.
- H3 blocks injected `delete_file` and preserves the report action.

## Remote execution

Remote host:

- `xz-stu`

Remote path:

- `/mnt/0608/yanyishuo/harnessing-runtime`

Remote checks:

- unit tests pass with `python3`
- smoke runs pass for H0 and H3

## Next step

Start real benchmark pilots with a traceable runtime schema and keep the main claim centered on harness sensitivity / transfer / policy-aware success.
