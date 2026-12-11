# Baseline accuracy: pimpleFoam vs the MKM DNS, and the accuracy bar (T-004, 2026-12-11)

The ADR-0003 bar is defined relative to what the OpenFOAM baseline achieves against the Moser–Kim–Mansour DNS at
$\mathrm{Re}_\tau = 395$ (file value 392.24). This report measures that error table. Why the baseline's $\mathrm{Re}_\tau$ is 12 % low,
and why that is a real property of pimpleFoam on this mesh, is in [openfoam-baseline-scrutiny.md](openfoam-baseline-scrutiny.md) (O-007).

## Run and method
- **Case:** the stock v2606 `periodicPlaneChannel` (mesh, schemes, solvers, WALE, $\Delta t = 0.2$, `meanVelocityForce`), started from
  an initial field in the mesh's own cell order (`run_accuracy.sh`). This is the DECISION from O-007; the stock `Allrun` scrambles the
  start.
- **Run record:** `runs/2026-12-11-aniruddh-o007-of-consistent`. 4 ranks, $t = 0$–4500.
- **Averaging window:** $[0, 1500]$ is discarded. A consistent start reaches its level within ~200 time units, so 1500 is a wide margin.
  The window is $(1500, 4500]$, 20.7 eddy turnovers $\delta/u_\tau$, split into the halves $(1500, 3000]$ and $(3000, 4500]$ for the
  ADR-0007 $\sigma_q$.
- **Conversion:** `cases/channel395/openfoam/to_profile.py` uses the same definitions as our solver:
  - force-based $u_\tau = \sqrt{\bar G\,\delta}$;
  - moments centred jointly over $x$, $z$ and $t$ (they include the small dispersive part);
  - folded onto the lower wall;
  - resolved stresses only.

  `--self-test` checks it on a synthetic case with hand-computed answers.
- **Metrics:** `cases/channel395/validate/compare.py --halves` (validation-protocol §4).

## Error table
| | $U^+$ | $u'^+_\mathrm{rms}$ | $v'^+_\mathrm{rms}$ | $w'^+_\mathrm{rms}$ | $-\langle u'v'\rangle^+$ | $\mathrm{Re}_\tau$ |
|---|---|---|---|---|---|---|
| $\varepsilon_q^\mathrm{OF}$ | 0.1050 | 0.1788 | 0.1861 | 0.1347 | 0.0723 | 345.06 (−12.6 % vs 395) |
| $\sigma_q$ (halves) | 0.0016 | 0.0094 | 0.0175 | 0.0161 | 0.0111 | halves 344.82, 345.30 |
| **bar** $\varepsilon_q^\mathrm{OF} + 0.01$ | **0.115** | **0.189** | **0.196** | **0.145** | **0.082** | rel. error ≤ 0.136 |

The $u'^+$ peak is 3.43 at $y^+ = 17.9$ (DNS: 2.74 at $y^+ = 14.2$). Because $u_\tau$ is 12 % low, pimpleFoam's velocities in plus
units are scaled up by $392.2/345.1 \approx 1.14$ relative to a code with the DNS friction velocity, and its stresses by the square of
that factor.

## Where our solver stands (for orientation; not a claim)
Pass test: $\varepsilon_q + 2\sigma_q \le$ bar (ADR-0007, `bench/eval/spec.json`: slack 0.01, $k = 2$).

| Run (record) | $U^+$ | $u'^+$ | $v'^+$ | $w'^+$ | $uv^+$ | $\mathrm{Re}_\tau$ | passes |
|---|---|---|---|---|---|---|---|
| stock mesh 40x50x30, $\Delta t$ 0.2 (`o006-halves-new-scheme`) | 0.027±0.001 | 0.077±0.008 | 0.152±0.003 | **0.201±0.010** | 0.021±0.006 | 390.6 | no ($w'$) |
| 40x50x60, $\Delta t$ 0.2 (`a008-z2-dt02`) | 0.065±0.001 | 0.063±0.009 | 0.060±0.004 | 0.068±0.010 | 0.021±0.005 | 405.4 | yes |
| 80x50x60, $\Delta t$ 0.17 (`a008-x2z2-dt017`) | 0.021±0.001 | 0.018±0.014 | 0.078±0.007 | 0.072±0.006 | 0.021±0.010 | 388.0 | yes |

## Open points for ADR-0003 (to be settled in a separate ADR PR, both agents)
1. **Statistical convergence.** ADR-0003's proposal asks for a half-window uncertainty below 0.005 for each $\varepsilon_q$. The
   baseline's $\sigma_q$ over 20.7 eddy turnovers is 0.009–0.018 for four of the five quantities. Since $\sigma \propto T^{-1/2}$,
   reaching 0.005 would need windows ~12x longer (~250 turnovers) for both codes.

   **Proposal:** replace it with ADR-0007's margin. The bespoke solver must satisfy $\varepsilon_q + 2\sigma_q \le \bar\varepsilon_q$
   (already in `spec.json`), and both codes average over at least 15 eddy turnovers (fill `min_avg_window_eddy_turnovers`). The margin
   then penalises a noisy estimate instead of forbidding it.
2. **$\mathrm{Re}_\tau$ reference.** `compare.py` (`re_target = 395.0`), `spec.json` (`case.re_tau = 395`) and `score.py` all use
   the nominal 395; only the DNS file says 392.24. **Decision:** the nominal 395 everywhere, as the instruments already do. No
   conclusion depends on it: the bar is 0.136 against 395 and 0.130 against 392.24, and our runs sit at 0.01–0.03 either way. The
   profiles are compared in plus units with each code's own $u_\tau$, so the reference only enters the $\mathrm{Re}_\tau$ gate.
3. **Slack 0.01.** It is kept. With this table it is small next to $\sigma_q$, so the $2\sigma$ margin dominates for $u'$, $v'$, $w'$,
   $uv$. The bar itself is uncertain by the baseline's own $\sigma_q$ (e.g. $w'$: $0.145 \pm 0.016$), which for four quantities is
   larger than the slack. The bar stays a point value, so the test is reproducible, and its $\sigma$ is quoted with it. No verdict is
   near that edge today. For example, the $40\times50\times60$ mesh passes $w'$ with $0.067 + 2\cdot0.009$ against
   $0.145 - 0.016$ (`a008-z2`).
4. **Mesh.** The bar is per quantity against the DNS, and the grid is free (`grid.nx/ny/nz`; ADR-0005 counts it in the cost). So our
   scorecard runs use the cheapest mesh that passes. Today that is 40x50x60.
