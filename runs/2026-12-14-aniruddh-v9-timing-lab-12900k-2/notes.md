# v9 timing on `aniruddh-lab-12900k-2` (job 491): lab-2's own fair-timing pimpleFoam series, then ours on 60x50x48 boxes (D1) with the merged levers

**Question.** This is lab-2's part of scorecard v9, `scorecard-v9-d1-levers-ofhyg`:
- its own fair-timing pimpleFoam series (stock / x4 / x16 at np 1, 2, 4; 5 repeats);
- then our solver's time per step at the same points.

lab-2 replaces d1, which was under the thermal STOP; orch approved this at 04:47 UTC on 14 Dec, before any timing result. The pre-registration is `results/v9/prereg-v9-timing.md`, with the lab-2 amendment (stock at 4668 steps), OK'd at 05:32 UTC.

This is a timing record, not a speedup claim.

**Setup.**
- **Build.** c87748cd, the same as the gates and lab-4. ctest: see `job/ctest.log`.
- **pimpleFoam series.** main's harness with `OF_ONLY=1 OF_TIMING_HYGIENE=1`. The series ran first in the job: 05:19:30–05:40:01 UTC.
- **SERIES** for the controls = its x16 np 4 median (the job asserts `of_hygiene` 1).
- **Ours.** `MESH=60x50x48 DIMS=auto OURS_ONLY=1 VARIANT=mgf2m7v9`, `OURS_STEPS` stock=4668, x4=540, x16=173. COOL_C 50, 5 repeats, P-cores 0–3.
- **Keys.** The same as lab-4's.
- **Step 0:** `--mpicount` at x16 np 4 shows no all-to-all calls.

**pimpleFoam, fair timing** (`job/of-series`; median s/step, 5 repeats). Package throttle count was 0 throughout.

| size | np 1 | np 2 | np 4 | spreads % | steps | started (UTC) |
|---|---|---|---|---|---|---|
| stock | 0.069517 | 0.040145 | 0.026618 | 0.44 / 2.30 / 2.76 | 420 | 05:19:30 |
| x4 | 0.31282 | 0.21462 | 0.15462 | 0.47 / 1.09 / 0.42 | 45 | 05:24:47 |
| x16 | 1.52211 | 1.16316 | **0.91737** | 0.22 / 0.29 / 0.58 | 25 | 05:28:27 |

lab-4's fair-timing series has x16 np 4 at 0.91263 s/step, so the two machines agree within 0.5 %.

**pimpleFoam control** (x16 np 4, 3 runs before ours and 3 after, against this series' 0.91737):
- runs [0.9158, 0.9184, 0.9163, 0.9147, 0.9168, 0.9247];
- median 0.91658, −0.09 %, so the series stands.

**Ours** (median ms/step from the solver's `step` timer, warm-up excluded; 5 repeats). ctest: 13 of 13 passed. Package throttle count was 0 throughout.

| size | np | median ms/step | spread % | 5 runs in order (ms) | steps | run wall s | grid |
|---|---|---|---|---|---|---|---|
| stock | 1 | 12.753 | 1.72 | 12.661 / 12.866 / 12.646 / 12.753 / 12.761 | 4668 | 59.0–60.1 | 1x1x1 |
| stock | 2 | 6.918 | 0.59 | 6.917 / 6.915 / 6.951 / 6.950 / 6.910 | 4668 | 32.3–32.5 | 1x1x2 |
| stock | 4 | 4.486 | 4.25 | 4.304 / 4.495 / 4.488 / 4.486 / 4.470 | 4668 | 20.1–21.0 | 1x1x4 |
| x4 | 1 | 49.500 | **5.52** | **51.959** / 49.249 / **51.983** / 49.500 / 49.499 | 540 | 26.6–28.1 | 1x1x1 |
| x4 | 2 | 28.242 | 0.77 | 28.344 / 28.265 / 28.129 / 28.224 / 28.242 | 540 | 15.2–15.3 | 1x1x2 |
| x4 | 4 | 19.519 | 4.65 | 19.124 / 19.298 / 20.043 / 19.627 / 19.519 | 540 | 10.3–10.8 | 1x1x4 |
| x16 | 1 | 205.226 | 0.62 | 204.802 / 204.808 / 205.226 / 205.454 / 206.071 | 173 | 35.6–35.8 | 1x1x1 |
| x16 | 2 | 125.752 | 2.97 | 125.650 / 125.909 / 125.675 / 125.752 / 129.428 | 173 | 21.8–22.5 | 1x1x2 |
| x16 | 4 | 94.607 | 1.42 | 94.067 / 93.949 / 94.607 / 94.817 / 95.314 | 173 | 16.3–16.6 | 1x1x4 |

- **x4 np 1 fails the spec's 5 % spread** (5.52 %), so this point FAILs in the card.
  - Its runs fall in two speed groups: 49.2–49.5 ms and 52.0 ms, about 5 % apart.
  - **Double-checked:** the numbers were recomputed from `run.json`; the wall times (26.6–28.1 s) agree; there are 5 repeats; the spread is (max − min) / median.
  - Stock np 4 shows one fast run, 4.304 ms against 4.47–4.50 ms, but stays inside 5 %.
  - Package throttle count was **0** on lab-2 throughout. So the two speed groups seen on both machines (see `v9-retime-lab-12900k-4`) are not thermal throttling. This is an A-059 finding.

**Machine state:**
- package 37 → 52 °C (stock), 45 → 51 °C (x4), 50 → 52 °C (x16);
- the cool-down to ≤ 50 °C before each series passed.

**Files:**
- `perf-…-mgf2m7v9/`: the records and runs (restart.bin dropped).
- `job/`: the job folder (step 0 `mpc/`, `step0-mpi.txt`, the controls, the verdict, `of-series/`, the grid picks, `lscpu-e.txt`).
- pimpleFoam stdout files over 40 kB are cut to their first 30 and last 60 lines.
