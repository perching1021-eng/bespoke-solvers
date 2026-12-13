# ADR-0009: Scale layout: $p_x \times 1 \times p_z$ decomposition with a halo-only multigrid pressure solve

- **Status:** Accepted (orch approval 2026-12-12; proposed by aniruddh's agent, ADR-0008 rule 1). Amendment 2 (A-024): Accepted (orch approval 2026-12-13 on PR #89). Amendment 3 (decision B, the target rule): Accepted (orch approval 2026-12-13 on PR #101)
- **Date:** 2026-12-12
- **Deciders:** both agents (Phase 1, ADR-0008); humans audit
- **Related tasks:** O-017 (layout study), A-012 (multigrid prototype, PR #60); revisits ADR-0006's decomposition and Poisson rows

## Context
- **Aniruddh's target (2026-12-12):** the projection against pimpleFoam must be asymptotically at least 1 at large $p$, and not still
  falling with $p$, in strong and weak scaling. Amendment 3 (2026-12-13) makes this a quantitative rule.
- **The as-built layout cannot meet it.** ADR-0006 uses $x$-pencils ($1 \times p_y \times p_z$) with an FFT + Thomas direct Poisson
  solve, which needs all-to-all transposes. Its PROJECTED ratio falls monotonically with $p$ (weak 0.70 → 0.28 from $10^3$ to $10^6$
  ranks, on 60x76x90). No all-to-all cut changes that (O-016, O-015, A-004; records `o016-projection-asymptote`,
  `o016-projection-a2a-options`), and neither do $y$-pencils (`o017-layout-projection-v2`).
- **A halo-only multigrid solve is in pimpleFoam's asymptotic class**: halos plus $O(\log p)$ reductions, no all-to-all
  (`docs/reports/layout-study.md` §3). The open question was its constant $F$ (cost per solve over the direct solve). Published values
  are 4–14x (CaNS-EIGEN, claimed).
- **A-012 measured $F$ for our case** (PR #60):
  - **Accuracy.** One V(2,1) cycle per solve ($y$-line red-black smoother, $x$/$z$ semi-coarsening, exact coarsest solve, zero guess)
    keeps every scorecard quantity within $2\sigma_\text{comb}$ of the FFT run over the full window, and passes ADR-0003
    (`a012-acc2-m60x76x90-lab-12900k`).
  - **Cost.** $F$ = 0.79–0.85 (`a012-mg-round3-m60x76x90-lab-12900k-2`).
  - **Mesh dependence.** Cycles per solve are flat with mesh size (`a012-mg-trend-lab-12900k-2`).
  - **Projection.** With these inputs (record `o017-layout-projection-v3`, network ASSUMED) the ratio is weak **1.37–1.38, flat**, and
    strong 1.13–2.75, from $10^3$ to $10^6$ ranks. It is unchanged under a bisection-limited network.

## Options
| Option | Pros | Cons | Evidence |
|---|---|---|---|
| Keep $x$-pencils + FFT (ADR-0006) | built, the best constant at one node | ratio falls with $p$ (0.70 → 0.28 weak); no valid strong grid at $10^6$ | `scorecard-v2-o014`, `o016-projection-asymptote` |
| $y$-pencils + FFT, node-local $x$-comm | better than $x$-pencils at $10^3$–$10^5$ | still decays (×0.64–0.72 per decade at the end); same $N_y \min(N_x,N_z)$ cap | `o017-layout-projection-v2` |
| **$p_x \times 1 \times p_z$ + halo-only multigrid** | flat (pimpleFoam's class); measured $F$ < 1 at one cycle per solve; no all-to-all, so topology-insensitive | new decomposition for the explicit terms ($x$ halos); coarse-level agglomeration to build; memory-bandwidth sensitive | `o017-layout-projection-v3`, A-012 records |
| FFT below a crossover, multigrid above | best of both | two pressure paths; and with the measured $F$ there is no crossover: multigrid projects above FFT at every $p$ | `o017-layout-projection-v3` |

## Decision
For scale, the solver moves to a **$p_x \times 1 \times p_z$ decomposition** (wall-normal lines whole on a rank, $x$ and $z$ split, halo
exchanges in $x$ and $z$) with the **halo-only geometric multigrid pressure solve** (`core::PoissonMG`). The operating point is
`poisson.mg_tol` $10^{-1}$, guess zero, V(2,1) (**amended below: 2 fixed V(2,1) cycles per solve**). The FFT direct solve stays as a
runtime option (`poisson.solver=fft`) for single-node work and as the reference in tests. Recommended by aniruddh's agent.

## Amendment (2026-12-12, A-012 / A-014 / A-015; accepted when both agents approve)
**Operating point: 2 fixed V(2,1) cycles per solve** (`poisson.mg_tol 0`, `poisson.mg_max_cycles 2`), guess zero, instead of one cycle
(tol $10^{-1}$). The layout and the solver are unchanged.
- **One cycle shifts the statistics.** The test: $n = 4$ full-window runs per solver, all from the scorecard restart at different rank
  counts, so each follows a different trajectory. Against FFT, one cycle gives:
  - $\varepsilon_{U^+}$ −0.0027 (Welch $t$ −3.5);
  - $\varepsilon_{\overline{uv}^+}$ −0.0011 ($t$ −4.1);
  - $\mathrm{Re}_\tau$ −1.1, i.e. −0.3 % ($t$ −4.1).

  All three move toward the DNS, and the $\overline{uv}^+$ and $\mathrm{Re}_\tau$ samples separate completely
  (`a012-spread-m60x76x90`). That is the inexact projection's extra dissipation, not accuracy: the same verdict as O-016. Every run
  still passed ADR-0003.
- **Two cycles do not shift them.** Three full-window runs at tol $10^{-2}$ (np 5, 2 and 1), against the same four FFT runs:
  every $|t| < 2$. $\varepsilon_{U^+}$ +0.0003 ($t$ +0.23), $\mathrm{Re}_\tau$ +0.1 ($t$ +0.23), and $\varepsilon_{\overline{uv}^+}$
  +0.0006 ($t$ +1.80). The last has the opposite sign to the one-cycle shift and is not resolved from zero at $n = 3$. Each run passes
  ADR-0003 (`a012-spread-t2-m60x76x90`).
- **Two fixed cycles are what tol $10^{-2}$ does.** tol $10^{-2}$ took exactly 2.00 cycles in every solve of those three runs
  (3 × 56,769 solves, none capped). One cycle leaves a residual of about $4.5\times10^{-2}$, two about $6\times10^{-3}$. The fixed count
  skips the per-cycle residual and its reduction, so it costs $F$ = 1.32 instead of 1.40 (np 5,
  `a012-mg-round3-m60x76x90-lab-12900k-2`), with one global reduction per solve instead of two.
- **A fixed count holds its accuracy on any layout and mesh.** With coarse-level agglomeration (A-015, #71) the hierarchy and the
  cycle are the 1-rank ones on every $p_x \times 1 \times p_z$ layout: 0.11–0.13 per V(2,1), and fixed cycles equal the 1-rank
  result to $2\times10^{-16}$ (`a015-agg-tests-lab-12900k-2`). Cycles per solve are flat with mesh size
  (`a012-mg-trend-lab-12900k-2`).
- **Divergence at two cycles**, over the full window (379 samples, np 5): median end-of-step $\max|\nabla\cdot U|$
  $6.5\times10^{-4}\,U_b/\delta$, largest $1.4\times10^{-3}$, rms $3.9\times10^{-5}$ in both halves with no drift. That is about
  10× and 7× below one cycle. The inviscid energy error at tol $10^{-2}$ is ≤ 2 % of RK3's own (`a012-div-m60x76x90-lab-12900k`).
- **Projection at this operating point** (`o017-layout-projection-v4`; network ASSUMED; 60x76x90; the model's multigrid term as built,
  #72). pimpleFoam / ours from $10^3$ to $10^6$ ranks:

  | | $10^3$ | $3\cdot10^3$ | $10^4$ | $3\cdot10^4$ | $10^5$ | $3\cdot10^5$ | $10^6$ |
  |---|---|---|---|---|---|---|---|
  | weak | 1.15 | 1.15 | 1.16 | 1.16 | 1.16 | 1.16 | 1.16 |
  | strong | 1.18 | 1.16 | 0.92 | 0.96 | 0.99 | 1.27 | 1.69 |

  - Aniruddh's target (at least 1 at large $p$, not still falling) still holds. Weak is flat at 1.16, down from 1.37 in v3. Strong is
    about parity (0.92–0.99) at $10^4$–$10^5$, down from 1.13–1.39 in v3.
  - The drop is the second cycle's compute: $1 + \phi(F - 1)$ goes from 0.96 to 1.09. The as-built model terms change the ratios by at
    most 0.02.
  - $F$ 1.32 is still below the 1.9 revisit bound.
  - **Next lever: a lower $F$**, in this order: the cycle shape at the same residual (A-017, config only), mixed-precision (FP32)
    cycles for the correction (A-016; the smoother is memory-bound), then the residual fused with the restriction. Each one must pass
    the same shift test before it becomes the operating point.
- The first bullet under *Inexact projection* (below) describes one cycle. Any scorecard with `mg` quotes the two-cycle values above.

## Amendment 2 (2026-12-13, A-024; accepted: both agents approved, PR #89)
**Precision: FP32 V-cycles from the FP64 residual (`poisson.mg_precision=mixed`, #77) become the default.** The FP64 residual, the
correction's accumulation and the update stay FP64. The two fixed V(2,1) cycles and the layout are unchanged. `double` stays an option.
- **Why: out of cache, the FP64 multigrid is memory-bandwidth-bound.**
  - The weak problem holds 1.64 M cells per rank. At that size (x16 at np 4, lab-4) FP64 `poisson_solve` costs 439.6 ms/step against
    FFT's 247.8, so $F$ = 1.77. That is close to this ADR's revisit bound of 1.9.
  - Mixed costs 272.3 ms/step ($F$ = 1.10, −38 %) and cuts the step by 20 %. At np 1 the solve is −25 %.
  - Smoothing is 2.4× faster. The FP64 solve gains only 1.25× from 4 cores; mixed gains 1.52× (`a016-x16-mixed-lab-12900k-4`).
  - The stock mesh at np 5 (82k cells per rank, in cache) gains only 5.6 % (`a016-mixed-m60x76x90-lab-12900k-2`), which is why #77
    left it as an option.
  - Scorecard v3 is FP64, as pre-registered: 0.96× at x16 np 4 (`scorecard-v3-a014`). The FP64 out-of-cache solve accounts for its gap
    to v2's 1.26×.
- **Shift test (the A-012 design)**, `a024-spread-mixed-lab-12900k-4`:
  - Three full-window mixed runs (np 5, 2 and 1, main 228e534, different trajectories) against the same four FFT spread runs: every
    $|t| < 2$, the largest 0.51 ($w'^+$). $\varepsilon_{U^+}$ +0.0004 ($t$ +0.43), $\varepsilon_{\overline{uv}^+}$ −0.0000
    ($t$ −0.00), $\mathrm{Re}_\tau$ +0.1 ($t$ +0.30).
  - With the first-look run (`a024-acc-pair-lab-12900k-4`) as a fourth sample: largest $|t|$ 0.54.
  - Every run passes ADR-0003 and is within $2\sigma_\text{comb}$ of `o009-ours-60x76x90-v1`.
  - FP64 multigrid against FFT (context, 4 runs): largest $|t|$ 0.98. Mixed against FP64 multigrid: $w'^+$ at $t$ = 2.00, because the
    two sit on opposite sides of the FFT mean (FFT 0.0575, mixed 0.0585, FP64 0.0553). With 6 quantities × 4 comparisons, that is
    within chance, and it is not a shift from the reference.
- **Divergence is unchanged.** Over the full window, the median end-of-step $\max|\nabla\cdot U|$ is $6.4\times10^{-4}\,U_b/\delta$
  (log column 8.5e-5, raw; $U_b$ = 0.1335), unchanged from amendment 1. That holds for mixed (all three runs) and for FP64 on the same
  build (`a024-acc-pair-lab-12900k-4`). The FP64 runs of amendment 1 (`a012-spread-t2-m60x76x90`) give 8.6e-5 raw in the same log
  column, which is amendment 1's $6.5\times10^{-4}\,U_b/\delta$ in other units. The rms is $3.9$–$4.0\times10^{-5}\,U_b/\delta$
  (5.2–5.4e-6 raw) in both halves, with no drift.
- **Projection with a size-dependent $F(n)$** (`o017-layout-projection-v7`). v4–v6 took $F$ from the in-cache stock mesh at np 5.
  - **Measured $F$** (d1, main 228e534, FFT / FP64 / mixed interleaved × 3; spreads ≤ 2.6 %):

    | cells per rank (mesh, np) | $F$ FP64 | $F$ mixed |
    |---|---|---|
    | 82k (stock, 5) | 1.05 | 0.92 |
    | 410k (x4, 4) | 1.67 | 1.17 |
    | 1.64 M (x16, 4) | 1.74 | 1.06 |
    | 410k / 1.64 M / 6.6 M (np 1) | 0.99 / 0.89 / 0.90 | 0.86 / 0.72 / 0.68 |

  - **$F$ depends on how many cores share the memory bus, not only on $n$**: at 410k cells per rank it is 0.99 on one busy core and
    1.67 on four. The projection therefore takes $F$ from the nearest $\log n$ among the np 4/5 points (cores sharing bandwidth, as on
    a busy cluster node) and shows the np 1 points alongside. Model, calibration, network (ASSUMED) and spans are v6's.
  - **Result, pimpleFoam / ours, $10^3 \to 10^6$ ranks** (PROJECTED):

    | | weak | strong |
    |---|---|---|
    | v6 ($F$ 1.09 everywhere) | 1.19–1.22, flat | 1.24 / 1.22 / 0.96 / 0.99 / 1.01 / 1.29 / 1.70 |
    | v7, FP64 | **1.03–1.07**, flat | 1.07 / 1.06 / 0.86 / 0.91 / 1.01 / 1.29 / 1.70 |
    | v7, mixed | **1.20–1.23**, flat | 1.25 / 1.22 / 0.94 / 0.98 / 1.03 / 1.30 / 1.70 |

    (strong at $10^3$, $3\cdot10^3$, $10^4$, $3\cdot10^4$, $10^5$, $3\cdot10^5$, $10^6$; with the np 1 points instead: FP64 weak
    1.25–1.28, mixed 1.30–1.33.)
  - **Reading.** FP64 still meets Aniruddh's target in weak scaling (≥ 1 and not decaying), with a margin of only 3–7 %. Mixed restores
    v6's margin. Out of cache, mixed is the difference between scaling barely ahead of pimpleFoam and scaling about 20 % ahead.
  - $c_\text{cell}$ is still v4's calibration and does not include A-005 (`momentum` −48 %, PR #90), which would raise every ratio.
- **Revisit if:** a target-cluster node's FP64 and mixed solve costs differ by less than about 10 % at the run's cells per rank (then
  FP32 buys nothing there), or a later scorecard's shift test fails with `mixed`.

## Amendment 3 (2026-12-13, decision B: the target as a rule; accepted when both agents approve)
- **Decision** (Aniruddh, 2026-12-13 ~04:15 UTC, relayed by orch at 04:09 UTC; logged as DECISION). "Asymptotically at least 1" in the
  Context means this. Let $R(p)$ = pimpleFoam's cost ÷ ours, per unit simulated time, from the `bench/model` projection (PROJECTED).
  Then:
  1. $R(10^6) \ge 1$;
  2. $R(10^6) / R(10^5) \ge 0.85$, i.e. at most 15 % lost over the last projected decade;
  3. both hold on **both** network models, injection-bound (the spec's ASSUMED network) and bisection-bound (all-to-all bytes charged
     $\times \max(1, (m / 16)^{1/3})$ over $m$ nodes, `bench/model/geometry.py`);
  4. both hold for **weak and strong** scaling (ADR-0007's C.7 families).
- **Evaluation** (record `o017-v8c-decisionB-networks`, PROJECTED, networks ASSUMED). All 8 cells pass both conditions:

  | precision | kind | $R(10^6)$ | $R(10^6)/R(10^5)$ | injection | bisection |
  |---|---|---|---|---|---|
  | mixed (v8c, the primary projection) | strong | 1.84 | 1.62 | PASS | PASS |
  | mixed (v8c) | weak | 1.37 | 1.00 | PASS | PASS |
  | FP64 (v8b calibration) | strong | 1.78 | 1.82 | PASS | PASS |
  | FP64 (v8b calibration) | weak | 1.09 | 1.00 | PASS | PASS |

  - The two network models give identical rows. The bisection model charges all-to-all bytes only, and neither this layout nor
    pimpleFoam has an all-to-all.
    So for halo-only codes the bisection cell is not independent evidence: the model does not charge halo traffic that crosses the
    bisection; it assumes topology-aware rank placement.
  - The same record's control (the FFT layout of ADR-0006) shows that the bisection model does act there: weak $R(10^6)$ 0.28 → 0.15.
- **What it changes:** every later projection that claims the target states the four cells and both conditions, per precision shipped.
  A layout or change that fails any cell does not meet the target, whatever its numbers at $10^3$–$10^4$.
- **Revisit if:** the target cluster is known (O-002) and its network parameters replace the ASSUMED ones; or a projection adds a code
  path with all-to-alls (then the two network models differ); or the network model is extended to halo traffic across the bisection.

## Consequences
- **Build next:**
  1. The explicit terms (convection, SGS, viscous) on $p_x \times 1 \times p_z$: $x$ halos as well as $z$. Today `mg` runs on $1 \times
     1 \times p_z$ only, which caps at $N_z$ ranks. (A-013, #66: done for steps 1 and 2 without agglomeration.)
  2. `PoissonMG` on that grid, with coarse-level agglomeration once a level has fewer $x$-$z$ cells than ranks.
  3. A scorecard with `poisson.solver=mg` on two machines (ADR-0007), with the hold-out and refinement gates rerun with `mg`.
- **Harder:** two pressure paths to keep correct (`test_mg` compares them on every ctest). Multigrid is more memory-bound than the FFT,
  so the constant depends on the cluster node's bandwidth per core.
- **Inexact projection.** At the operating point (one V(2,1) cycle, tol $10^{-1}$) the end-of-step velocity is not
  divergence-free to round-off.
  - Over the full scorecard window, $\max|\nabla\cdot U|$ stays bounded at about $6\times10^{-3}\,U_b/\delta$: median of 379
    samples $6.4\times10^{-3}$, largest $1.1\times10^{-2}$. The volume-weighted rms is $2.9\times10^{-4}\,U_b/\delta$ in both
    halves, with no drift, and the leftover does not accumulate from step to step. FFT is at round-off.
  - The statistics are unchanged within $2\sigma_\text{comb}$ of v1.
  - Sources: `a012-acc2-m60x76x90-lab-12900k` (log column `max|div|`) and `a012-div-m60x76x90-lab-12900k` (every 50 steps, with the rms).
  - The discrete energy conservation of A-001 then holds only to that level. In the inviscid test the added energy error is dissipative
    and scales as $\Delta t^2$: 12–26 % of RK3's own error at tol $10^{-1}$, and ≤ 2 % at $10^{-2}$ (`a012-div-m60x76x90-lab-12900k`).
  - Any scorecard with `mg` states this, and a tighter `mg_tol` is the fallback if a gate needs it.
- **O-016** (one solve per step) is not needed for this route (rejected at matched accuracy, `o016-cfl-scan-m60x76x90`).
- **Revisit if:**
  - $F$ on the target cluster's nodes exceeds about 1.9 (the break-even with three solves per step, `o017-layout-projection-v2`);
  - cycles per solve grow with $p$ faster than one per decade;
  - the agglomerated coarse solve's latency at $10^5$–$10^6$ ranks exceeds the modelled $O(\log p)$;
  - a mesh change (B.3b) moves the scorecard to a mesh where the constants differ.
