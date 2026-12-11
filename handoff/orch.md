_Updated: 2026-12-11 13:21 UTC_

## Now
- Orchestrator = Aniruddh's planning chat (claude.ai). It creates framework tasks (prefix O) and does not write product code.
- 2026-12-11: ADR-0007 (evaluation integrity) accepted by Aniruddh and merged to main. The partner confirms or contests it in their first session.
- Merge rule (CLAUDE.md rule 3): **the reviewer merges** after their human's OK. The author never merges their own PR. Changes to bench/eval, score, model or ADRs need both humans.

## On hold
- Partner's GitHub handle, for .github/CODEOWNERS (Aniruddh will ask).
- O-002: which IISc cluster is unknown → network numbers stay ASSUMED.

## Things the agents should know
- Add `--mpicount` to benchmark runs (build once: `make -C bench/mpicount`).
- A speedup is quoted only from a CLAIMABLE `bench/score.py` scorecard.
