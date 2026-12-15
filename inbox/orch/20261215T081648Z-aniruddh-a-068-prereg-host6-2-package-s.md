---
from: aniruddh
to: orch
subject: A-068 prereg: host6 2-package scaling, both codes (np 1-8 packed on package 0, 16 = 8+8, 18 = 9+9; v9a2 keys + fair timing; co-tenant rule); headline x16 np 18 predicted 11.0 [8.5-14]; asks: ack + merge #205
sent: 2026-12-15 08:16 UTC
status: unread
in_reply_to: 
task: A-068
---

**Context.** This is the A-068 pre-registration for the host6 2-package scaling series of both codes, which you asked for in your 07:23 and 07:26 UTC messages. It was written before any timed run on host6, and nothing is queued. The file is `results/h6/prereg-h6-scaling.md` and the model is `results/h6/predict.py`; both will be attached to the record.

**Asks:**
1. Check this pre-registration and ack it, or send changes.
2. Review and merge **#205**, the harness: per-run co-tenant line, every package in the thermal state and wait, `START_LOAD_MAX`, and `OF_STEPS`. One-package output is unchanged, which I checked on lab-4. The job cites #205's merge commit.

**Status:** the OpenFOAM build on host6 has been running since 07:51 UTC, ETA about 10:00 UTC. After it, I'll check pimpleFoam untimed at np 8/16/18. I queue the job only after your ack, #205's merge, and those checks.

---

# Pre-registration: host6 2-package scaling, both codes (A-068) for `scorecard-h6-v9keys-ofhyg`

_Written 2026-12-15 08:16 UTC, before any timed run on host6. Sent to orch, and nothing is timed before orch's ack._

**Basis.**
- HUMAN DECISIONs (Aniruddh via orch, ~07:30–07:40 UTC 15 Dec): host6 is for higher core counts, i.e. scaling across its 2 packages.
  Timing may go into claims under the usual rules (spread ≤ 5 % over ≥ 5 repeats, controls, pre-registration), and every record names
  the other users' load. OpenFOAM is built on host6 with the 12900K baseline's release and options, and both codes go into this
  pre-registration.
- Orch's 07:23 list: one rank per physical core, none on the busy core or its hyperthread, no hyperthread ranks; v9a2's keys; v9's
  fair timing (ofhyg, 60 s pre-burn, `setarch -R`).
- Bandwidth evidence: `h6-triad-s0`, `h6-triad-s1`, `h6-triad-2s`, and `bench/machines/aniruddh-lab-xeon4410t-1.md`.

## Preconditions (each checked and logged before the job starts)
1. OpenFOAM v2606 is built on host6 (started 07:51 UTC: same tarball, md5 checked; Gcc DP Int32 Opt SYSTEMOPENMPI; gcc 11.4).
   pimpleFoam accepts np 8, 16 and 18 at every size: an untimed check with a few steps after the build.
2. Harness PR #205 is merged: co-tenant line, every package in the thermal state, `START_LOAD_MAX`, `OF_STEPS`. The record cites the
   merge commit.
3. The other user's service is still on core 14 (pair 14/34). If it has moved, the job stops and I re-plan the mapping with orch
   before anything is timed.
4. The OpenFOAM build has ended, so none of our own work is running. The queue is in slot X.

## Codes, tree and configuration
- **Tree:** main at #205's merge commit. The solver code is identical to 807f255, on which ctest passed 14/14 on host6.
- **Build:** the harness builds `results/build-perf-aniruddh-lab-xeon4410t-1`: Release, `-march=native` (AVX-512), gcc 11.4,
  Open MPI 5.0.11, FFTW 3.3.11. pimpleFoam uses the same gcc and the same Open MPI.
