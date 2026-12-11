## Question
O-007 / T-004: what does the stock pimpleFoam case give when it starts from an initial field in the mesh's cell order? The stock
`Allrun` scrambles it (T-002). These are its profile errors against the MKM DNS with ADR-0007 half-window $\sigma$: the provisional
accuracy bar.

## Setup
- `run_accuracy.sh 4 o007-consistent` (O-007 branch, as in commit ac06354; the run started before the edit that 7ee1976 guards against).
- Stock v2606 `periodicPlaneChannel`: same mesh, schemes, solvers and $\Delta t = 0.2$. Only change: `renumberMesh -overwrite`, which
  renumbers the fields with the mesh. `check_initial_order.py` says OK (`log.initialOrder`).
- 4 ranks, `simple (1 2 2)`. $t = 0$–4500 (22500 steps).
- `fieldAverage` restarts at each write, so the halves are (1500, 3000] and (3000, 4500]. The interval [0, 1500] is discarded.
- `to_profile.py --start 1500 --times 3000 4500`: force-based $u_\tau$ from `meanVelocityForce`'s logged gradient, joint $x$-$z$-$t$
  centring, folded.
- **Provenance note:** the script was edited while this run executed. Bash then re-ran the solver from $t = 0$ and overwrote the log
  (FAILED line, 2026-12-11). The rerun's reconstructed `UMean`/`UPrime2Mean` at 1500, 3000 and 4500 are **bitwise identical** to the
  first run's (`cmp`), so the regenerated log is this run's log.
- Machine busy, so ExecutionTime is not a measurement.

## Result
- $\mathrm{Re}_\tau$ = **345.06** (halves 344.82, 345.30). The sd of the 300-unit window means is 3.2 (`forcing_retau.txt`).
- The force $u_\tau$ and the viscous wall-gradient $u_\tau$ agree to 1.3e-4. $\nu_t/\nu$ at the first cells is 2e-4 (`to_profile.txt`).
- $\varepsilon_q$ ± $\sigma_q$:

| $U^+$ | $u'^+$ | $v'^+$ | $w'^+$ | $-\overline{u'v'}^+$ |
|---|---|---|---|---|
| 0.1050±0.0016 | 0.1788±0.0094 | 0.1861±0.0175 | 0.1347±0.0161 | 0.0723±0.0111 |

The window is 20.7 eddy turnovers.

## Conclusion
- This reproduces the salvaged 344.9: the scrambled start costs a transient but not the level.
- These are the provisional bar values for T-004 (bar = $\varepsilon_q$ + 0.01 slack).
