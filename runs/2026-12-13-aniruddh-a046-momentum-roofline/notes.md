# A-046 step 1: roofline of `momentum`. With A-049's key on it is **DRAM-bandwidth-bound at x16 on 4 cores** (and in-cache compute-bound at stock). Step 1 SURVIVES

**Question (task A-046, step 1, no code):** is `momentum` (`Channel::rhs` + the RK update) compute-bound, bandwidth-bound or neither? Kill:
neither, so that FP32 state would gain < 15 % of its time. This also tests tonight's untested hypothesis from the v8 candidate card
(`scorecard-v8-candidate-d1-recip`, disclosure 10): A-049's step factor (0.777 at C1 np 4) did not hold at x16 np 4.

**Method.** No new runs. Timers from two registered timing records on lab-4 (same machine, same harness, 5 repeats per point):
`a036-v7perf-lab-12900k-4` (v7, 40×50×48 boxes, key off) and `v8d1-timing-lab-12900k-4` (v8 candidate, 60×50×48 boxes, `momentum.reciprocal`
on). Machine: triad 23.6 / 25.7 / 32.9 GB/s on 1 / 2 / 4 P-cores (`t008-triad-lab-12900k-4`, `bench/machines/aniruddh-lab-12900k-4.md`).
`roofline.py` computes the table (median of 5 runs; ns per cell per RK stage, 3 stages per step).

**Bytes per cell per stage, counted from the code** (`channel_rhs.cpp`, `Channel::step` in `channel.cpp`), compulsory DRAM traffic with the
stencil neighbours reused from cache (3 planes × 4 fields ≈ 1.2 MB per rank at x16 np 4, inside L2 + L3):
- `rhs`: read u, v, w, ν (32 B); write R_new ×3 (24 B) + write-allocate (24 B) → 80 B.
- RK update: read u, v, w, R_new ×3, R_old ×3, p (80 B); write u, v, w (24 B) → 104 B.
- Total ≈ **184 B**, an upper bound. x16 np 2 implies 113 % of triad at 184 B, so the effective traffic there is ≤ ~162 B, e.g. write-allocate
  partly avoided or some reuse in L3.

| run | size | np | momentum ms/step | share | core-ns per cell-stage | implied GB/s at 184 B |
|---|---|---|---|---|---|---|
| v7, key off | stock | 1 | 6.29 | 0.442 | 21.84 | 8.4 |
| v7, key off | stock | 2 | 3.13 | 0.399 | 21.76 | 16.9 |
| v7, key off | stock | 4 | 1.61 | 0.348 | 22.39 | 32.9 |
| v7, key off | x4 | 1 | 25.25 | 0.461 | 21.92 | 8.4 |
| v7, key off | x4 | 2 | 13.00 | 0.442 | 22.58 | 16.3 |
| v7, key off | x4 | 4 | 7.44 | 0.419 | 25.82 | 28.5 |
| v7, key off | x16 | 1 | 103.78 | 0.464 | 22.52 | 8.2 |
| v7, key off | x16 | 2 | 56.70 | 0.438 | 24.61 | 15.0 |
| v7, key off | x16 | 4 | 34.12 | 0.400 | 29.62 | 24.8 |
| v8 candidate, key on | stock | 1 | 3.26 | 0.245 | 7.55 | 24.4 |
| v8 candidate, key on | stock | 2 | 1.65 | 0.226 | 7.63 | 48.2 |
| v8 candidate, key on | stock | 4 | 0.85 | 0.196 | 7.92 | 93.0 |
| v8 candidate, key on | x4 | 1 | 13.75 | 0.256 | 7.96 | 23.1 |
| v8 candidate, key on | x4 | 2 | 7.94 | 0.258 | 9.19 | 40.0 |
| v8 candidate, key on | x4 | 4 | 6.76 | 0.300 | 15.65 | 47.0 |
| v8 candidate, key on | x16 | 1 | 61.85 | 0.278 | 8.95 | 20.6 |
| v8 candidate, key on | x16 | 2 | 43.77 | 0.304 | 12.67 | 29.1 |
| v8 candidate, key on | x16 | 4 | 40.29 | 0.357 | 23.32 | 31.6 |

**Reading.**
- **Key off (v7):** 22–30 core-ns per cell-stage whatever the size and core count: the 48 divisions (A-049's finding). Only x16 np 4 creeps up
  (29.6), toward the memory roof.
- **Key on, in cache (stock, x4 np 1):** a floor of 7.6–8.0 core-ns. The implied "GB/s" above the machine's triad at stock np 2/4 means
  the data are cache-resident there (144 k cells per box × ~20 arrays ≈ 23 MB < 30 MB L3).
- **Key on, out of cache (x16):** 8.95 → 12.7 → **23.3** core-ns at np 1 → 2 → 4, i.e. 3× the in-cache floor at np 4. The implied traffic is
  31.6 GB/s at 184 B (≥ ~27 GB/s at 162 B) against 32.9 GB/s triad: **84–96 % of the measured bandwidth.** `momentum` at x16 np 4 is
  DRAM-bound. It is 0.357 of the step there, against 0.16 in cache (job 407).
- **This explains the v8 candidate's miss at x16 np 4** (disclosure 10): A-049 removes the division bound, and at x16 on 4 cores the kernel
  then meets the DRAM roof. Its core-ns fell only 29.6 → 23.3 (−21 %) there, against −60 % at x16 np 1 and −65 % at C1 np 4.
  (v7's and v8's boxes differ, 40 vs 60 rows; the per-cell comparison is close but not exact.)
- **For A-046:** step 1 **SURVIVES**. Halving the bytes (FP32 state) acts directly on the bound at the headline point. If the traffic halves,
  `momentum` at x16 np 4 drops by up to ~50 %, i.e. step up to −18 % (0.357 share), plus the halo/SGS bytes. In cache (stock) the gain would be
  SIMD width only. At the target scale the weak-scaling block is out of cache (v8c: 1.64 M cells per rank), so the bandwidth bound is the
  relevant one there too (CLAUDE.md rule 10: the bound, not the laptop).
- **Cheapest next slice (not run):** FP32 RK tendencies only (R_new, R_old stored as float; U, p, ν stay FP64). That removes 48 of the 184 B
  (26 %): `momentum` at x16 np 4 −20 to −26 %, step −7 to −9 %. The accuracy risk is a 6e-8 relative error in each increment
  Δt·R, i.e. ~1e-10 of U per step. Opt-in, judged by A-044's rule.

**Not a claim:** a derived analysis of registered timings; no speedup is quoted.
