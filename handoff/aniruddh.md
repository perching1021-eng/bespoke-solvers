_Updated: 2026-12-28 16:20 UTC_

# Handoff: aniruddh

## Now (28 Dec)
- **O-021** in review: PR #225 (facts, cost split, steadiness). Record `o021-cost-split`.
- **O-026** in review: PR #224 (one-reaction solver v0). Record `o026-solver-v0`. The same program also ran GRI over the full 0.5 s (not recorded yet).
- **O-022** in progress, branch `aniruddh/O-022-reference`: kit in `cases/counterflow2d/openfoam` (`run_level.sh` with `TIGHT=1`, `continue_level.sh`, balanced builds `one-reaction` and `any-mechanism`).
- **O-024, O-025** merged (ADR-0011 is Proposed; three additions owed, see orch's comment on #221).

## What O-022 has shown
- The tutorial's linear-solver tolerance (1e-6) skips solves at small steps. **All series run before 15:50 UTC on 28 Dec are void.** Always use `TIGHT=1`.
- 100x40, settled peak T: balanced build 2113.6 to 2114.0 K at every step size; stock 2079, 2098, 2111 K at maxCo 0.1, 0.05, 0.025. Continued from the settled state with maxCo 0.005 and 0.002, stock and
  unsplit both stay within about 1 K of 2114 K. So the balanced build is the reference scheme, checked by two others.
- GRI: stock's settled peak moves from 1879 to 1926 K when maxCo goes from 0.4 to 0.1. Our solver gives 1952 K.

## Running
| Where | What |
|---|---|
| host6, `results/o022/runs` | `T2-*` (200x80 series), `C1-*` (100x40 continuations), `T1-any-co02` (general build against the one-reaction build), `G1-bal-co04` (GRI, balanced, 4 ranks) |
| lab-2, job 635 | `T3-bal-co02`: 400x160, balanced, 4 ranks |
| lab-4, job 605 | `gri-cont-co0.05`: stock GRI continued at maxCo 0.05, 4 ranks |

8 ranks on lab-4 took the board sensor to 98 C (limit 105), so use 4 there. On host6 use only CPUs 0-9 and 20-29; the other socket belongs to another user's service. d1 and lab-3 are stopped until Aniruddh clears them.

## Next
1. O-022: order in time and space from the series above, 800x320, uncertainty, record and PR; then the GRI reference with the general balanced build.
2. O-023: ADR-0010 draft (baseline must say which linear-solver tolerance OpenFOAM uses, and include TDAC).
3. ADR-0011 to Accepted: step rule (done in #224, to be described), CG tolerance against mass error on the finest mesh, all-to-alls in the projection.
4. O-027: GRI accuracy, load balancing, kernel speed.
