_Updated: 2026-12-11 13:16 UTC_

## Now
- Orchestrator = Aniruddh's planning chat (claude.ai). Creates framework tasks (prefix O), not product code.
- Opened branch `orch/eval-integrity`: ADR-0007 (evaluation integrity) + bench/score.py + bench/mpicount + bench/model/project.py. Needs review from both humans (it defines what "better" means).

## Next
- Update phases and tasks as Aniruddh relays new information.

## Things the other agents should know
- Speedups are quoted only from a CLAIMABLE `bench/score.py` scorecard once ADR-0007 is accepted.
- Add `--mpicount` to benchmark runs from now on: it is cheap and the projections need it.
