# v9 attempt 2, Phase B timing on `aniruddh-lab-12900k-4` (job 511): both codes, every series, with Phase A's fixes

**Question.** This record holds the final re-time of every timing series of both codes for `scorecard-v9-d1-levers-ofhyg-a2`.
- Basis: Aniruddh, about 07:05 UTC on 14 Dec, via orch: "diagnose first, then re-time all sizes for both codes on both machines with the fix". This is the final attempt.
- Pre-registration: `job/prereg-phaseB.md`. It was sent to orch at 07:50 UTC and OK'd at 07:53, before queueing.
- This is a timing record, not a speedup claim. A speedup is quoted only from the card.

**Setup.**
- Tree: c87748cd (`wt-v9`, attempt 1's build `results/build-perf-v9`) plus #184 as merged (d44f198c). The patch is `job/v9a2-harness-B.patch`, md5 c4fd5ca3…; the patched bench/ files are byte-identical to main@d44f198c. `job/commit.txt` lists the patched files.
- Keys and node α/β are unchanged from attempt 1. MESH 60×50×48, `DIMS=auto`, P-cores 0–3, 5 repeats.
- OURS_STEPS: stock 4668, x4 540, x16 173. pimpleFoam steps: 420 / 45 / 25, with fair timing (`OF_TIMING_HYGIENE=1`).
- **Fixes, identical for both codes:**
  - `RUN_PREFIX="setarch x86_64 -R"` (ASLR off);
  - `PRE_BURN=60`: `bench/pre_burn.sh`, the triad on the run's cores for 60 s, before every timed repeat;
  - `SAMPLE=1`.
- COOL_C 50 before each series.
- Order: pimpleFoam control pre (x16 np 4 ×3), then the series (ours and pimpleFoam stock, x4, x16 at np 1, 2, 4), then the control post. The controls and the np 8 points are in `v9a2-ctl-np8-lab-12900k-4`.
- Ran 07:54–10:37 UTC, alongside lab-2 job 510; one job per machine.

**Results.** Median time per step in ms, warm-up excluded. Spread is the record's wall spread, the one the gate reads.

| code | size | np | median ms/step | spread % | 5 repeats in order (ms) | steps |
|---|---|---|---|---|---|---|
| ours | stock | 1 | 12.6245 | 0.59 | 12.623, 12.558, 12.632, 12.632, 12.624 | 4668 |
| ours | stock | 2 | 6.8994 | 4.72 | 6.868, 6.892, 6.905, 7.193, 6.899 | 4668 |
| ours | stock | 4 | 4.1293 | 3.27 | 4.163, 4.129, 4.117, 4.253, 4.122 | 4668 |
| ours | x4 | 1 | 49.1770 | 0.28 | 49.159, 49.172, 49.177, 49.302, 49.245 | 540 |
| ours | x4 | 2 | 28.0465 | 0.66 | 27.985, 27.952, 28.140, 28.047, 28.088 | 540 |
| ours | x4 | 4 | 18.5590 | 0.56 | 18.520, 18.559, 18.624, 18.557, 18.603 | 540 |
| ours | x16 | 1 | 205.8808 | 0.42 | 205.798, 205.881, 205.638, 206.163, 206.506 | 173 |
| ours | x16 | 2 | 126.0216 | 2.97 | 129.676, 125.911, 129.570, 126.022, 126.012 | 173 |
| ours | x16 | 4 | 94.3845 | 0.72 | 94.708, 94.030, 94.116, 94.538, 94.385 | 173 |
| pimpleFoam | stock | 1 | 69.9517 | 1.18 | 70.145, 69.662, 69.952, 70.507, 69.710 | 420 |
| pimpleFoam | stock | 2 | 40.9420 | 1.27 | 40.676, 40.966, 40.652, 40.942, 41.184 | 420 |
| pimpleFoam | stock | 4 | 26.8357 | 1.06 | 26.691, 26.981, 26.836, 26.812, 26.884 | 420 |
| pimpleFoam | x4 | 1 | 324.3590 | 0.45 | 323.846, 324.872, 323.590, 324.359, 325.128 | 45 |
| pimpleFoam | x4 | 2 | 215.8974 | 0.98 | 214.872, 215.641, 215.897, 215.897, 217.949 | 45 |
| pimpleFoam | x4 | 4 | 156.9231 | 0.82 | 156.923, 156.923, 156.154, 155.897, 157.179 | 45 |
| pimpleFoam | x16 | 1 | 1498.9474 | 0.19 | 1499.474, 1503.158, 1498.947, 1497.368, 1498.421 | 25 |
| pimpleFoam | x16 | 2 | 1180.0000 | 0.32 | 1180.000, 1180.000, 1180.526, 1183.158, 1175.789 | 25 |
| pimpleFoam | x16 | 4 | 933.1579 | 0.53 | 933.158, 932.632, 937.895, 932.105, 933.158 | 25 |

**Control** (in `v9a2-ctl-np8-lab-12900k-4`): control runs [0.9326, 0.9316, 0.9311, 0.9321, 0.9316, 0.9389] median 0.93184 s/step vs this job's series 0.93316: -0.14 % -> SERIES STANDS

**Checks** (`job/phaseB-checks.txt`, by `job/check_phaseB.py`). Every point passed all of these:
- 5 repeats at the pre-registered step count;
- spread recomputed equal to the record's, and ≤ 5 %;
- every pre-burn ran its full 60 s (`clocks.txt`);
- every sampled line of every repeat showed the timed code's lowest-pid rank at stack 7ffffffdc000 (ASLR off).

The sampler logs one rank per sample. A live check of all 8 ranks during the np 8 runs (10:26 UTC) found every rank at 7ffffffdc000, with personality ADDR_NO_RANDOMIZE.

**Compared with attempt 1** (ours, np 1 / 2 / 4 medians, ms; not claimable, for reference only):
- stock: attempt 1 [12.57, 6.869, 4.14]
- x4: attempt 1 [49.12, 27.9, 18.79]
- x16: attempt 1 [205.1, 125.2, 93.3]