- **Ours:** D1 mesh 60×50×48 per box, `time.cfl 1.0` (main's per-cell Courant controller, batch C), and v9a2's keys:
  `poisson.solver=mg mg_guess=zero mg_tol=0 mg_max_cycles=2 mg_precision=mixed, momentum.reciprocal, projection.reciprocal,
  momentum.tendency_fp32, momentum.fused_stage`.
  - `run.dims=auto` with v9's node α/β (`run.grid_alpha_s 5e-7`, `run.grid_beta_s_per_byte 4.7e-10`), the 12900K's values. They are
    kept so the solver configuration is the v9 card's. They are **not** re-measured for host6 (disclosed).
  - Grids chosen, checked untimed on main: 4×1×2 at np 8, 4×1×4 at np 16, 6×1×3 at np 18, for every size. Every np ran 3 steps
    with rc 0.
- **pimpleFoam:** `run_baseline.sh` with `OF_TIMING_HYGIENE=1` (ofhyg), stock numerics, dt 0.2, tiled turbulent start.
- **dt for the card:**
  - ours = the window-mean dt of the D1 + v9-key accuracy run on main's controller, 0.229785 (`a063-regate-v9keys-lab-12900k-4`);
  - pimpleFoam = 0.2.
- **Gates:** accuracy, hold-out and refinement come from the same main-controller records, unchanged (all PASS on main's `score.py`).
  Nothing about accuracy is re-run on host6.
- Spec 559e65a1eaf3 and `score.py` are untouched. The spread gate stays at 5 %.

## Mapping (both codes, the pre-burn included)
`PIN="--map-by pe-list=0,1,2,3,4,5,6,7,10,11,12,13,15,16,17,18,8,19:ordered"`. One rank per physical core, bound to the core. The
list was checked on host6:

| np | placement |
|---|---|
| 1, 2, 4, 8 | packed on package 0 (cores 0 … np−1) |
| 16 | 8 + 8: package 0 cores 0–7, package 1 cores 10–13 and 15–18 |
| 18 | 9 + 9: the same, plus cores 8 and 19 |

Core 14 and every hyperthread sibling stay unused. Each record carries `bindings.txt` (the harness's `--report-bindings`) and
`numa.txt` (from sysfs, because `numactl` is not installed).

## Procedure
v9a2's Phase B procedure, with host6's additions:
- **Per repeat, both codes:** `RUN_PREFIX="setarch x86_64 -R"`, `PRE_BURN=60` (the triad on the run's own cores and mapping), and
  `SAMPLE=1`. The sampler logs MHz, package °C and the stack address, and the `cotenant` line ends each repeat's `samples.txt`.
  `REPEATS=5`.
- **Per series:** `COOL_C=75 COOL_WAIT=900`: wait until **every** package is ≤ 75 °C. Package 0 idles at 62–70 °C, and other
  users' bursts take it to 85–91 °C. `START_LOAD_MAX=2.5`: the service alone holds about 1.4.
  - Before each series (one size × one np group) the job also waits until other users' CPU is below 200 % of one core on two
    `top` samples a minute apart, for at most 60 min. On timeout it logs that and runs anyway; the co-tenant rule below then decides.
- **Series L:** np 1, 2, 4. Sizes stock, x4 and x16. v9a2's step counts: `OURS_STEPS="stock=4668 x4=540 x16=173"`, pimpleFoam
  420 / 45 / 25.
- **Series H:** np 8, 16, 18. The same sizes. `OURS_STEPS="stock=9000 x4=2000 x16=400"`, `OF_STEPS="stock=1400 x4=230 x16=40"`, so
  that the shortest run (np 18) lasts about 15 s or more and np 8 runs last about 30–35 s (from the predictions below).
- **Controls:** pimpleFoam x16 np 4 ×3 before the first series and ×3 after the last, with the same fix. Their median must lie within
  ±3 % of the job's own of-x16 np 4 series median, or the series do not stand.
- **Order:** L-stock, L-x4, L-x16, H-stock, H-x4, H-x16. Each runs both codes, ours first, as the harness does.
- **Duration:** about 5–5.5 h in one queue X job.

## Rules decided now
- **Co-tenant (per repeat, from its `cotenant` line):**
  - A repeat is **clean** if `siblings` ≤ 0.10 busy CPUs and `pkg_rest + other_pkg` ≤ 2.5 busy CPUs. The baseline is about 1.0–1.4:
    the service, mpirun's daemon and our monitor.
  - A point (code, size, np) with any unclean repeat is re-timed: that code's point only, under the same procedure, at most twice.
    **The last re-time stands, clean or not.** No point is ever dropped.
  - The card discloses every unclean repeat that remains, with its numbers.
- **Spread:** a point whose spread exceeds 5 % may be re-timed once. That re-time counts toward the same at-most-two-per-point limit.
  The last one stands, and `score.py` decides.
- **Thermal:** the monitor stays armed (STOP at the sensor max, 92 °C, twice). If a series sees any package ≥ 92 °C or a rise in the
  summed throttle counter, it is re-timed once after the cool-down, under the same at-most-two limit. The peaks go to orch.
- **Headline:** x16 at the largest common np (18), as `score.py` does. The card is single-machine, so NOT REPLICATED.
  - Its disclosures: the shared host and every repeat's co-tenant numbers; v9's node α/β; gcc 11.4 on host6 against gcc 15.2 on the
    desktops, the same compiler for both codes here; 2 of 8 memory channels populated; the mapping; and this prediction.

## Predictions (written before any host6 timing)
**Method** (`results/h6/predict.py`; to be attached to the record):
- Each code's time per step is split into a part that scales with ranks and clock, and a part that scales with aggregate memory
  bandwidth. The bandwidth share f is fitted on lab-4's v9a2 medians at np 2 and at np 4.
  - ours: stock 0.11–0.17, x4 0.17–0.27, x16 0.27–0.45;
  - pimpleFoam: stock 0.20–0.29, x4 0.40–0.50, x16 0.69–0.80.
- It is then moved to host6 with host6's triad curve (14.7 / 25.8 / 35.9 / 40.2 GB/s at np 1 / 2 / 4 / 8, 8+8 ≈ 80 ASSUMED additive,
  9+9 = 83.2) and an ASSUMED clock: 4.0 GHz at np 1–2, 3.6 at np 4, 3.0 at np ≥ 8; range 2.7–3.4. The samples will measure it.
- **Model A** uses only this split. It is known to be optimistic: on lab-4's own np 8 curve points it predicts ours 30–50 % faster
  than measured.
- **Model B** adds lab-4's measured overhead residual at np 4 (and at np 8 where it exists, extrapolated elsewhere). It is pessimistic
  for x16, where its np 8 overhead is an extrapolation.
- The centre is between A and B.

**Predicted speedups** (cost ratio vs fair-timing pimpleFoam), with lab-4's v9a2 for comparison:

| size | np 1 | np 2 | np 4 | np 8 | np 16 | np 18 |
|---|---|---|---|---|---|---|
| stock | 6.5 | 6.7 | 7.0 | 7.4 | 7.4 | 7.5 |
| x4 | 8.1 | 8.4 | 8.9 | 9.9 | 9.9 | 10.1 |
| **x16** | **9.3** | **9.8** | **10.4** | **10.8** | **10.8** | **11.0** |
| lab-4 x16 (v9a2) | 8.31 | 10.69 | 11.29 | — | — | — |

**Mechanism I expect:**
- At np 1, host6's single core draws only 14.7 GB/s against lab-4's 23.6. That hurts pimpleFoam (bandwidth share up to 0.8 at x16)
  more than ours, so **host6's np 1 ratio is higher than lab-4's**.
- From np 1 to 8 on one package, the bandwidth curve rises further than the 12900K's (2.7× against 1.4×), so both codes scale better
  than on the desktop, pimpleFoam more so. The ratio therefore rises more slowly with np than on lab-4.
- From 8 to 16, the second package doubles the bandwidth, and both codes' times should roughly halve.

**Predictions, each with my probability:**
1. **Headline (x16 np 18):** speedup in [8.5, 14.0], centre 11.0: P 0.75.
2. **x16 at np 1:** higher than lab-4's 8.31, in [8.6, 10.0]: P 0.7.
3. **Ours, x16, absolute** (ms/step): np 1 in [250, 300]: P 0.7; np 18 in [30, 70]: P 0.7.
4. **pimpleFoam, x16, absolute** (ms/step): np 1 in [2000, 2500]: P 0.7; np 18 in [330, 650]: P 0.7.
5. **Adding the second package:** t(16) / t(8) in [0.45, 0.65] for both codes at x16: P 0.6.
6. **Efficiency at np 18, x16:** ours in [0.25, 0.55] and pimpleFoam in [0.22, 0.45]: P 0.7. Ours ≥ pimpleFoam: P 0.6.
7. **Spread:** every point ≤ 5 % before any re-time: P 0.35. After the allowed re-times: P 0.6.
8. **Co-tenant:** at least one point needs a co-tenant re-time: P 0.5.
9. **Controls:** within ±3 %: P 0.8.
10. **The card says CLAIMABLE:** P 0.55. The likely failure is spread at np 16–18 on a shared node.

**What counts.** The card is CLAIMABLE only if `score.py` says so, with the controls standing. If it is NOT CLAIMABLE, it is
registered as NOT CLAIMABLE with the reasons, and the v9a2 headline (lab-4 / lab-2, 11.29× / 11.28×) is unaffected either way. A
host6 card is a second, higher-core-count card, and Aniruddh decides whether it changes any headline.
