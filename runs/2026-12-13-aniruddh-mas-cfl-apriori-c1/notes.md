# Mean-advection shift (shortlist row 5): a-priori CFL split on the v7 mesh (C1 base, R4 and R5 face profiles)

This is an analysis of existing profiles, not a probe: no solver change and no run. It gives an **upper bound** on the Δt factor, valid if Δt were stability-limited. A-044 showed it is accuracy-limited.

**Method** (`cfl_apriori.py`):
- Per $y$ row: $\Delta t\,[(|U - U_s| + a\,u')/\Delta x + a\,v'/\Delta y_j + a\,w'/\Delta z]$.
- Inputs: the 40×50×48 grid ($\Delta x$ 0.1, $\Delta z$ 0.0417, $\Delta y_j$ from the face profile's centres) and each run's mean $\Delta t$ (R4 0.2879, R5 0.2860).
- $a$ (the excursion factor) is calibrated so that the unshifted max equals the run's CFL target, 1.0. It comes out as 3.22 in both runs.
- Variants:
  - (b) exact shift by $U(y)$: $U_s = U$;
  - (a) frame at the bulk velocity: $U_s = U_b$ = 0.1335.

| | R4 | R5 |
|---|---|---|
| unshifted max (at $y/\delta$ 0.084, $y^+ \approx 33$): x / y / z terms | 1.000: 0.487 / 0.311 / 0.203 | 1.000: 0.484 / 0.312 / 0.205 |
| (b) shift by $U(y)$: max (at $y/\delta$ 0.067) | **0.698**: 0.192 / 0.306 / 0.200 | **0.701** |
| (a) frame at $U_b$: max (at $y/\delta$ 0.052) | 0.802 | 0.804 |
| Δt factor at the same CFL, (b) / (a) | **×1.43** / ×1.25 | ×1.43 / ×1.24 |

**Reading:**
- On the v7 mesh the mean is about half of the binding CFL sum, so an exact shift could raise a *stability*-limited Δt by ×1.43. That matches the card's 0.86 → 0.56 estimate from the stock grid.
- A-044 found the time step **accuracy**-limited at CFL 1.0: CFL 1.2 already shifts Re_τ. So the factor is realised only if the time error at CFL 1.2–1.4 comes from mean advection, which the shift removes exactly. These profiles cannot show which term produces the error.
- The card's "communication-free in our x-pencil layout" no longer holds. The multigrid layout decomposes $x$ at scale (A-013), so an exact FFT shift needs $x$ transposes. A sub-cell interpolated shift needs halos ($U\Delta t/\Delta x \le 0.45$ cells per step at the centre).

Files: `cfl_apriori.py`, `cfl_apriori.json`. Inputs: `c1-r4-r5-realisations` (R4, R5 base face profiles).
