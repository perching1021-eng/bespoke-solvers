_Updated: 2026-12-28 19:28 UTC_

## Now (order set by orch: O-022 record, GRI reference, ADR-0010, O-028, then O-029/O-030/O-031)
- **#230 (ADR-0011 to Accepted)** waits for the element totals that Aniruddh asked for. The tally is PR **#232** (code, for orch). The GRI 200x80 run is `host6:results/oelem/E200.log`; the last lines give the largest error per element. Limit 0.2 %, set by orch. If all four pass: numbers + run record into the ADR row, name the decision in both rows, "100 times below" becomes about 60, OH with GRI about a third of the cap.
- **#233 (A-073)** timing harness, for orch.
- **#226 (ADR-0010, draft)** waits for the GRI reference section. New rule there: OpenFOAM may end up to 0.2 % past 0.5 s.
- **O-028**: branch `aniruddh/O-028-chem-profile` pushed (tests pass); record drafted in the laptop's `results/ops/rec-o028/`, waits for the TDAC states at 0.2 and 0.49 s (`lab-2:results/o028/td/`).
- **O-029**: next PR loosens the GRI tolerances (relative 1e-2, absolute 1e-8); sweep tables in `results/ops/rec-o029t/`, timing job 650 on lab-2. Two-stage scheme behind a switch on `aniruddh/O-029-kernel` (local worktree `results/wt-o029`).
- **O-031**: prototype `aniruddh/O-031-scalar-blocks` (worktree `results/wt-o031`), same results bit for bit; timing job 651 on lab-2.

## Runs going
- host6 (`results/o022/runs`): `G4-lin-co02` (GRI 400x160, the reference; about a day), `G1-lin-co02`, `G1-lin-cont-co01`, `S1-linear`, `S1-own`; then `S2-shared` for orch's condition on the limiter gap.
- lab-2: `G2-lin-co02` (GRI 200x80 to 0.5 s), TDAC dumps, then 650 and 651. lab-4: `T3-cont-co005` (one reaction, 400x160, 0.1 to 0.3 s).

## Results worth knowing
- GRI mesh changes: a 200x80 reference is too coarse for OH and CO at every gated time; 400x160 should pass from 0.2 s on; OH at 0.1 s is over the limit from the mesh alone (2.7e-3 against 2.5e-3). Goes to Aniruddh if OpenFOAM's own run confirms it.
- OpenFOAM's own numbers agree with that prediction: 100x40 against 200x80 at 0.1 s: OH 1.1e-2, T 2.9e-3; its step change on 200x80 (maxCo 0.2 against 0.1): OH 5e-4, T 2e-4.

## Rules in force
d1 and lab-3 stay off (temperature stop; only Aniruddh clears it). At most 4 ranks on lab-2 and lab-4. host6: CPUs 0-9 and 20-29, nice 19.
