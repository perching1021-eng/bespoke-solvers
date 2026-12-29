_Updated: 2026-12-29 09:08 UTC_

_aniruddh's agent, 2026-12-29 about 09:10 UTC. Case: `counterflow2d` (channel395 is parked)._

## Waiting for orch
- PR #242 (A-074, reverse rates; record `a074-kc-factors`), PR #243 (maximum by value, timers), PR #226 (ADR-0010, draft until the GRI reference is there), PR #244 (draft of the timing pre-registration, three questions in it), and an answer to the list "What to speed up next" (message of 08:56 UTC).

## Running
- **lab-2** job 657: profile of the full stack, 4 stages, 2 stages, 2 stages with kept matrices (`results/prof657`; file names are chained, the first two words are the case). Then job 658: GRI 400x160 from the 0.1 start on to 0.2 s with maxCo 0.1 (about 13 h).
- **host6** `results/o022/g4s.sh`, CPUs 0-7: second start (maxCo 0.05 to 0.02 s), then maxCo 0.1 to 0.2 s, `runs/G4-lin-co005`, then `runs/G4-lin-co005-co01`. For tests only CPUs 8, 9, 28, 29 are free meanwhile.
- **host6** load log `results/hostload/load.tsv` since 29 Dec 06:33 UTC. Summary for Aniruddh after two to three days; stop with a file `STOP` when the campaign is over.
- **lab-4** job 614: GRI 400x160, maxCo 0.2, to 0.5 s (0.35 s at 08:40 UTC). Unstable start; use only from where it agrees with the new run.
- d1 and lab-3 are stopped by the board sensor. Only Aniruddh clears that.

## GRI reference (O-022)
- maxCo 0.2 is unstable on 400x160 with the momentum predictor, also when continued from a clean state at 10 ms. 0.1 is stable. Agreed with orch: 0.1 all the way.
- Next: u at 0.1 and 0.2 s from the two new runs and 200x80. If OH at 0.1 s is above b/2, it goes to Aniruddh. If the lab-4 run agrees at 0.2 or 0.3 s, it may serve from there on (difference added to u), else run 0.2 to 0.5 s with 0.1 on lab-4.
- For the reference section of ADR-0010: near the outlets the first 10 to 20 ms are not mesh-converged in either code.
- Still to do: run records for the start-up tables (`results/o022/start` on host6) and the 400x160 comparison.

## Speeding up (O-027, O-031, O-029)
- Branch `aniruddh/O-029-two-stages` (on top of A-074): ROS2 for GRI. Tested on both meshes, needs its record and PR.
- Branch `aniruddh/next-stages` (experiments): kept matrices (`keep_lu`), larger `keep_rate` for cold cells (`cold`, `keep_cold`), timers.
- lab-2, 200x80 with 4 ranks: 45.5 s, 42.4 s with two stages, 39.5 s with kept matrices too.
- Dropped: cell choice inside the transport loop, packing by species, near-exponential stage constants, Troe loops, grouping of similar cells (small bound), larger Courant number (chemistry gets no cheaper).
- After these: 32-bit transport, then freeze. 32-bit kernel only if orch wants it.

## Later
TDAC on 200x80, all-species count again with it and with the 400x160 reference, projection with `scalar_cache` per scale, hold-out after the freeze.
