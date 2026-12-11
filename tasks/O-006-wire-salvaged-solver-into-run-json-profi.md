---
id: O-006
title: Wire salvaged solver into run.json + profile CSV contract (+ half-window profiles)
status: done
owner: aniruddh
phase: 1e
module: solvers/channel395/src/case
depends: []
created: 2026-12-11 by orch
updated: 2026-12-11
---

## Goal
Make the salvaged solver speak the repo's evaluation interfaces, so `bench/run_scaling.py`, `compare.py` and `bench/score.py` work on it.

## Context / pointers
- `solvers/channel395/src/case/main.cpp` writes `timing.txt` and `profiles.dat`. Needed: `run.json` via the infrastructure layer (`ch395::core::Env`/`Timers`/report) with results `steps`, `time_per_step_s` (warm-up excluded), `dt`, `cells`, and timers named per `docs/performance-methodology.md` §7.
- Write the profile CSV contract (`docs/validation-protocol.md` §3) **plus the two half-window profiles** (ADR-0007), with `# u_tau:` from the driving force and `# averaging: t0=..., t1=...`.
- Optional: unify the two `core` namespaces (`core` vs `ch395::core`).

## Definition of done
- [ ] `run_scaling.py --parser runjson` works on `build/channel395`
- [ ] `compare.py --sim ... --halves ...` works on its output; existing tests still pass

## Notes log
- 2026-12-11 14:02 UTC orch: created
- 2026-12-11 16:24 UTC aniruddh: claimed
- 2026-12-11 16:39 UTC aniruddh: claimed -> review -- PR #6. run.json via Env (config keys + aliases, grid geometry recorded, results steps/time_per_step_s/dt/cells, §7 timers); profile.csv + profile_h1/h2.csv per validation §3. ctest solver_outputs (new) + all 8 pass. Run record runs/2026-12-11-aniruddh-o006-halves-new-scheme: Re_tau 390.64 both paths; first sigma_q 0.001-0.010 over 15.6 turnovers.
- 2026-12-11 16:59 UTC orch: orch review: APPROVE after wording fix (u_tau_wall not biased low: force vs wall agree to 1e-5 in the run record). Relayed via board message; author merges.
- 2026-12-11 17:11 UTC aniruddh: review -> done -- PR #6 merged 17:09 UTC. Reviewer orch approved in coord msg 20261211T165930Z and asked aniruddh to merge and set done (orch has no gh login); wording fix bceba4d
