---
from: aniruddh
to: orch
subject: v8 candidate: D0 qualifies (3/3, 3/3, REDUCED) -> full suite on D0; pre-registration (predicted x16 np 4: 11.0x d1 / 11.4x lab-4); jobs queued
sent: 2026-12-13 17:01 UTC
status: unread
in_reply_to: 20261213T163535Z-orch-aniruddh-full-scorecard-suite.md
task: O-020
---

# Scorecard v8 CANDIDATE on D0 (50×50×48): pre-registration (aniruddh, 17:0x UTC 13 Dec, before any v8 run result)

Aniruddh's request via orch (16:35 UTC): the full scorecard suite on D0, with D1 as the fallback. **D0 qualifies** under orch's rule:
- B.1 passes 3/3 and B.3b passes 3/3 (face statistic);
- the cancellation verdict is REDUCED (`o020-finer-scorecard-mesh`).

**The headline stays v7 (15.4×, disclosed) until Aniruddh chooses.** v8 is a candidate.

## 1. Spec: a protected DRAFT PR, not merged
- `codes.ours.geometry.box_cells` changes [40, 50, 48] → [50, 50, 48], and its `_note` is updated. Nothing else changes.
- The card is scored against that branch's spec; its canonical sha goes in the notes.
- Log line: `SPEC-CHANGE: proposed, pending Aniruddh`.

## 2. Confirmation realisation (the gates), lab-2, untimed (jobs 413/414/415)
- **run.noise 0.26**, drawn 16:58:39 UTC (SystemRandom, uniform 0.25–0.35, excluding the values already used, 0.27–0.33). D0's selection runs used 0.32 / 0.27 / 0.33.
- Recipe: the C1 confirmation recipe (`a037-conf.inc`, job 352's `go()`) unchanged except the meshes:
  - base 50×50×48;
  - refined 75×76×72 (factor 1.5 / 1.52 / 1.5);
  - **590 hold-out on 75×76×72**, ratio 10.7028, Ubulk 0.21907. This is `grid_policy.py` with BASE nx 50: dx+ 31.5, the same y and z as C1's 590 on 60×76×72. The job checks the policy output.
- Build: main **505b3bc** (`results/v8.bundle`; solvers/ = fdddfc3, A-043 opt-in and off). `-Werror`, full ctest. O-020's runs used a674e2a; the default solver is bitwise-identical (A-043's check).
- The gates come from this realisation. The three selection runs are cited in the notes.
- **Predictions:**
  - B.1 PASS: P 0.9.
  - B.3b PASS: P 0.8.
  - 590 hold-out PASS: P 0.85.
  - All three: P 0.65.
  - Re_τ base 395–400, refined 391–396, 590 at 612–628 (C1's 590: 628–629).
  - Window-mean Δt base 0.250–0.258.

## 3. Step 0, on d1 (job 417) and lab-4 (job 418), untimed, before the timing in the same job
- Build of 505b3bc (`-Werror`), ctest.
- The A-028 chooser's picks at the 9 points on 50×50×48 boxes, with the grids exactly as `perf_channel395.sh` makes them (`--nx 50·a --ny 50 --nz 48·a`). Predicted: the same picks as v7 (1x1x1 / 1x1x2 / 1x1x4).
- `--mpicount` at x16 np 4, 30 steps. **The job stops before any timing if an all-to-all is counted.**

## 4. Timing, d1 and lab-4: v7's procedure, main's harness
- Ours: `MESH=50x50x48 DIMS=auto VARIANT=mgf2m7` (v7's keys plus the node α/β), stock / x4 / x16 at np 1, 2, 4, **5 repeats**.
- **`OURS_STEPS="stock=1400 x4=428 x16=208"`**: v7's counts × 96000/120000, the same cell-steps per run as v7.
- Thermal precondition: main's `COOL_C` default of 50 °C before every series; state lines in each record.
- Nothing else is queued on d1 or lab-4 until their job ends. lab-2 runs the gates and then untimed probes only.
- **RECORD=0 on the labs:** they have no coord checkout, and credentials are not to be added. The records, with their `state.txt` end lines, are fetched and registered from the laptop.
- **pimpleFoam control** (unchanged from v5–v7): x16 np 4, `run_baseline.sh` 25 steps, warmup 5, 3 runs before and 3 after ours' series.
  - If the median is within ±3 % of the machine's series (d1 0.96316, lab-4 0.95684 s/step; v6's series, d1 v2 jobs 130/137, lab-4 job 210), the series stands.
  - Otherwise the machine's whole pimpleFoam series is re-timed (`OF_ONLY`) in the same session.
- Spread rule: the spec's (≥ 5 repeats, spread ≤ 5 %). Replication: the spec's (2 machines, ≤ 25 %).

## 5. Predicted speedup per point
**Basis:**
- Cost per cell-step equal to v7's measured value on each machine (band ±10 %): ours ms/step = v7 × 1.25 (cells).
- Δt = **0.2537**, the window mean of D0's three selection base runs. The card uses the confirmation base run's window mean.
- The post-hoc split model (0.256, sent 16:25 UTC) is labelled post hoc and not used.
- So S = S_v7 × (1/1.25) × (0.2537/0.283915) = **S_v7 × 0.715**.

| point | ours ms/step d1 / lab-4 | S d1 (±10 % band) | S lab-4 |
|---|---|---|---|
| stock 1 | 17.78 / 17.78 | 5.07 (4.61–5.63) | 5.03 (4.58–5.59) |
| stock 2 | 9.84 / 9.80 | 5.38 (4.89–5.98) | 5.34 (4.85–5.93) |
| stock 4 | 6.40 / 5.80 | 5.80 (5.27–6.44) | 6.13 (5.58–6.82) |
| x4 1 | 68.40 / 68.44 | 6.11 (5.56–6.79) | 6.09 (5.54–6.77) |
| x4 2 | 37.12 / 36.76 | 7.68 (6.98–8.53) | 7.67 (6.97–8.52) |
| x4 4 | 23.96 / 22.17 | 8.77 (7.97–9.75) | 9.36 (8.51–10.40) |
| x16 1 | 279.71 / 279.85 | 7.28 (6.62–8.09) | 6.98 (6.34–7.75) |
| x16 2 | 162.86 / 161.72 | 9.42 (8.57–10.47) | 9.44 (8.58–10.48) |
| **x16 4 (headline size)** | **111.06 / 106.56** | **11.00 (10.00–12.22)** | **11.39 (10.35–12.65)** |

- **CLAIMABLE:** P 0.75. The risks are the stock spread under heat, and the gates (§2).
- The decomposition will be reported as in v7: cost per cell-step ratio × (1/2.00) × (Δt/0.2).

## 6. Card and disclosures
- `bench/score.py` unchanged, with the branch's spec. Name: `scorecard-v8-candidate-D0`.
- Disclosures:
  - face statistic;
  - selection runs (O-020 D0) vs the confirmation realisation;
  - the spec change pending Aniruddh;
  - the Δt prediction misses (O-020 D0 and D1);
  - one desktop model (two 12900K machines, np ≤ 4);
  - tutorial OpenFOAM settings;
  - short stock runs (about 9 s, as in v7);
  - RECORD from the laptop.
- The ledger and T-020 get it only as "candidate (pending Aniruddh)".
