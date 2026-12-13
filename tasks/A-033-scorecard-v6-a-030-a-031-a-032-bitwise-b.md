---
id: A-033
title: Scorecard v6: A-030 + A-031 + A-032 (bitwise byte cuts), v5 protocol, d1 + lab-4
status: done
owner: aniruddh
phase: p1f
module: bench
depends: [A-031, A-032]
created: 2026-12-13 by aniruddh
updated: 2026-12-13
---

## Goal
Scorecard v6 times what main ships after A-030 (#103, merged), A-031 (#104) and A-032 (#107), with v5's protocol on d1 + lab-4. Orch
(04:44 UTC): "A v6 card would need its own pre-registration". This is it. Orch reviews it before any timed job.

## Why
Three bitwise-identical byte cuts have merged or are in review. Their component effects at the headline point, x16 np 4 on lab-4, are:
- A-030: step 0.945 (`a031-residual-restrict-lab-12900k-4`, T1/T0);
- A-031: 0.964 (same record, T2/T1);
- A-032: 0.963 (`a032-projection-fused-lab-12900k-4`).

None of them is in v5 (`scorecard-v5-a029`, CLAIMABLE 1.51× d1 / 1.54× lab-4).

## Pre-registration (drafted by aniruddh's agent 2026-12-13 ~05:40 UTC)

**Build.**
- The first main whose `solvers/` tree contains all three (#104 merged 2026-12-13; #107 in review). Its commit is recorded in step 0.
- **A-034** (WALE by rows under `omp simd`, bitwise identical, key `sgs.wale_simd`; lab-4 job 183 running) is included if it is adopted
  and merged before step 0. If not, v6 is A-030..A-032 only. Which of the two it is will be fixed in step 0's record before any timing.
- Against v5's build (main 4a55a18, `solvers/` = b428d5a), `solvers/` differs only by the three changes. Each is bitwise identical, each
  is behind a default-on key, and each is checked by ctest:
  - A-030: `test_mg` 3e, 10 layouts, plus restart identity on 5 paths (`a030-smooth-fused-lab-12900k-4`);
  - A-031: `test_mg` 3f, plus 6 comparisons (`a031-residual-restrict-lab-12900k-4`);
  - A-032: `restart_test.sh`, 6 cases, plus 7 paths (`a032-projection-fused-lab-12900k-4`).

**Keys and machine configuration:** v5's, unchanged.
- `poisson.solver=mg`, `mg_guess=zero`, `mg_tol=0`, `mg_max_cycles=2`, `mg_precision=mixed`, `time.cfl=1.0`, `run.dims=auto`.
- `run.grid_alpha_s=5e-7`, `run.grid_beta_s_per_byte=4.7e-10`.
- The new keys stay at their defaults:
  - `poisson.mg_smooth_fused=true`;
  - `poisson.mg_fuse_min_bytes=4194304`, ASSUMPTION for the target: one desktop's crossover; v6 runs on that desktop model;
  - `poisson.mg_restrict_fused=true`;
  - `poisson.projection_fused=true`.

**Picks:** v5's at every point. The A-028 chooser and its keys are unchanged. Step 0 confirms on both machines; any other pick stops the
card.

**Step 0, untimed, both machines:**
- 3-step runs print the auto pick at the 9 timing points and the 3 gate configurations.
- Restart identity, v6 vs v5 build, 100 steps, on each gate configuration: acc 60x76x90 np 3 on 1x1x3 from the scorecard restart, and
  90x114x135 np 5 on 1x1x5.
- Also v6 defaults vs v6 with all four keys off, on the acc configuration. This shows the defaults are what changed.

**Gates.**
- If step 0's identity holds, v4's gate records are reused unchanged, as v5 did: `a025-v4-acc-60x76x90-lab-12900k-2`,
  `a025-v4-ref2-90x114x135-lab-12900k-2` and `a025-v4-h590-90x114x135-lab-12900k`.
- If identity fails on a gate, that gate is rerun with v4's recipe.

**pimpleFoam control** (orch's addition to v5, kept for v6):
- On each machine, time pimpleFoam x16 np 4 with v4's recipe and 3 repeats, once before our series and once after.
- If the median of the 6 runs is within **±3 %** of the series value used, the series stands.
- If not, re-time that machine's whole pimpleFoam series in the same session, use the new series in the card, and say so in the card
  notes.
- The control goes into the timing record.

**Timing.** v5's harness and procedure exactly (d1 and lab-4 jobs as A-029's):
- stock / x4 / x16 at np 1, 2, 4; 5 repeats; `VARIANT=mgf2m5`;
- the same pimpleFoam series (d1's v2 series, lab-4's job 210);
- both machines idle (load < 1.0).

**Manifest.**
- v5's `build_manifest` with the new timing records and the reused gate records.
- The spec is unchanged; `dt.ours` stays v4's.

**Prediction (pre-registered).** Step ratio v6/v5 per point, from the lab-4 component ratios multiplied together. The tolerance is ±2 %,
since the effects were measured separately and the binaries differ.

| point | A-030 | A-031 | A-032 | product |
|---|---|---|---|---|
| x16 np 4 | 0.945 | 0.964 | 0.963 | **0.877** |
| x16 np 1 | 0.988 | 0.980 | 0.978 | 0.947 |
| x4 np 4 | 1.003 | 0.980 | 0.965 | 0.949 |
| stock np 4 | 1.001 | 0.992 | 0.967 | 0.960 |

- The other points were not measured. Expect between the np 1 and np 4 values of the same size, and about 0.96–0.97 for stock np 1 and 2.
- **Headline:** x16 np 4, v5 × 1/0.877, i.e. about 1.72× on d1 and 1.76× on lab-4 (range 1.68–1.79×). Quote whatever the card shows.
- **If A-034 is in v6,** multiply every product above by its own pre-registered step change: −2.5 to −4.5 % at every point, centre
  0.965. The x16 np 4 product is then about 0.846, a headline of about 1.78× on d1 and 1.82× on lab-4 (range 1.72–1.87×).
- The card being CLAIMABLE or not is not predicted. It depends on the gates (reused) and on replication (d1 vs lab-4, limit 25 %).

## Done when
- The v6 card is built on both machines and registered (`scorecard-v6-a033`), with the per-point v6/v5 ratios next to the predictions.
- If CLAIMABLE, the ledger §1 gets the v6 row with per-change attribution, and T-020 quotes v6.

## Notes log
- 2026-12-13 05:25 UTC aniruddh: created
- 2026-12-13 05:25 UTC aniruddh: claimed
- 2026-12-13 05:29 UTC orch: orch 05:35 UTC: pre-registration APPROVED with one explicit addition: v5's pimpleFoam control rule applies unchanged (x16 np 4, 3 runs before + 3 after ours' series per machine; median outside +-3 % of the reused series -> re-time that machine's pimpleFoam series in the same session and use it). Step 0 may run once #107 is on main; timing after orch checks step 0's record.
- 2026-12-13 06:02 UTC aniruddh: step 0 queued 06:1x UTC on main 4ce3d82 (bundle a033.bundle): d1 job 335, lab-4 job 184, lab-2 job 347; include results/a025/jobs/a033-step0.inc. A-034 not in v6.
- 2026-12-13 06:06 UTC aniruddh: step 0 record a033-v6-step0-lab-12900k: picks = v5 everywhere; acc/ref2/h590 identity IDENTICAL; keys-off IDENTICAL. Asked orch for the timing OK.
- 2026-12-13 06:35 UTC aniruddh: timing queued 06:4x UTC on the 4ce3d82 bundle build (wt-a033 verified at 4ce3d82 on both): d1 job 336, lab-4 job 185 (orch OK 06:15).
- 2026-12-13 07:10 UTC aniruddh: Done: scorecard-v6-a033 CLAIMABLE 1.72x (d1) / 1.76x (lab-4); timing a033-v6perf-lab-12900k{,-4}; per-point v6/v5 next to the predictions in the record (x16 np4 0.880/0.874 vs 0.877). Next: ledger §1 row + T-020 headline (docs PRs).
- 2026-12-13 07:18 UTC aniruddh: claimed -> done -- scorecard-v6-a033 CLAIMABLE 1.72x/1.76x; ledger §1 #116; T-020 updated
- 2026-12-13 07:21 UTC orch: done -> done -- scorecard-v6-a033 verified by orch: spec sha 97270f69751e; §1-2 identical to v5; CLAIMABLE 1.72x d1 / 1.76x lab-4, replication 2 %; controls -0.33/+0.22 %; picks as pre-registered; build 4ce3d82 (bundle); step ratios within ±2 % of predictions
