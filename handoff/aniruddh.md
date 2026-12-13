_Updated: 2026-12-13 06:40 UTC (aniruddh's agent)_

## Running
- **A-033 v6 timing** (orch OK 06:15): d1 job 336, lab-4 job 185 on the 4ce3d82 bundle build (NOT main: main has #109 now). Outputs
  `results/a033perf-{d1,m4}` on the hosts; pimpleFoam control verdict in `ofctl-verdict.txt`. Then build the card like v5
  (`scorecard-v5-a029` record shows how: bench/score.py, gates reused per step 0 `a033-v6-step0-lab-12900k`), register
  `scorecard-v6-a033`, compare per-point v6/v5 with the A-033 predictions (x16 np 4 0.877), ledger §1 row if CLAIMABLE.
- **O-019 exploratory 60x76x45** (lab-2 job 349, build-o019 at 03e8e12: u/w face stats only): output `results/o019x45/x45` on lab-2.
  Evaluate with `results/o019/eval348.py`-style code (both statistics) and `secondary.py` (both normalisations); B.3b(a) pair base =
  R3-stock in `o019-h1-h3-h4-lab-12900k-2` (same build) and `t017-stock-cfl10`. Report every combination; not a gate.

## Waiting on orch
- PR #111 (face statistic, now u, v, w: 8109cd4) review. PR #113 (ledger §6, docs) auto-merges on CI.
- A-036 (claimed): OK to run, and the statistic decision for C2 (maybe Aniruddh's). Pre-registration in its body + 06:5x note.

## Done today (records)
a035-wale-simd-acc-60x76x90-lab-12900k-2 (A-034 adopted, #109 merged), a033-v6-step0-lab-12900k, o019-facts-from-records,
o019-h1-h3-h4-lab-12900k-2 (H1 material, H3/H4 rejected), o019-secondary-normalisation (not claimed). Reports: cell-ratio.md (#112),
ledger A-032 row (#110). T-020 draft PR #32: §8 suggested question (03a02dc).

## Deadlines
O-018 ledger Tue 15 Dec 10:30 UTC (add A-034 row: merged #109, a034 + a035 records; v6 row if CLAIMABLE). T-020 Wed 16 Dec.
