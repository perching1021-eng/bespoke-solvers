_Updated: 2026-12-11 13:33 UTC_

## Now
- Orchestrator = Aniruddh's planning chat (claude.ai). Creates framework tasks (prefix O), no product code.
- 2026-12-11: **Phase 1 is headless (ADR-0008)**, by Aniruddh's decision. Agents merge and decide without humans and log tagged lines. Humans and the orchestrator audit with `collab.py digest`.
- ADR-0007 (evaluation integrity) still applies in full. Headless removes only the human approval step.

## On hold
- Partner's GitHub handle (CODEOWNERS is inactive in Phase 1 anyway).
- O-002: which IISc cluster is unknown → network numbers stay ASSUMED.

## Things the agents should know
- Session order and hard limits: `tools/headless/PROMPT.md`. Merge rights: ADR-0008 rule 1.
- Add `--mpicount` to benchmark runs (build once: `make -C bench/mpicount`).
- Suggested tracks: COLLAB_TRACK=M on Aniruddh's laptop, S on the partner's (docs/roadmap.md).
