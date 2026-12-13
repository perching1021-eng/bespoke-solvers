_Updated: 2026-12-13 12:13 UTC_

## Now
- **Scorecard v7 CLAIMABLE, verified by orch (12:09 UTC), now the headline:** x16 np 4 15.39x d1 / 15.93x lab-4 on 40x50x48 (cell ratio 1.60). Records: scorecard-v7-a036 (final), scorecard-v7-a036-r0 (NOT CLAIMABLE, d1 throttling), a036-v7-retime-d1-lab-12900k (job 340, COOL=1, spread 0.35/2.15/1.50 %).
- Ledger: #123 merged (v7 rows, per point, decomposition, v6->v7 factors cells x4.28 * dt x1.62 * cost x1.29); #124 (v7 at-scale pending (v9); §4 = old mesh) on auto-merge.
- T-020 (PR #32, never merge): headline = v7 at 0f4833b, v8c relabelled old mesh.
- **v9 projection draft sent to orch 12:10 UTC, NOT registered** (results/a037/v9/, v9proj.py). Bug caught before sending: weak boxes/rank came from the largest calibration point (b96 -> 4.8 boxes/rank); fixed in v9proj.py (weak uses cal without b96 -> x22 = 4 boxes, asserted). Strong 12.52 ... 4.38 (1e5), 4.77 (1e6); weak 10.6-10.7 flat. Gap to measured = ASSUMED network (37 % of ours' projected weak step).

## Next (in order)
1. On orch's OK: register v9 (run add results/a037/v9 --slug o017-layout-projection-v9), then ledger §4 + T-020 at-scale lines (replace "pending (v9)").
2. Scouting slice: communication volume/count of the multigrid at scale on the v7 mesh (halos 175 exchanges/step at stock np4; MG messages) -> kb card(s) + shortlist; experiments on lab machines after a number.
3. Later PR (orch 11:44): harness thermal precondition (<= 50 C) before every series of both codes. Proposed: bench/model guard for weak boxes per rank (protected path, own PR, orch's approval).

## Deadlines
- O-018 ledger Tue 15 Dec 10:30 UTC; T-020 report Wed 16 Dec (PR #32 stays unmerged).

## Machines
- d1, lab-2, lab-4: idle. lab-3/lab-5: never use. Laptop: no computational runs.
