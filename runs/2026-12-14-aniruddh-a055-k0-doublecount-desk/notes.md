# Run: a055-k0-doublecount-desk (A-055 read-only audit, item 2: the model double-counts ours' multigrid collectives)

**Question.** `bench/model/geometry.py` `step()` charges every collective that mpicount measured per step at np 4 (`k0`) as a global
collective at scale: `k0 · α_coll · ceil(log2 p)`. Its multigrid branch then adds the multigrid's own collectives:
- `reductions_per_cycle` (0.5, i.e. one per solve) at `ceil(log2 p) α_coll`;
- the agglomeration term: gathers and scatters at `ceil(log2 g) α_p2p`, plus the coarsest all-gather.

Are the multigrid's collectives already inside the measured `k0`?

**This is not v11.** It is a desk audit: no `bench/model` change, no solver run, no lab. It is a companion to
`a055-mg-levels-audit-desk` (item 1, the level count).

**Measured (`collectives_by_function.txt`, all 27 v10 calibration records, np 4, long − short per step).**
- v10 base (main), b-blocks: 25 collectives per step = **7 Allreduce + 9 Gather + 9 Scatter**. x22: 19 = 7 + 6 + 6.
- The Gather / Scatter calls are the multigrid agglomeration (`poisson_mg.cpp` `restrictTo` / `prolongFrom` on `C.group`):
  - 1.5 per cycle on the b-blocks: two merge stages, the second on the leaders only;
  - 1 per cycle on x22.
- 3 of the 7 Allreduce calls are `PoissonMG::solve`'s one reduction per solve (`poisson_mg.cpp:1047`). The other 4 are the CFL max and
  the 3 bulk-velocity sums. With A-042 the bulk sums ride on the solve's reduction, so A-042 has 4 Allreduce per step: 3 + CFL.
- So the model charges 21 of the 25 twice: once inside `k0` at full global cost, and once in the multigrid terms. The 18 group-local
  gathers and scatters are also charged at `ceil(log2 p) α_coll` (20 α at $10^6$) instead of `ceil(log2 g) α_p2p`.

**Sensitivity.** `v10_k0_sens.py` is the A-055 levels copy of `results/v10/v10proj.py` with two switches:
- `FIX_K0` replaces `k0` by the non-multigrid count, Allreduce per step − 3, measured per block (4.01–4.11 on main);
- `FIX_LEV` adds the latency of the solver's missing levels (item 1).

Only the **v10 base row and Decision B** are meaningful in this copy. The option rows (A-042, A-041) and the v9 rows have the same block
names, so the main counts were applied to them too: ignore those rows.

| v10 base, Decision B (injection = bisection) | strong 1e3 | 1e4 | 1e5 | 3e5 | 1e6 | R(1e6)/R(1e5) | weak 1e6 |
|---|---|---|---|---|---|---|---|
| v10 as published | 12.73 | 7.38 | 4.72 | 4.68 | 5.17 | 1.09 | 10.99 |
| item 1 only (levels; reproduces `a055-mg-levels-audit-desk`) | 12.71 | 7.29 | 4.53 | 4.55 | 4.79 | 1.06 | 10.90 |
| item 2 only (k0 without the MG collectives) | 12.75 | 7.49 | 5.06 | 5.22 | 6.04 | 1.19 | 11.07 |
| **both** | **12.73** | **7.40** | **4.84** | **5.06** | **5.53** | **1.14** | **10.98** |

Decision B passes in every row.

Hand check at strong $10^6$: v10's `k0` term is 1706 µs of a 9952 µs step (`v10_lat_breakdown.log`). Removing 21/25 of it leaves
8519 µs, and 5.17 × 9952 / 8519 = 6.04, as the script gives.

**Latency breakdown of the v10 base (`v10_lat_breakdown.log`, from O-013's lever ranking).**
- Strong $10^6$ step 9952 µs: compute 380, bandwidth 2759, latency 6813.
  - Of the latency: MG halo 4273, step collectives 1706, MG agglomeration 539, MG reductions 205, momentum halo 91.
- So the multigrid halo latency (cycles × messages × neighbours × levels) is the largest single term at $10^5$–$10^6$.
- A-010 (lag the CFL Allreduce) would remove about 1/25 of the `k0` term as modelled: under 1 % of the step at $10^6$, and less once
  item 2 is fixed. Not worth doing before A-055.

**Verdict.** It is a real double count, and it over-charges ours: v10's strong $10^6$ ratio is 15 % low on this item alone. The two
audit items pull in opposite directions. Together they leave weak unchanged (10.98 vs 10.99) and move strong up by 3 % ($10^5$) and 7 %
($10^6$). v10's published numbers stay until v11 (A-055, protected, orch reviews), which should carry both fixes.

OpenFOAM's `k0` (413 Allreduce per step at np 4) is all global reductions, so it has no such double count. Its known bias at scale is the
constant-`k0` assumption (kb/solvers/openfoam.md §6.1), which is generous to OpenFOAM.
