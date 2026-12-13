# Run: o017-v8c-absolute (v8c's projection, unchanged, exported as absolute times for both codes; PROJECTED, network ASSUMED)

**Why:** orch's ask (06:58 UTC). Aniruddh wants a classic strong-scaling plot, absolute time against cores for both codes, and v8c's
record holds only the ratios.

**What:**
- `proj_abs.py` executes `o017-layout-projection-v8c`'s `proj.py` as is, with its outputs redirected. So the inputs, calibration,
  latency exposure (ours 1.137), network (ASSUMED) and model are all v8c's.
- It then calls the same projection as v8c's `run()` and keeps both codes' results instead of only their ratio.
- Output: `proj_abs.json` (every field) and `proj_abs.md` (the tables below). `v8c-proj-published.json` is v8c's `proj.json`, copied for
  the check.
- Run from the repo root: `python3 results/o017abs/proj_abs.py .collab/coord/runs/2026-12-13-aniruddh-o017-layout-projection-v8c`.

**Definitions:**
- **Strong:** a fixed problem of $10^9$ pimpleFoam cells, which is $6.84\times10^9$ of ours (the accuracy meshes' cell ratio, 60×76×90
  against 40×50×30 per box).
- **Weak:** 4 boxes per rank, i.e. 240k pimpleFoam cells and 1.64 M of ours per rank.
- **Δt:** ours 0.174 (v8c's, from scorecard v2's accuracy run), pimpleFoam 0.2.
- **T/t** = $T_\text{step}/\Delta t$, seconds of wall time per unit of simulated time.
- **R** = pimpleFoam T/t ÷ ours T/t.
- Ours: the v8c mixed row (sized blocks, multigrid, FP32 cycles). Its parts are compute $t_\text{comp}$, latency $t_\text{lat}$ and
  bandwidth $t_\text{bw}$.

**Check:** R recomputed from these absolute numbers equals v8c's published strong and weak rows **bit for bit** at every p
(`reproduces_v8c_exactly: true` in `proj_abs.json`, the last column below).

**strong** (ours: v8c mixed, sized blocks; times in s; T/t = T_step / Δt, s per unit simulated time)

| p | ours cells/rank | ours T_step | t_comp | t_lat | t_bw | ours T/t | OF cells/rank | OF T_step | OF T/t | R = OF/ours | v8c published |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1e+03 | 6,840,000 | 2.535 | 2.29 | 0.00655 | 0.242 | 14.58 | 1,000,000 | 4.119 | 20.6 | 1.4129 | 1.4129 |
| 3e+03 | 2,280,000 | 0.9085 | 0.762 | 0.0068 | 0.139 | 5.224 | 333,333 | 1.436 | 7.178 | 1.3739 | 1.3739 |
| 1e+04 | 684,000 | 0.2851 | 0.202 | 0.00704 | 0.0764 | 1.64 | 100,000 | 0.3479 | 1.739 | 1.0608 | 1.0608 |
| 3e+04 | 228,000 | 0.1065 | 0.0556 | 0.00676 | 0.0442 | 0.6126 | 33,333 | 0.1472 | 0.7361 | 1.2017 | 1.2017 |
| 1e+05 | 68,400 | 0.0462 | 0.0146 | 0.00738 | 0.0242 | 0.2657 | 10,000 | 0.06049 | 0.3025 | 1.1383 | 1.1383 |
| 3e+05 | 22,800 | 0.02648 | 0.0048 | 0.00763 | 0.0141 | 0.1523 | 3,333 | 0.04341 | 0.217 | 1.4251 | 1.4251 |
| 1e+06 | 6,840 | 0.01713 | 0.00162 | 0.00778 | 0.00773 | 0.0985 | 1,000 | 0.03623 | 0.1812 | 1.8393 | 1.8393 |

**weak** (ours: v8c mixed, sized blocks; times in s; T/t = T_step / Δt, s per unit simulated time)

| p | ours cells/rank | ours T_step | t_comp | t_lat | t_bw | ours T/t | OF cells/rank | OF T_step | OF T/t | R = OF/ours | v8c published |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1e+03 | 1,641,600 | 0.6733 | 0.549 | 0.00611 | 0.118 | 3.872 | 240,000 | 1.051 | 5.256 | 1.3575 | 1.3575 |
| 3e+03 | 1,641,600 | 0.6735 | 0.549 | 0.00636 | 0.118 | 3.873 | 240,000 | 1.054 | 5.268 | 1.3601 | 1.3601 |
| 1e+04 | 1,641,600 | 0.6742 | 0.549 | 0.00704 | 0.118 | 3.877 | 240,000 | 1.056 | 5.28 | 1.3618 | 1.3618 |
| 3e+04 | 1,641,600 | 0.6743 | 0.549 | 0.00719 | 0.118 | 3.878 | 240,000 | 1.057 | 5.287 | 1.3632 | 1.3632 |
| 1e+05 | 1,641,600 | 0.675 | 0.549 | 0.00782 | 0.118 | 3.882 | 240,000 | 1.06 | 5.299 | 1.3653 | 1.3653 |
| 3e+05 | 1,641,600 | 0.6756 | 0.549 | 0.0085 | 0.118 | 3.885 | 240,000 | 1.062 | 5.311 | 1.3669 | 1.3669 |
| 1e+06 | 1,641,600 | 0.6758 | 0.549 | 0.00865 | 0.118 | 3.886 | 240,000 | 1.063 | 5.317 | 1.3680 | 1.3680 |

R recomputed from these absolute numbers equals v8c's published rows bit for bit: True

**Reading** (PROJECTED, network ASSUMED):
- Strong, from $10^3$ to $10^6$ ranks: ours goes from 14.6 to 0.099 s per unit simulated time (148× for 1000× the ranks), and
  pimpleFoam from 20.6 to 0.181 (114×).
- Ours is compute-bound up to $3\times10^4$. At $10^5$ the bandwidth term is the largest; at $10^6$ latency and bandwidth are about equal
  (7.8 ms each).
- Weak: flat for both codes, within 0.4 % (ours) and 1.2 % (pimpleFoam) from $10^3$ to $10^6$.
- Caveats as in v8c: one desktop at np 4 calibrates the compute, and the network is assumed.
- **Kinks:** the per-cell compute cost is taken from the measured block size nearest in $\log n$ (v8c's picking), so the strong curves have
  small kinks between calibration points. For example, $3\times10^3 \to 10^4$ looks slightly superlinear for both codes. Read the
  curve between points as piecewise, not as a fitted trend.
