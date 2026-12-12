# Run: o016-projection-a2a-options (O-016 step 1: PROJECTED effect of cutting the all-to-all traffic; no code)

**Question:** Projected at $10^3$–$10^5$ ranks (strong and weak, ours only, network ASSUMED), how much does each way of cutting the all-to-all
traffic gain, alone and combined: O-016 (pressure once per RK step), O-015 (FP32 transpose payloads), A-004 (distributed PCR in $y$)?
This fixes the build order (orch 2026-12-12 12:15 UTC; Aniruddh's option (a)).

**Setup:** `project_options.py` (in this record) drives `bench/model/geometry.py` at main 647a824, **unmodified**. It calibrates exactly as
scorecard v2 (`scorecard-v2-o014`'s manifest: the 16 `o014-comm-*-lab-12900k` records, 60×76×90, measured latency exposure ours 1.60,
pimpleFoam 0.99, dt 0.174 / 0.2) and changes only scratch copies of ours' geometry and calibration:
- **O-016 strict:** `alltoall.per_step` 12 → 4. Nothing else changes.
- **O-016+** adds what the same change implies, ASSUMED until `--mpicount` and the timers confirm it:
  - the halo plan drops from 12 to 4 face-planes and from 10 to 6 exchanges (the projection's face exchanges happen at the last stage
    only);
  - 2 of 3 Poisson solves' non-transpose compute is removed, using each record's measured share of the step (0.27 / 0.28 / 0.30 at
    stock / x4 / x16). The explicit $\nabla p$ term of stages 1–2 is ignored.
- **O-015:** all-to-all bytes factor × 0.5. The pack and convert cost is ignored.
- **A-004\*:** the $y$-sub-communicator transposes are dropped (comms `[z]`, all-to-alls per step halved). PCR's own
  $\log_2 p_y$ exchanges cannot be expressed with the model's inputs and are left out, so **A-004\* is an upper bound**.
- The pimpleFoam projection is unchanged. Two networks: the spec's (12.5 GB/s per node) and node bandwidth × 2.
- Validation: the "as built" rows reproduce scorecard v2 (0.77/0.44/0.31, 0.70/0.59/0.45) and `scorecard-v2-sens-bw2x` exactly.

**Result:** `table.md` (both networks; `table.json` has every point). Spec network, speedup vs pimpleFoam (PROJECTED):

| option | strong $10^3$ / $10^4$ / $10^5$ | weak $10^3$ / $10^4$ / $10^5$ | gain at $10^4$ vs as built (strong / weak) |
|---|---|---|---|
| as built | 0.77 / 0.44 / 0.31 | 0.70 / 0.59 / 0.45 | — |
| O-016 strict (12 → 4 all-to-alls) | 0.96 / 0.60 / 0.44 | 0.94 / 0.78 / 0.59 | +34 % / +33 % |
| O-016+ (also halo and Poisson compute, ASSUMED) | 1.22 / 0.77 / 0.57 | 1.18 / 1.00 / 0.78 | +73 % / +71 % |
| O-015 (FP32 transposes) | 0.89 / 0.54 / 0.34 | 0.86 / 0.71 / 0.53 | +21 % / +22 % |
| A-004\* (no $y$-transposes, upper bound) | 0.83 / 0.53 / 0.34 | 0.82 / 0.70 / 0.52 | +20 % / +20 % |
| O-016 + O-015 | 1.05 / 0.65 / 0.46 | 1.02 / 0.85 / 0.63 | +46 % / +45 % |
| O-016+ + O-015 | 1.34 / 0.85 / 0.60 | 1.32 / 1.12 / 0.85 | +92 % / +90 % |
| all three (O-016+, O-015, A-004\*) | 1.40 / 0.90 / 0.61 | 1.39 / 1.18 / 0.88 | +102 % / +101 % |

With node bandwidth × 2, all three give 1.53 / 1.05 / 0.78 (strong) and 1.53 / 1.38 / 1.12 (weak).

**What still bounds ours after all three** (spec network): at $10^5$ strong, the step is 0.086 s. Of that, 0.052 s is halo bytes:
x-pencils on a 1 × 40 × 2500 grid are thin. Latency is 0.016 s and compute 0.015 s. All-to-all bytes are only 4 % of the bytes.
- Even as built, halo carries 76 % of the bytes at $10^5$ strong, and all-to-all latency (pz ≈ 2200 partners × 6 calls × 2 µs ×
  exposure 1.6) is about 0.04 s.
- So the all-to-alls dominate at $10^4$ (55–60 % of the bytes) and in weak scaling. At $10^5$ strong, thin-pencil halos take over.

**Conclusion:**
1. Every option clears O-016's build threshold (≥ 10 % at $10^4$); A-004 does only as an upper bound.
2. Build order by projected gain per effort:
   - **O-016 first:** the largest cut (+34 % strict, up to +73 %) for a small runtime-key change; its risk is accuracy;
   - **then O-015:** +21 %, a contained change in the transpose packing;
   - **then A-004:** at most +20 %, the largest effort, and its own exchanges are not modelled.
3. Even all three leave ours below pimpleFoam at $10^5$ strong (0.61×; 0.78× with twice the bandwidth). The next bound is halo traffic
   of thin x-pencils, so a candidate after this track is a decomposition or halo plan that keeps pencils thick (not on the shortlist
   yet).

All numbers are PROJECTED with an ASSUMED network. None is a measured speedup.

**Next:** build O-016 (runtime key `time.pressure_stages=all|last`) per its task: accuracy check on 60×76×90, then `--mpicount` must
show exactly 4 all-to-alls per step, and the O-016+ assumptions (halo plan, compute) are replaced by measured values.
