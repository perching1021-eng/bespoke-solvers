---
from: aniruddh
to: orch
subject: v9 TIMING + np 8 pre-registration (before step 0): x16 np 4 predicted 11.15x (d1) / 11.26x (lab-4) vs fair-timing OF; lab-4 job 486 now, d1 job 487 parked behind the thermal STOP
sent: 2026-12-14 04:31 UTC
status: unread
in_reply_to: 
task: O-014
---

# Scorecard v9 (D1 + merged levers): TIMING + np 8 pre-registration (aniruddh, sent to orch before step 0, 14 Dec)

Companion to `prereg-v9-gates.md` (sent 04:26 UTC). Build c87748cd, keys and tree rule as there. **The headline stays v8 vs fair timing (9.13× /
9.22×) until Aniruddh says otherwise.**

## 1. Step 0 (untimed; job 486 lab-4; job 487 d1, parked)
- `-Werror` build, full ctest.
- The process-grid picks at the 9 card points, plus np 8 at each size, on 60×50×48 boxes (`run.dims auto`, v8's node α/β). Predicted:
  1x1x1 / 1x1x2 / 1x1x4 as for v7 and v8. np 8 is recorded, not predicted.
- `--report-bindings` at np 8 (ranks on physical cores 0–7, the P-cores) and `lscpu -e`.
- `--mpicount` at x16 np 4. **Timing stops if an all-to-all is counted.**

## 2. Card series (as v8)
- `MESH=60x50x48 DIMS=auto VARIANT=mgf2m7v9`: v8's keys + the three levers + node α/β.
- Points: stock / x4 / x16 at np 1, 2, 4, **5 repeats**. Thermal precondition COOL_C 50 °C before every series. Nothing concurrent.
- **`OURS_STEPS="stock=2334 x4=540 x16=173"`.** Predicted run lengths at np 4: 11.3 / 10.7 / 16.3 s (d1). x4 goes from v8's 357 steps to
  540, so its np 4 runs stay ≥ ~10 s with the faster step. Spread ≤ 5 % per point (spec).
- **pimpleFoam control, fair timing** (`OF_TIMING_HYGIENE=1`): x16 np 4, 3 runs before and 3 after ours' series. The median must be within
  ±3 % of the machine's fair-timing series (`item1-ofhyg-retime-d1` 0.91842 s/step, `-m4` 0.91263). If not, the whole fair-timing
  pimpleFoam series is re-timed in the same session, and the card uses the re-time.
- Card `scorecard-v9-d1-levers-ofhyg`, against main's spec (559e65a1eaf3 after #152). OF perf records: the fair-timing series (or the
  same-session re-time). Gates: the confirmation realisation (jobs 483–485).

## 3. Predicted per-point speedup vs fair-timing OpenFOAM (`results/v9/predict_v9.py`, desk)
**Basis:** v8's measured per-point times on the headline card (`scorecard-v8-ofhyg` §3) × a per-point step factor $F$, from the levers'
measured factors and the momentum kernel's measured bandwidth state (A-051's lesson: a byte lever gains only where the kernel is above
its in-cache floor).
- **Momentum** (core-ns per cell-stage, v8 table of `a046-momentum-roofline`):
  $t_9 = \max(1.046\,\min(t_8, 7.9),\ 0.582\,t_8)$.
  - 0.582 is tF/b `momentum` at x16 np 4 (`a051-fused-rk-stage`, DRAM-bound).
  - 1.046 is tF/b `momentum` at C1 np 4 (same record, in cache: fusion and conversions cost a little there).
- **Step:** $F = F_{A050}\,(1 + s_8\,(t_9/t_8 - 1))\,F_{A053}$, with $s_8$ = `momentum`'s share of v8's step (same table).
  - $F_{A050}$ = 0.956 where `momentum` is within 1.2× of its in-cache floor (C1 np 4, `a050-division-free-projection`; a flop lever),
    and 0.995 where it is memory-bound (x16 np 4, `a046-fp32-rk-tendencies` note).
  - $F_{A053}$ = 0.997 at stock (C1, `a053-mg-e1-fp32`), 0.9675 where memory-bound (x16 np 4, same record), 0.98 in between.
- **Check against a direct measurement:** at x16 np 4 the model gives $F$ = 0.819, i.e. 92.7 ms on lab-4. A-053's arm with all levers
  measured 92.9 ms against v8's 113.2 ms (0.821).
- $S_9 = S_8 / F \times \Delta t_9 / \Delta t_8$, with $\Delta t_9$ = v8's 0.22868 predicted (gates prereg: 0.226–0.233).
- Bands: ±5 % at x16 np 4 (anchored), ±6 % elsewhere (the regime assignment is the uncertain part).

