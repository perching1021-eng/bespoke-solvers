# Run: o017-v8c-decisionB-networks (decision B's pass/fail table: v8c mixed and v8b FP64 on both network models; PROJECTED)

**Question:** Decision B (Aniruddh via orch, 2026-12-13 04:09 UTC) accepts "asymptotically ≥ 1" as follows, with R = pimpleFoam ÷ ours
cost per unit simulated time (PROJECTED):
1. R(10^6) ≥ 1;
2. R(10^6)/R(10^5) ≥ 0.85;

both on both network models (injection-bound and bisection-bound), and both for weak and strong scaling. Orch asked for the table
per precision: v8c (mixed) and FP64 from v8b. v8c had only the injection network so far.

**Setup** (model only; laptop, no lab time): `proj.py` is v8c's script (`o017-layout-projection-v8c`) with the network as a parameter.
- **injection:** NET0, the published network (spec's ASSUMED cluster network + intra-node 100 GB/s, 0.5 µs).
- **bisection:** NET0 + `bisection {m0_nodes 16, exp 1/3}`. An all-to-all over $ nodes has its bytes charged
  $\times \max(1, (m/16)^{1/3})$, the scenario of `bench/model/geometry.py` self-test 8. ASSUMED.
- **mixed:** v8c's calibration (sized blocks, A-027).
- **FP64:** v8b's FP64 calibration (4x1x1 stock/x4 blocks, so it is conservative in the strong range). The latency exposure (1.137),
  pimpleFoam's side and the span factors are v8c's.
- **Control:** the same two networks on the FFT layout of v7 (all-to-all transposes), to show that the bisection network acts where
  it can.

**Result** (`proj.md`, `proj.json`):

| precision | network | kind | 1e+03 | 3e+03 | 1e+04 | 3e+04 | 1e+05 | 3e+05 | 1e+06 |
|---|---|---|---|---|---|---|---|---|---|
| mixed (v8c, sized blocks) | injection | strong | 1.41c | 1.37c | 1.06c | 1.20c | 1.14b | 1.43b | 1.84l |
| mixed (v8c, sized blocks) | injection | weak | 1.36c | 1.36c | 1.36c | 1.36c | 1.37c | 1.37c | 1.37c |
| mixed (v8c, sized blocks) | bisection | strong | 1.41c | 1.37c | 1.06c | 1.20c | 1.14b | 1.43b | 1.84l |
| mixed (v8c, sized blocks) | bisection | weak | 1.36c | 1.36c | 1.36c | 1.36c | 1.37c | 1.37c | 1.37c |
| FP64 (v8b calibration, 4x1x1 stock/x4) | injection | strong | 1.10c | 1.09c | 0.86c | 0.91c | 0.97b | 1.30b | 1.78l |
| FP64 (v8b calibration, 4x1x1 stock/x4) | injection | weak | 1.08c | 1.08c | 1.08c | 1.09c | 1.09c | 1.09c | 1.09c |
| FP64 (v8b calibration, 4x1x1 stock/x4) | bisection | strong | 1.10c | 1.09c | 0.86c | 0.91c | 0.97b | 1.30b | 1.78l |
| FP64 (v8b calibration, 4x1x1 stock/x4) | bisection | weak | 1.08c | 1.08c | 1.08c | 1.09c | 1.09c | 1.09c | 1.09c |

(ratio R = pimpleFoam / ours cost per unit simulated time, PROJECTED, networks ASSUMED; suffix: dominant term of ours, c compute, l latency, b bandwidth)

Decision B (Aniruddh, 13 Dec): (1) R(1e6) >= 1, (2) R(1e6)/R(1e5) >= 0.85, on both networks, weak and strong.

| precision | network | kind | R(1e6) | (1) R(1e6) >= 1 | R(1e6)/R(1e5) | (2) >= 0.85 | verdict |
|---|---|---|---|---|---|---|---|
| mixed (v8c, sized blocks) | injection | strong | 1.84 | PASS | 1.62 | PASS | PASS |
| mixed (v8c, sized blocks) | injection | weak | 1.37 | PASS | 1.00 | PASS | PASS |
| mixed (v8c, sized blocks) | bisection | strong | 1.84 | PASS | 1.62 | PASS | PASS |
| mixed (v8c, sized blocks) | bisection | weak | 1.37 | PASS | 1.00 | PASS | PASS |
| FP64 (v8b calibration, 4x1x1 stock/x4) | injection | strong | 1.78 | PASS | 1.82 | PASS | PASS |
| FP64 (v8b calibration, 4x1x1 stock/x4) | injection | weak | 1.09 | PASS | 1.00 | PASS | PASS |
| FP64 (v8b calibration, 4x1x1 stock/x4) | bisection | strong | 1.78 | PASS | 1.82 | PASS | PASS |
| FP64 (v8b calibration, 4x1x1 stock/x4) | bisection | weak | 1.09 | PASS | 1.00 | PASS | PASS |

bisection rows identical to injection rows: True (the bisection factor charges all-to-all bytes only; the multigrid route has no all-to-all, and pimpleFoam's geometry has none: True)
control (FFT layout of v7, all-to-all transposes), strong: injection 0.77 / 0.65 / 0.44 / 0.41 / 0.31 / 0.24 / nan; bisection 0.75 / 0.58 / 0.36 / 0.31 / 0.23 / 0.20 / nan
control (FFT layout of v7, all-to-all transposes), weak: injection 0.70 / 0.64 / 0.59 / 0.53 / 0.45 / 0.37 / 0.28; bisection 0.69 / 0.57 / 0.46 / 0.37 / 0.28 / 0.21 / 0.15

**Reading:**
- **All 8 cells pass both conditions.**
  - Mixed: R(10^6) 1.84 strong, 1.37 weak; R(10^6)/R(10^5) 1.62 strong, 1.00 weak.
  - FP64: 1.78 / 1.09; ratios 1.82 / 1.00.
- **The two network models give identical rows for both codes.** The bisection model charges all-to-all bytes only. The multigrid route has
  none (halo exchanges, a coarsest-level all-gather over at most 25 ranks, and the agglomeration gathers inside merge groups), and neither
  has pimpleFoam (halos + reductions).
- The control shows the bisection network does act on an all-to-all layout. For the FFT layout, weak R at 10^6 falls from 0.28 to
  0.15, and strong R at 10^5 from 0.31 to 0.23.
- **Caveats** (v8c's): one desktop model, np 4 calibration; pimpleFoam re-examined only at 10^4 (1.17 like for like, against the
  published 1.06); network parameters ASSUMED (O-002).
- The bisection model's assumption that halos are unaffected is the standard one for nearest-neighbour traffic on fat-tree and
  dragonfly networks. It is ASSUMED here and not measured.
