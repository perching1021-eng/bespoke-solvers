## Question
A-007: with a CFL-adaptive time step (`time.cfl`), which target gives the same statistics as the fixed $\Delta t = 0.3$ that A-006
found accurate on the stock mesh? This run uses target **1.0**, re-checked every step.

## Setup
- Binary `b588cb3-dirty`: the A-007 code as committed in 8af036e/0b2fd87, built with `-DCH395_WARNINGS_AS_ERRORS=ON` (results/build-a006).
  Mesh 40 x 50 x 30, WALE, 2 ranks x 12 threads (1 x 2 x 1), `--bind-to none`.
- The same start and window as the a006 runs: the developed field at $t = 4000$ (results/a001/new/restart.bin). 8417 steps
  ($t = 4000$–6483), the first 1683 discarded, statistics every 7 steps over $t = 4494$–6483 (~1990 time units), with halves.
- `--set time.cfl=1.0` (`time.cfl_every` 1, `time.dt_max` 1.0). Statistics weighted by time.
- Accuracy only, not a timing.

## Result
Mean $\Delta t$ 0.2950 (min 0.194, max 0.370). Against `a006-dt0-3` (criterion $|\Delta\varepsilon_q| \le 2\sqrt{\sigma_q^2+\sigma_{q,\mathrm{ref}}^2}$):

| run | $U^+$ | $u'^+$ | $v'^+$ | $w'^+$ | $-\overline{u'v'}^+$ | $\mathrm{Re}_\tau$ (h1, h2) | verdict |
|---|---|---|---|---|---|---|---|
| fixed $\Delta t$ 0.3 (`a006-dt0-3`) | 0.0289±0.0016 | 0.0728±0.0065 | 0.1519±0.0061 | 0.2107±0.0090 | 0.0232±0.0078 | 390.7 (390.4, 390.9) | reference |
| **target 1.0** | 0.0253±0.0028 | 0.0820±0.0057 | 0.1525±0.0052 | 0.2025±0.0062 | 0.0258±0.0049 | 389.9 (389.4, 390.4) | within $2\sigma$ |
| target 1.2 (`a007-cfl1-2`) | 0.0231±0.0008 | 0.0794±0.0060 | 0.1563±0.0031 | 0.1947±0.0075 | 0.0225±0.0069 | 388.7 (390.1, 387.4) | outside: $U^+$ |

## Conclusion
- Target 1.0 reproduces the $\Delta t = 0.3$ statistics. Its mean step (0.295) is the same as the fixed step: on the stock mesh the
  adaptive step buys no speed. It buys transfer: the same rule holds the same CFL on refined meshes and at the hold-outs, where a
  fixed $\Delta t$ does not (`a008-z2` vs `a008-z2-dt02`).
- Why not 1.2: at fixed $\Delta t = 0.3$ the max CFL *fluctuates* (logged every 250 steps: mean 1.01, range 0.87–1.23). An adaptive
  step pins it at the target all the time, so the fair target is the time-mean of the fixed run's max CFL, not its peak.
- Halves split by sample count differ by 1.3 % in simulated time (988 vs 1001 units).
