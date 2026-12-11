## Question
A-007: does a CFL-adaptive time step with target **1.2** (the peak CFL of the accurate fixed $\Delta t = 0.3$ run) give the same
statistics as that run?

## Setup
- Binary `b588cb3-dirty` (the A-007 code, as committed in 8af036e/0b2fd87). Mesh 40 x 50 x 30, WALE, 2 ranks x 12 threads,
  `--bind-to none`.
- The developed field at $t = 4000$ (results/a001/new/restart.bin). 7163 steps ($t = 4000$–6551), the first 1433 discarded,
  statistics every 6 steps over $t = 4512$–6551 (~2040 time units), with halves.
- `--set time.cfl=1.2` (`time.cfl_every` 1). Logged CFL (every 250 steps, after the step): 1.11–1.26.

## Result
Mean $\Delta t$ 0.3562 (min 0.240, max 0.468). Against `a006-dt0-3`:
$\varepsilon_{U^+}$ 0.0231±0.0008 vs 0.0289±0.0016, which is **outside** $2\sigma$. The other four are within $2\sigma$.
$\mathrm{Re}_\tau$ is 388.7 (390.1, 387.4) vs 390.7. The table is in `a007-cfl1-0`.

## Conclusion
Target 1.2 is too large. The lower $\varepsilon_{U^+}$ comes from $\mathrm{Re}_\tau$ moving, as at fixed $\Delta t = 0.4$. That is
time-step error cancelling against the LES error, not accuracy. The adopted target is 1.0 (`a007-cfl1-0`).
