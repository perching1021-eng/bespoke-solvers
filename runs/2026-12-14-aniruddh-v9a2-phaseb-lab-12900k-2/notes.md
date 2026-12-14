# v9 attempt 2, Phase B timing on `aniruddh-lab-12900k-2` (job 510): both codes, every series, with Phase A's fixes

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
- Order: pimpleFoam control pre (x16 np 4 ×3), then the series (ours and pimpleFoam stock, x4, x16 at np 1, 2, 4), then the control post. The controls and the np 8 points are in `v9a2-ctl-np8-lab-12900k-2`.
- Ran 07:54–10:37 UTC, alongside lab-4 job 511; one job per machine.

**Results.** Median time per step in ms, warm-up excluded. Spread is the record's wall spread, the one the gate reads.

| code | size | np | median ms/step | spread % | 5 repeats in order (ms) | steps |
|---|---|---|---|---|---|---|
| ours | stock | 1 | 12.5820 | 0.55 | 12.642, 12.573, 12.580, 12.582, 12.592 | 4668 |
| ours | stock | 2 | 6.9112 | 0.90 | 6.911, 6.931, 6.893, 6.891, 6.953 | 4668 |
| ours | stock | 4 | 4.1470 | 2.21 | 4.220, 4.140, 4.147, 4.128, 4.151 | 4668 |
| ours | x4 | 1 | 49.2769 | 0.45 | 49.277, 49.132, 49.358, 49.309, 49.224 | 540 |
| ours | x4 | 2 | 28.0276 | 0.99 | 28.028, 27.985, 28.008, 28.098, 28.261 | 540 |
| ours | x4 | 4 | 18.7040 | 1.41 | 18.918, 18.693, 18.651, 18.764, 18.704 | 540 |
| ours | x16 | 1 | 205.7056 | 0.40 | 205.706, 205.479, 205.650, 206.230, 206.093 | 173 |
| ours | x16 | 2 | 126.1488 | 0.63 | 125.911, 126.712, 126.222, 126.149, 126.133 | 173 |
| ours | x16 | 4 | 94.4060 | 0.54 | 94.247, 94.406, 94.312, 94.755, 94.553 | 173 |
| pimpleFoam | stock | 1 | 69.6618 | 0.24 | 69.710, 69.589, 69.686, 69.565, 69.662 | 420 |
| pimpleFoam | stock | 2 | 40.6280 | 2.33 | 40.870, 39.903, 40.121, 40.652, 40.628 | 420 |
| pimpleFoam | stock | 4 | 26.9324 | 1.05 | 26.932, 26.908, 26.981, 27.029, 26.787 | 420 |
| pimpleFoam | x4 | 1 | 324.1026 | 0.52 | 324.615, 325.641, 324.103, 323.333, 324.103 | 45 |
| pimpleFoam | x4 | 2 | 215.6410 | 0.49 | 216.154, 215.897, 215.385, 215.128, 215.641 | 45 |
| pimpleFoam | x4 | 4 | 156.6667 | 0.55 | 156.410, 156.667, 156.667, 157.179, 156.667 | 45 |
| pimpleFoam | x16 | 1 | 1499.4737 | 0.07 | 1498.947, 1499.474, 1497.368, 1499.474, 1501.053 | 25 |
| pimpleFoam | x16 | 2 | 1177.8947 | 0.22 | 1178.947, 1174.737, 1177.895, 1180.000, 1176.842 | 25 |
| pimpleFoam | x16 | 4 | 932.6316 | 0.20 | 930.526, 932.105, 932.632, 932.632, 932.632 | 25 |

**Control** (in `v9a2-ctl-np8-lab-12900k-2`): control runs [0.9305, 0.9284, 0.9321, 0.93, 0.9326, 0.9337] median 0.93132 s/step vs this job's series 0.93263: -0.14 % -> SERIES STANDS

**Checks** (`job/phaseB-checks.txt`, by `job/check_phaseB.py`). Every point passed all of these:
- 5 repeats at the pre-registered step count;
- spread recomputed equal to the record's, and ≤ 5 %;
- every pre-burn ran its full 60 s (`clocks.txt`);
- every sampled line of every repeat showed the timed code's lowest-pid rank at stack 7ffffffdc000 (ASLR off).

The sampler logs one rank per sample. A live check of all 8 ranks during the np 8 runs (10:26 UTC) found every rank at 7ffffffdc000, with personality ADDR_NO_RANDOMIZE.

**Compared with attempt 1** (ours, np 1 / 2 / 4 medians, ms; not claimable, for reference only):
- stock: attempt 1 [12.75, 6.917, 4.486]
- x4: attempt 1 [49.5, 28.24, 19.52]
- x16: attempt 1 [205.2, 125.8, 94.61]
