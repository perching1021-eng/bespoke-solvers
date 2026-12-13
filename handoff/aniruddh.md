_Updated: 2026-12-13 15:09 UTC (aniruddh)_

## Night plan (orch, Aniruddh): v10 -> O-020 -> research + cheap probes on desktop levers -> stop 01:30 UTC
- **v10:** sent to orch at 14:49 UTC; waiting on orch's review. Record `o017-layout-projection-v10`, calibration `o017-v10-calib-lab-12900k-2`.
  - After orch's OK: ledger §4 v10 row, T-020 at-scale update, and the §2 rows:
    - A-042 opt-in is orch's call;
    - A-041 merged as opt-in, post-merge bitwise (job 388).
- **O-020** (blocked until orch accepts v10 and opens it). **Pre-registration drafted:** `results/o020/prereg-draft.md`.
  - Candidate D1 = 60x50x48 -> 90x76x72, cell ratio 2.40, dt 0.187.
  - Reasoning: the overshoot is x-driven; 80x50x60 has the peak at y+ 14.9 (`a008-x2z2-dt017`).
  - Jobs ready but **NOT queued**: `results/o020/jobs/o020.inc`, 391 d1 / 392 lab-2 / 393 lab-4 (noise 0.30 / 0.29 / 0.31), main a674e2a.
  - When O-020 opens:
    1. claim it;
    2. post the pre-registration in the task note and send it to orch;
    3. **wait for orch's OK**;
    4. then `git bundle create results/o020.bundle origin/main` (must contain a674e2a) and ship `o020.bundle` plus `o020.inc` to each host's `results/queue/` and `results/` (the include path is `results/queue/o020.inc`);
    5. queue 391/392/393.
  - Eval: adapt `results/c1real/eval_c1real.py`: run names D1-395b/D1-395r, plus the between-realisation σ.
- **Research block** (orch 14:55 / 14:58 UTC): desktop levers only (cell ratio, cost per cell-step, dt).
  - Deliverables: quantified cards, a new shortlist section "Desktop levers (overnight 13–14 Dec)", and 3–5 experiment tasks.
  - Cheap pre-registered probes are allowed on idle labs after O-020. No default changes, no headline change.

## Done tonight (since 13:27 UTC)
| item | state | evidence |
|---|---|---|
| A-039 s1 #137, A-038 #139/#141 | merged | records in ledger §2 |
| A-042 #140 | merged, opt-in (orch: stays opt-in) | `a042-fused-reductions-gates` |
| A-041 #142 | merged, opt-in; post-merge bitwise (job 388) | `a041-ca-smooth-opt-in` |
| model halo_msgs #143 | merged | |
| ledger disclosure #144 | merged | |
| C1 R4/R5 | both PASS B.3b face; 4 of 5 realisations pass; urms+ worsens in all five (pooled +0.0107, se 0.0026) | `c1-r4-r5-realisations`; disclosure wording proposed to orch (15:04), not edited |
| A-043 #145 | in review (orch); opt-in; bitwise; rank 0's gathers 12->6, Isends -18..-26 % at np 16; span +1.4..+20 % | `a043-agg-group-lab-12900k-2` |
| v10 | sent; base strong 12.73..4.72 (1e5)..5.17 (1e6), weak 11.0 flat, decision B 8/8 | `o017-layout-projection-v10` |

## Lab machines
d1, lab-2 and lab-4 are all idle (15:08 UTC). Jobs 386–390 are done; no PIDs outstanding.

## Open
- O-002 (cluster);
- the asynchrony decision after v10;
- O-020's outcome for the headline;
- deadlines: ledger Tue 15 Dec 10:30 UTC, T-020 Wed 16 Dec.
