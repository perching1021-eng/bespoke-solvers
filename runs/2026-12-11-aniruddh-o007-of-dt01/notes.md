## Question
O-007 sensitivity: does halving pimpleFoam's time step (0.2 → 0.1) move its $\mathrm{Re}_\tau$ towards the DNS (392)?

## Setup
- `DT=0.1 T_HALF=500 MPIRUN_FLAGS=--bind-to none run_accuracy.sh 4 o007-v-dt01` (O-007 branch, script as in commit ac06354).
- Stock v2606 case otherwise. The initial field is consistent (renumbered with the mesh). 4 ranks, `simple (1 2 2)`.
- $t = 0$–1500 (15000 steps). The `fieldAverage` halves are (500, 1000] and (1000, 1500], so the transient [0, 500] is discarded.
- `to_profile.py --start 500 --times 1000 1500`: force-based $u_\tau$, joint $x$-$z$-$t$ centring.
- The machine was busy, so the ExecutionTime in the log is not a measurement.

## Result
- $\mathrm{Re}_\tau$ = 350.8 (halves 351.9, 349.7). The reference run at $\Delta t = 0.2$ (o007-consistent, same start) gives 347.4
  over the same window (500, 1500].
- The window-to-window sd of 250-unit windows is ~3.5 (`forcing_retau.txt`).
- The force $u_\tau$ and the viscous wall-gradient $u_\tau$ agree to 9e-5. $\nu_t/\nu$ at the first cells is ~2e-4.
- Profile errors: `errors.json`.

## Conclusion
Halving $\Delta t$ moves $\mathrm{Re}_\tau$ by +1 %, about the size of the window spread. The time step is not why pimpleFoam sits
12 % below the DNS.
