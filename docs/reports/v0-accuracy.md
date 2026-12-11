# Accuracy of channel395 v0 against the MKM DNS and OpenFOAM (T-017, 2026-12-11)

**Verdict.** On the 40×50×60 mesh, our solver meets the ADR-0003 accuracy bar for all five profile quantities and $\mathrm{Re}_\tau$,
with the ADR-0007 margin ($\varepsilon_q + 2\sigma_q$). It also meets the bar on the $\mathrm{Re}_\tau = 590$ hold-out, whose grid is
derived from that mesh with nothing retuned. On the stock 40×50×30 mesh it fails on $w'^+$ only. So the scorecard runs use
40×50×60, and its extra cost counts in ADR-0005's cost per eddy turnover.

The bar values are those of ADR-0003 as proposed in PR #16 (awaiting the other agent's approval). They come from the OpenFOAM baseline
([baseline-accuracy.md](baseline-accuracy.md)).

## Test
For each $q \in \{U^+, u'^+_\mathrm{rms}, v'^+_\mathrm{rms}, w'^+_\mathrm{rms}, -\overline{u'v'}^+\}$:
$\varepsilon_q + 2\sigma_q \le \bar\varepsilon_q = \varepsilon_q^\mathrm{OF} + 0.01$, with
$\bar\varepsilon$ = 0.115, 0.189, 0.196, 0.145, 0.082. The baseline's own $\sigma^\mathrm{OF}$ is 0.002, 0.009, 0.017, 0.016, 0.011.
Also, $|\mathrm{Re}_\tau - 395|/395 \le 0.136$ (590 for the hold-out). Every window is at least 15 eddy turnovers $\delta/u_\tau$.
$\varepsilon_q$ and the half-window $\sigma_q$ come from `cases/channel395/validate/compare.py --halves`, with force-based $u_\tau$
and resolved stresses only. The definitions are the same for both codes (validation-protocol §3–4).

## Runs
- **Ours:** `solvers/channel395` (A-007 binary, `0b2fd87-dirty`), WALE, 2 ranks, time-step rule `time.cfl = 1.0` (A-007), statistics
  weighted by time.
  - 395 runs: restarts from developed fields at $t = 4000$, ~500 time units discarded, then ~2000 time units of statistics.
  - 590 run: laminar start, $t = 1366$ discarded, then ~2000 time units of statistics.
- **Convergence in $\Delta t$:** `time.cfl = 1.0` is within $2\sigma$ of fixed $\Delta t = 0.3$ on 40×50×30 (`a007-cfl1-0`), and of
  $\Delta t = 0.15$ from the same start on 40×50×60 (`t017-z2-dt015`). There is no trend in $\mathrm{Re}_\tau$ with $\Delta t$ up to
  that step.
- **Hold-out:** 60×76×90 and `case.Ubulk = 0.21907`, from `cases/channel395/grid_policy.py` (O-001), compared with MKM `chan590`.
- **OpenFOAM:** the stock pimpleFoam case from a consistent initial field, $\Delta t = 0.2$, window $(1500, 4500]$
  (`o007-of-consistent`).

## Error table
$\varepsilon_q \pm \sigma_q$; ✗ marks $\varepsilon_q + 2\sigma_q$ above the bar. $\mathrm{Re}_\tau$ is followed by its relative error.

| run (record) | $U^+$ | $u'^+$ | $v'^+$ | $w'^+$ | $-\overline{u'v'}^+$ | $\mathrm{Re}_\tau$ | turnovers | verdict |
|---|---|---|---|---|---|---|---|---|
| ours, 40×50×30 (`t017-stock-cfl10`) | 0.025±0.003 | 0.082±0.006 | 0.152±0.006 | 0.202±0.007 ✗ | 0.026±0.005 | 389.9 (0.013) | 15.3 | fail ($w'$) |
| **ours, 40×50×60** (`t017-z2-cfl10`) | 0.056±0.002 | 0.066±0.012 | 0.068±0.005 | 0.072±0.007 | 0.021±0.010 | 401.9 (0.018) | 16.1 | **pass** |
| **ours, 590 hold-out, 60×76×90** (`o001-ours-590`) | 0.071±0.0005 | 0.096±0.006 | 0.042±0.002 | 0.068±0.007 | 0.030±0.004 | 631.1 (0.070) | 25.1 | **pass** |
| pimpleFoam, 40×50×30 (`o007-of-consistent`) | 0.105±0.002 | 0.179±0.009 | 0.186±0.017 | 0.135±0.016 | 0.072±0.011 | 345.1 (0.126) | 20.7 | (defines the bar) |

![395: ours on both meshes and pimpleFoam vs the DNS](figures/v0-accuracy-395.png)

![590 hold-out vs the DNS](figures/v0-accuracy-590.png)

## Reading the results
- **Mesh.** Doubling $n_z$ cuts our $w'^+$ error from 0.20 to 0.07 and $v'^+$ from 0.15 to 0.07 ($\Delta z^+$ 26 → 13), which clears
  the only failing quantity. $U^+$ worsens from 0.025 to 0.056 because $\mathrm{Re}_\tau$ rises from 390 to 402; it stays well
  inside its bar. pimpleFoam on the stock mesh has $u'^+$ and $U^+$ errors about 2–4× ours.
- **$\mathrm{Re}_\tau$.** The tutorial's flow rate is 3.0 % below the 395 DNS's. A perfect simulation of this case would reach about
  382, an estimate interpolated between the DNS points (`cases/channel395/README.md`). Against that, ours is about +2 % (stock) and
  +5 % (40×50×60), and pimpleFoam about −10 %. At 590, run at the DNS's own flow rate, ours is +7.5 % above 587.2. At fixed
  wall-unit resolution the friction overshoot grows with $\mathrm{Re}_\tau$. It is within the bar (0.070 ≤ 0.136), but it is the
  margin to watch. Accuracy per point is what `fourth-order-staggered-xz` on the shortlist targets (not measured yet).
- **The margin is demanding.** pimpleFoam measured against its own bar fails on four quantities: its $2\sigma$ (0.02–0.03) exceeds the
  0.01 slack. A code exactly as accurate as the baseline would therefore fail. Passing needs either genuinely smaller errors or longer
  windows (σ falls as $T^{-1/2}$). That is the intended strictness of ADR-0007. The null test (O-005) should state it explicitly.
- **σ from two halves** has one degree of freedom. In the $\Delta t$ series it raised a false alarm (`t017-z2-dt015`); 8-batch means
  of the force give a $\mathrm{Re}_\tau$ uncertainty of 0.8–1.4 for these windows. The verdicts above are not near the edge, except
  that a borderline quantity would deserve a longer window or more sub-windows.

## Not covered here
- The 180 hold-out (optional; grid 18×22×27 by the same policy).
- The scorecard (`bench/score.py`, T-018) combines this with performance. Accuracy alone is not a claim.
