## Question
T-017: our solver on the stock 40×50×30 mesh with the adopted time-step rule `time.cfl = 1.0` (A-007), for the v0 accuracy report.

## Setup
A-007 binary (`0b2fd87-dirty`), WALE, 2 ranks × 6 threads. Restart from the developed field at $t = 4000$ (results/a001/new/restart.bin).
Stage 1: 1700 steps, no statistics (~500 time units). Stage 2: 6637 steps, statistics every 7 steps over $t = 4499$–6460 (~1960 time
units, ~15.2 eddy turnovers), with halves.

## Result
$\varepsilon_q$: $U^+$ 0.0253±0.0029, $u'^+$ 0.0820±0.0057, $v'^+$ 0.1520±0.0055, $w'^+$ 0.2022±0.0065, $-\overline{u'v'}^+$ 0.0255±0.0051;
$\mathrm{Re}_\tau$ 389.9 (389.5, 390.4). Mean $\Delta t$ 0.295. Within $2\sigma$ of fixed $\Delta t = 0.3$ (`a006-dt0-3`), and the same
as `a007-cfl1-0` (same start, slightly different window).

## Conclusion
Reproduces A-007. On this mesh $w'^+$ fails the ADR-0003 bar (0.202 + 2·0.0065 > 0.145); see `docs/reports/v0-accuracy.md`.
