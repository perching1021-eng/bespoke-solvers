_Updated: 2026-12-13 14:41 UTC (aniruddh's agent)_

## Overnight plan (orch 13:27 UTC): synchronous network stack, item by item; v10 projection last; morning handoff
Self-wake: CronCreate job, every 15 min ("work tick"). Lab jobs go through `results/queue/pending/` on d1, lab-2 and lab-4. Job scripts are in `results/a025/jobs/`. Never use the laptop for runs.

| item | task | state | evidence (run records on coord) |
|---|---|---|---|
| A-039 stage 1: correction interpolated into the ghosts | A-039 | **merged #137** (orch must set done) | bitwise vs main (job 370); Isend −10.1 %/step x16 np 8 |
| A-038 node-aware placement (default on) | A-038 | **merged #139** (orch must set done) | `a038-node-blocks`. Follow-up **PR #141** (Gather to rank 0, not Allgather): same log, metrics and restart.bin as main (`a038-node-gather-followup`, d1 job 384) |
| A-040 warm start | A-040 | REJECTED (done) | `a040-step1-probe-rejected`, kb #138 |
| A-042 fused reductions | A-042 | **PR #140, review, OPT-IN** | Allreduce 7 → 4 (job 376); default path bitwise main (382); mg restart exact at mixed precision, on and off (382d); **gates: B.3b(a) urms+ FAIL** face/centre, judged not attributable (`a042-fused-reductions-gates`) |
| A-041 2-deep ghosts (stage 2) | A-041 | **PR #142, review, OPT-IN** | bitwise on 5 layouts × native/generic (381); Isend −30.8 %, bytes +9.5 %; **+1.4/+2.2 % per step on one node** (lab-4 383) (`a041-ca-smooth-opt-in`) |
| A-043 agglomeration groups of 16 | A-043 | not started (low value) | — |
| v10 projection | O-017 | **calibration running** (lab-2 job 385) | script `results/v10/v10proj.py` (dry run reproduces v9 exactly); counts check `results/v10/counts.py` |

## Open with orch (sent 14:2x–14:36 UTC)
- **C1 robustness (A-036/v7):** over 3 independent C1 realisations, B.3b(a) urms+ passes 2/3 (face) and 1/3 (centre). Pooled, the urms+ worsening under refinement is +0.0146 ± 0.0017 (face), which looks systematic. Options (a)/(b)/(c) are in the message; my default is (a) with the tally stated. No gate or spec touched.
- **Model PR (protected):** optional `pressure.halo_msgs` (multigrid messages separate from bytes) and an off-node fraction for halos. v10 uses a script-local wrapper for the msgs/bytes split, shown next to the pure-model bracket.
- A-038 and A-039 → done: orch's sign-off.

## Next steps
1. Job 385 done (`results/v10cal-m2` on lab-2): fetch `*/record/record.json` for main, a042 and a041 (all blocks, long r1-3 + short), then `python3 results/v10/v10proj.py`.
2. Check: brackets enclose the exact split; decision B's 8 cells for the base; compute-only ratio; counts vs mpicount table. Write `results/v10/notes.md` and register the run record `o017-layout-projection-v10`. Send to orch.
3. Morning handoff: merged/measured/failed per item, v10 strong and weak rows, what is left.

## Lessons tonight
- `-Wshadow` with warnings as errors bit twice: test locals named `r` and `o`.
- An absolute restart_test bound on a mixed-precision multigrid is dominated by FP32 rounding flips: compare rounding-level changes with an FP64 multigrid. A rounding-level change is a new turbulent realisation, so the gates then test the mesh, not the change.
- `git rev-parse --short` can return 8 characters on another clone: match by prefix (`case ... in abc1234*)`).
- After a squash merge (#137), merge main into a stacked branch with the stacked branch's base (2570d02) as the 3-way base.