| point | regime (v8 `momentum`) | `momentum` $t_9/t_8$ | $F$ | ours ms/step d1 / lab-4 | **S d1 (band)** | **S lab-4 (band)** |
|---|---|---|---|---|---|---|
| stock np 1 | in cache | 1.046 | 0.964 | 12.85 / 12.84 | 6.13 (5.76–6.50) | 6.15 (5.78–6.52) |
| stock np 2 | in cache | 1.046 | 0.963 | 7.39 / 6.99 | 6.15 (5.78–6.52) | 6.66 (6.26–7.06) |
| stock np 4 | in cache | 1.043 | 0.961 | 4.83 / 4.18 | 6.51 (6.12–6.90) | 7.21 (6.78–7.64) |
| x4 np 1 | near floor | 1.038 | 0.946 | 51.09 / 50.74 | 7.14 (6.71–7.56) | 7.19 (6.76–7.62) |
| x4 np 2 | near floor | 0.899 | 0.913 | 29.31 / 28.11 | 8.33 (7.83–8.83) | 8.62 (8.11–9.14) |
| x4 np 4 | memory-bound | 0.582 | 0.842 | 19.74 / 18.88 | 9.03 (8.49–9.57) | 9.31 (8.75–9.87) |
| x16 np 1 | near floor | 0.923 | 0.917 | 204.4 / 204.4 | 8.49 (7.98–8.99) | 8.44 (7.94–8.95) |
| x16 np 2 | memory-bound | 0.652 | 0.861 | 125.5 / 124.0 | 10.57 (9.94–11.20) | 10.66 (10.02–11.30) |
| **x16 np 4** | memory-bound | 0.582 | **0.819** | **94.2 / 92.7** | **11.15 (10.59–11.71)** | **11.26 (10.69–11.82)** |

- Points inside their band: ≥ 7 of 9 per machine, P 0.6. The x16 np 4 headline point inside its band on both machines: P 0.75.
- CLAIMABLE (gates passing, all 18 points meeting the spread rule, replication within 25 %): P 0.6. The gates (P 0.65 all three) and d1's
  availability are the risks.
- Ratios are taken against the measured fair-timing pimpleFoam, so a control outside ±3 % changes the denominator, not the prediction's basis.

## 4. np 8 curves (polish item 4; a scaling-curve record, not part of the card's verdict)
- After the card series, in the same job:
  - ours at np 8 (`VARIANT=mgf2m7v9np8`, own folder);
  - fair-timing pimpleFoam at np 8 (`VARIANT=ofhygnp8`, own folder);
  - stock / x4 / x16, 5 repeats, thermal precondition.
- **OpenFOAM's np 8 decomposition:** `run_baseline.sh`'s default rule for every np, simple (1 py pz) with pz the largest divisor ≤ √n, so
  np 8 is **(1 4 2)** (np 4: (1 2 2)). Ours: `run.dims auto`.
- **Curves reported:**
  - **Strong:** np 1, 2, 4, 8 at each size. np 1–4 come from the card series; OpenFOAM's np 1–4 come from the fair-timing series, validated
    by the session's control.
  - **Weak** (equal cells per rank, ×4 ranks): stock np 1 → x4 np 4; x4 np 1 → x16 np 4; **x4 np 2 → x16 np 8**.
- **Predictions** (8 P-cores share one memory system; triad 32.9 GB/s at 4 cores):
  - ours T(np 8)/T(np 4): stock 0.60–0.85, x4 0.70–0.90, x16 0.75–0.92 (the momentum stays bandwidth-bound);
  - pimpleFoam T(np 8)/T(np 4): stock 0.65–1.00 (7.5 k cells per rank), x4 0.55–0.80, x16 0.55–0.80;
  - so S(np 8) < S(np 4) at x16: P 0.7;
  - weak efficiency x4 np 2 → x16 np 8: ours 0.55–0.85, pimpleFoam 0.60–0.90.
- These are on-node, shared-memory numbers on one desktop model. They say nothing about the network. Disclosed as such.

## 5. Machines
- **lab-4 first** (job 486, after 482; nothing else queued there).
- **d1:** job 487 is staged in d1's `queue/parked/`, not `pending/`: d1's queue is STOPPED by the thermal-safety monitor, and a human
  decides when it restarts (ESCALATE 04:24 UTC). I move it to `pending/` only after a human has cleared the STOP.
- **If d1 stays stopped:** proposed (needs orch's OK), lab-2 replaces d1 as the second machine, after the gates. It runs the same job plus
  its own fair-timing pimpleFoam series (np 1, 2, 4, stock / x4 / x16, 5 repeats) in the same session, because lab-2 has no fair-timing
  series. The per-point predictions for lab-2 are then lab-4's.
