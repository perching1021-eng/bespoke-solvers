## Question
How much does the WALE SGS model change our solver's $\mathrm{Re}_\tau$ and profile errors on the stock mesh? This is the counterpart of
the pimpleFoam no-SGS variant (O-007): does either code's low or high $\mathrm{Re}_\tau$ come from its SGS term?

## Setup
- Binary `834f161fb8` (O-006 branch, clean). Mesh 40 x 50 x 30, $\Delta t = 0.2$, **no SGS** (`sgs.wale = 0`), 2 ranks (1 x 2 x 1).
- Initial field: the developed WALE field at $t = 4000$ (results/a001/new/restart.bin, the same start as o006-halves-new-scheme).
- 10000 steps ($t = 4000$–6000). The first 2500 steps (500 time units) are discarded. Statistics every 10 steps over $t = 4500$–6000
  (750 samples). Halves: 4500–5250 and 5250–6000.
- Accuracy only. The machine was busy (OpenFOAM runs in parallel), so the ms/step in the log are not measurements.

## Result
- $\mathrm{Re}_\tau$ = 398.32 (halves 398.95 and 397.70) with no SGS.
- With WALE, the same mesh and $\Delta t$ give 390.64 (o006-halves-new-scheme). DNS: 392.24.
- The errors and $\sigma$ are in `errors.json`:
  - with no SGS, $\varepsilon_{U^+}$ = 0.046 and $\varepsilon_{u'}$ = 0.052;
  - with WALE they are 0.027 and 0.077.
- The force $u_\tau$ (0.0079664) and the wall-gradient $u_\tau$ (0.0079663) agree to 1e-5.

## Conclusion
In our code WALE lowers $\mathrm{Re}_\tau$ by about 2 % on this mesh. That is small next to pimpleFoam's 12 % deficit, so the SGS term
does not set the level of $\mathrm{Re}_\tau$ here. The window is ~12 eddy turnovers, so $\sigma$ is a rough estimate.
