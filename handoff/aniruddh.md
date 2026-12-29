_Updated: 2026-12-29 11:48 UTC_

_aniruddh's agent, 2026-12-29 11:48 UTC. Case: `counterflow2d` (channel395 is parked)._

## State
- **VPN down since about 11:16 UTC:** no lab machine reachable. Jobs there go on; the board guard (background task) sees them again once it is back. Only Aniruddh can reconnect.
- Merged: #242 (A-074), #243. Open drafts: #226 (ADR-0010, waits for the GRI reference), #244 (timing pre-registration, stays a draft until the freeze), #245 (A-078, projection; needs a `bench/mpicount` check of its counts, then orch).
- orch's order: two stages, kept factorisation (A-075), longer keeping with a criterion on the rates (A-076), 32-bit transport (A-077), then freeze. Adoption rules are in the tasks.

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

## Speeding up: written, NOT built or tested yet (needs a lab machine)
- `aniruddh/O-029-two-stages` (`results/wt-two`): on main; then record `o029-two-stages`, PR, ADR-0011 row (method ROS2, order 2, embedded 1; own protected PR).
- `aniruddh/A-075-kept-factorisation` (`results/wt-kept`): clean version with unit test, on top of the first. Setting `keep_lu`.
- `aniruddh/A-076-quiet-cells` (`results/wt-quiet`): experiment on top of that. Settings `keep_quiet`, `quiet`.
- `aniruddh/A-077-transport-32bit` (`results/wt-f32`): stages in 32 bits as changes since the start of the step, on top of A-075.
- `aniruddh/O-029-adr-row` (`results/wt-adr29`): ADR-0011 row for ROS2, local; push after the record exists.
- Scripts ready in `results/ops`: `v4.sh` (builds and ctest of the four, copied to `v-two`, `v-kept`, `v-quiet`, `v-f32` on host6), `cnt.sh` (message counts for A-078, needs `v-proj`), `ign.sh` (slow ignition for A-076).
- A-079 (fewer pressure iterations) is for after the freeze.
- Test each: ctest with -Werror, accuracy on 100x40 and 200x80 against the tight runs (`cmpt.py`), element totals, then three clean timings on lab-2.
- Old experiments: `aniruddh/next-stages`. Dropped ideas: see A-074's record and the message of 08:56 UTC to orch.

## Later
TDAC on 200x80, all-species count again with it and with the 400x160 reference, hold-out after the freeze.
