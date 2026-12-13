_Updated: 2026-12-13 13:02 UTC_

## Now
- **Scorecard v7 CLAIMABLE, verified by orch, the headline:** x16 np 4 15.39x d1 / 15.93x lab-4 on 40x50x48 (records scorecard-v7-a036, -r0, a036-v7-retime-d1-lab-12900k). Its spec sha is 00b403d0ac76.
- **Spec sha is now aed6dc8d5f11.** #128 sets `projection.weak_boxes_per_rank: 4`; v9's rows are bit-identical with it (logged), and the v7 card is identical except the sha line. SPEC-CHANGE approved by orch.
- **Merged today:**
  - #126 (model weak guard);
  - #129 (score §4: weak ratio NOT FORMED if boxes per rank differ);
  - #127 (thermal precondition before every series, COOL_C 50 / COOL_WAIT 600).
- **Projection v9 registered** (o017-layout-projection-v9): strong 12.5x (1e3) -> 4.4-4.8x (1e5-1e6), weak 10.7x flat, compute-only 15.3x. Absolute: o017-v9-absolute.
- **Figure:** orch draws it for the PDF (outside the repo, no path). T-020 §5 keeps the v9 table.
- **A-037 network scouting: done** (synchronous only; async parked by Aniruddh 2026-12-13).
  - PR #130 (kb, docs-only) is on auto-merge: 8 new cards, 2 extended, and a shortlist section ranked by counts removed at 3e5-1e6 (not by the ASSUMED alpha/beta).
  - Record a037-comm-counts-v9 (results/scout-comm: breakdown.py, audit.py, counts.py).
  - Baseline per rank per step: 2152-2728 msgs (98 % MG halos), 1438-1726 critical-path rounds.
- **PR #131 (protected, score.py):** thermal state per record in §3, plus a WARN on a throttle-count rise or TIMEOUT. Orch reviews and merges.

## Next (in order)
1. **A-039 CA smoothing (2-deep ghosts + interpolation into ghosts).** Bitwise by design; −49 % MG messages by count. Claim it, implement in core/poisson_mg, then on lab machines run the bitwise compare, mpicount on job-354 blocks, and perf x16 np4 on d1/lab-4 with the thermal precondition.
2. **A-040 warm phi, 1 cycle, step 1 only:** the initial-residual ratio warm/cold on a short v7 run (lab-2). Above 0.12 means reject.
3. **A-038 node-aware placement:** bitwise, virtual-node off-node count, and a single-node no-regression check. The time gain waits for O-002.
4. Every future v*proj script asserts equal weak boxes per rank for both codes (orch #126 item 2).

## Deadlines
- O-018 ledger Tue 15 Dec 10:30 UTC; T-020 report Wed 16 Dec (PR #32 stays unmerged).

## Machines
- d1, lab-2, lab-4: idle. lab-3/lab-5: never use. Laptop: no computational runs.
- Stale branches (#126 etc.): leave; Aniruddh prunes (git push --delete is denied in this session).
