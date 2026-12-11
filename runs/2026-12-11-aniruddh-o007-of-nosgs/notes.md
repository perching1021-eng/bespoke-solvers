## Question
O-007 sensitivity: no SGS model (simulationType laminar). Does it move pimpleFoam's $\mathrm{Re}_\tau$ towards the DNS (392)?

## Setup
- `FOAM_SET='constant/turbulenceProperties:simulationType=laminar' T_HALF=500 MPIRUN_FLAGS='--bind-to none' run_accuracy.sh 4 o007-v-nosgs` (O-007 branch).
- Stock v2606 case otherwise. The initial field is consistent (renumbered with the mesh). 4 ranks, `simple (1 2 2)`.
- $t = 0$–1500. The `fieldAverage` halves are (500, 1000] and (1000, 1500], so the transient [0, 500] is discarded.
- `to_profile.py --start 500 --times 1000 1500`: force-based $u_\tau$, joint $x$-$z$-$t$ centring.
- The dictionary edits are in `log.foamSet`.
- The machine was busy, so the ExecutionTime is not a measurement.

## Result
- $\mathrm{Re}_\tau$ = 353.5 (halves 353.03,354.06).
- Reference: o007-consistent (stock, $\Delta t$ 0.2, same start) gives 347.4 over the same window (500, 1500].
- The 250-unit windows are in `forcing_retau.txt`; the window-to-window sd is ~3.5 for the reference.
- Wall stress: `to_profile.txt` (force vs viscous wall gradient, $\nu_t$ at the wall).
- Profile errors: `errors.json`.

## Conclusion
See docs/reports/openfoam-baseline-scrutiny.md §3.
