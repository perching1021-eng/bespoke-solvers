_Updated: 2026-12-29 19:08 UTC_

## Now (29 Dec, 18:52 UTC)
- **Waiting for orch:** merge of #258 (32-bit transport; approved, CLEAN), then #259 (ADR-0011 row), then the freeze line. Review of **#261** (`cases/counterflow2d/scored_runs.py`, runs each scored case once). Answer to the **hold-out plan** (message of 29 Dec, 18:52 UTC).
- **Final set of the solver:** A-076 (cells below 800 K keep rates longer) and A-077 (transport stages in 32 bits) adopted; A-075 (kept matrices) rejected, 0.9 %. Records `speedups-timing`, `final-set-accuracy`.
- **#226 (ADR-0010, draft):** now also gates the totals of C, H, O and N (0.2 %, Aniruddh's limit; it was missing). Still open: GRI reference section, species counts with TDAC on 200x80 and with the 400x160 reference.
- **#244 (timing pre-registration, draft):** package 1 of host6; check the filter numbers on 2 to 3 days of load log first.

## Machines
- **host6: package 1 only** (CPUs 10-19, 30-39); package 0 overheats. No sudo, no negative nice. If another user computes on package 1, timing filters itself, accuracy runs go to nice 19, tell orch.
- d1, lab-3 and **lab-4** (29 Dec, 106 C under others' load) are stopped by their board sensors; only Aniruddh clears that. lab-2 is busy with others (board about 100 C).

## Running
- host6, CPUs 10-17: GRI reference 400x160 `G4-lin-co005-co01`, 0.139 s at 18:51 UTC; ends at 0.2 s (about 23 UTC) and must then be continued to 0.5 s (about 21 h more) with `continue_level.sh`.
- host6, CPUs 18, 19, 38, 39: TDAC as shipped on 200x80 (`o023sp/tdac200`), 0.128 s. When it ends, the detached job `ofnative` builds OpenFOAM with `-O3 -march=native` as a separate platform (for the "lightly tuned" point).
- host6: load logger (`hostload.py log`), until the campaign is over. Summary due from 31 Dec.
- lab-2 job 661: second GRI run 0.1 to 0.2 s for the step part of u. Paused while others use the machine.

## Next
1. After the freeze line: fresh clone of that commit on host6, build with `-DCF2D_COMMIT`, then `scored_runs.py`: GRI main, main-no-reuse, finer; one reaction main, finer. The first run counts. No solver change after the freeze.
2. u at 0.2 s for GRI (limit b/4, OH and CO too), compare with the old maxCo 0.2 run, continue the reference.
3. Hold-out as orch decides. A 200x80 reference is too coarse for GRI (checked at 0.1 m/s: peak T, CO, OH over the limit), so it needs 400x160.
4. Timing (#244; 4 to 5 days on host6, estimate; only after the hold-out), lightly tuned OpenFOAM, measured times next to the projection. Then A-079, A-080.

## Know
- In `o023sp/` on host6, `gri100` and `tdac100` are OpenFOAM's tutorials, not our solver.
- A uniform gas cannot test a rule for skipping chemistry. Use `solvers/counterflow2d/tools/slow_ignition.py`.
- On 400x160 our own state at 0.1 s depends on the exact time steps by about 2e-3.
