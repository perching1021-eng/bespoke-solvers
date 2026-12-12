# Run: o016-extrap-stability (O-016: the `extrapolated` pressure guess is only conditionally stable)

**Question:** is `time.pressure_stages=last` with `time.pressure_guess=extrapolated` ($p^n + r\,(p^n - p^{n-1})$, card
`pressure-once-per-rk-step` variant c) stable at the time steps we run?

**Setup** (laptop `aniruddh-laptop`, build e441de9 with the O-016 working tree, i.e. the code merged as #56; runs made on 2026-12-12
around 15:00 UTC, before the no-runs-on-laptop rule; registered 18:45 UTC for the O-018 ledger):
- Stock mesh 40x50x30, np 1, laminar initial field, fixed $\Delta t$ 0.075 / 0.15 / 0.3, 120 steps (`stock-dt*-log.txt`, `-run.json`).
- 60x76x90, np 4 (grid 1x4x1), restart `o009` s1 (turbulent), `time.cfl 1.0`, 400 steps (`m60x76x90-cfl1-*`).

**Result:**
- Stock, $\Delta t$ 0.3: the CFL reaches 1.85 at step 20, and the run is NaN from step 40. At $\Delta t$ 0.15 and 0.075 it is stable over
  120 steps (CFL 0.40 / 0.21 at step 120).
- 60x76x90 at `time.cfl 1`: the CFL overshoots between the adaptive checks (1.35 at step 12150, 1.60 at step 12350). The 50-step mean
  $\Delta t$ falls from 0.149 to 0.099–0.143, against a mean of 0.174 for `all` at CFL 1 (record `o009-ours-60x76x90-v1`).

**Conclusion:** variant (c) is rejected. It gives up the step size that `last` was meant to buy. The A/B continued with `previous` and
`zero` (record `o016-ab-m60x76x90`). Short runs only: this tests stability, not accuracy.
