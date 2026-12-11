# Bespoke v0 vs OpenFOAM: laptop performance evidence (T-018, machine 1 of 2, 2026-12-11)

> **No speedup is stated in this report.** `bench/score.py` says **NOT CLAIMABLE** (§4), so by ADR-0007 and CLAUDE.md rule 5 no ratio
> of the two codes' costs may be quoted, here or elsewhere, until it says CLAIMABLE. The tables give each code's own measured cost,
> with its run record.

## 1. What was measured
`bench/perf_channel395.sh aniruddh-laptop` (PR #23) ran both codes at the three spec sizes.

**Sizes:** the stock box ($4\delta \times 2\delta \times 2\delta$) replicated in $x$ and $z$: stock, ×4 and ×16 (`bench/eval/spec.json`
`performance.sizes`).

**Common settings:**
- np 1, 2, 4 on the P-cores of an i5-12450H, one thread per rank, `--bind-to core --map-by core` (core ids 0–3 are the P-cores).
- 5 repeats per point; median and spread $(\max-\min)/\text{median}$.
- Night runs on an otherwise idle machine. Governor `powersave`: the agent cannot change it.

**Our solver:**
- the scorecard configuration from T-017: 40×50×60 cells per box and `time.cfl = 1.0` (A-007);
- FFTW `measure` with a wisdom file (A-002);
- wall time per step from `run.json`.

**pimpleFoam (v2606):**
- stock numerics and mesh (40×50×30 per box), $\Delta t = 0.2$ (A-009: the largest step within its own $2\sigma$);
- starts from the stock turbulent field, tiled for ×4/×16 (`tile_case.py`), because GAMG's iteration count depends on the flow;
- `simple` decomposition with the same pencils as ours;
- `ExecutionTime` per step.

**Cost** follows ADR-0005: core-seconds per eddy turnover, $C = p\,T_\text{step}/(\Delta t\,u_\tau/\delta)$, with nominal
$u_\tau/\delta = 395\nu$.
- For our solver, $\Delta t$ is the mean adaptive step of the accuracy run `t017-z2-cfl10` (0.2725), not of these short laminar-start
  runs. Our cost per step does not depend on the flow.
- Each code runs on the mesh its accuracy evidence uses (ADR-0005 counts grid size fairly). Ours has twice the cells per box.

## 2. Our solver (`perf-ours-{stock,x4,x16}-aniruddh-laptop`)
| size | cells | np | ms per step (spread %) | core-s per eddy turnover | strong-scaling efficiency |
|---|---|---|---|---|---|
| stock | 0.12M | 1 | 31.9 (0.8) | 14.8 | 1.00 |
| stock | 0.12M | 2 | 17.5 (0.9) | 16.2 | 0.91 |
| stock | 0.12M | 4 | 10.5 (0.8) | 19.5 | 0.76 |
| ×4 | 0.48M | 1 | 132.8 (**5.1**) | 61.7 | 1.00 |
| ×4 | 0.48M | 2 | 79.9 (2.4) | 74.2 | 0.83 |
| ×4 | 0.48M | 4 | 53.6 (1.4) | 99.6 | 0.62 |
| ×16 | 1.92M | 1 | 550.1 (3.7) | 255.5 | 1.00 |
| ×16 | 1.92M | 2 | 336.6 (0.6) | 312.7 | 0.82 |
| ×16 | 1.92M | 4 | 243.0 (2.5) | 451.5 | 0.57 |

Weak scaling (stock on 1 rank → ×4 on 4 ranks, same cells per rank): 31.9 → 53.6 ms, efficiency 0.59.

## 3. pimpleFoam (`perf-of-{stock,x4,x16}-aniruddh-laptop`)
| size | cells | np | ms per step (spread %) | core-s per eddy turnover | strong-scaling efficiency |
|---|---|---|---|---|---|
| stock | 0.06M | 1 | 96.6 (0.9) | 61.1 | 1.00 |
| stock | 0.06M | 2 | 62.5 (1.2) | 79.1 | 0.77 |
| stock | 0.06M | 4 | 47.1 (1.4) | 119.2 | 0.51 |
| ×4 | 0.24M | 1 | 438.0 (0.6) | 277.2 | 1.00 |
| ×4 | 0.24M | 2 | 315.4 (0.7) | 399.2 | 0.69 |
| ×4 | 0.24M | 4 | 251.5 (0.5) | 636.8 | 0.44 |
| ×16 | 0.96M | 1 | 1930.5 (1.4) | 1221.9 | 1.00 |
| ×16 | 0.96M | 2 | 1474.2 (0.9) | 1866.1 | 0.65 |
| ×16 | 0.96M | 4 | 1247.4 (0.6) | 3157.9 | 0.39 |

Weak scaling (stock on 1 rank → ×4 on 4 ranks): 96.6 → 251.5 ms, efficiency 0.38.

## 4. Scorecard status (`bench/score.py`, manifest `results/eval/scorecard-v0/manifest.json`)
**NOT CLAIMABLE.** Accuracy passes every quantity and $\mathrm{Re}_\tau$ (T-017). The chan590 hold-out passes with no retuned keys
(O-001). Three items remain open:
1. **The spec's minimum averaging window is unset.** It is filled in a `bench/eval` PR after ADR-0003 (PR #16) is approved. Our
   window is 16.1 eddy turnovers, against the proposed minimum of 15.
2. **Record quality:** ours at ×4, np 1, has a spread of 5.1 % (gate 5 %).
   - The median repeats to < 1 % across three attempts (132.6–132.8 ms; all attempts are kept, see the record's notes).
   - The slow repeats are sustained ~5 % slowdowns, likely frequency or hyper-thread contention from the desktop session under
     `powersave`.
   - Repeat this on a quiet machine with the `performance` governor (needs a human).
3. **Replication:** the second laptop has to run the same script, and the two machines must agree within 25 % (ADR-0007 gate 6).

## 5. Reading the numbers (laptop, not target)
- **Both codes are memory-bandwidth-bound here.** Strong-scaling efficiency at 4 ranks falls as the problem leaves the cache: ours
  0.76 → 0.57, pimpleFoam 0.51 → 0.39.
  - A-002 shows the same effect in our Poisson phase (`a002-g*`): 24 ns per cell per step on 4 ranks at 0.06M cells, 60 ns at 1.92M.
  - On this laptop the memory bandwidth saturates at about 2 cores (`bench/machines/aniruddh-laptop.md`; that number has no run
    record yet, T-008).
  - Laptop scaling efficiency is therefore not a communication result, and it does not predict the cluster (CLAUDE.md rule 10).
- **Our halo exchange costs 1–3.5 % of a step** at ≤ 4 ranks (A-002). At the target, the pressure transposes (all-to-alls) dominate
  communication. Their measured counts per step feed `bench/model` (score.py §4: needs `--mpicount` records, O-004).
- **Next for performance** (after CLAIMABLE, per O-014):
  - a transpose timer and a process-grid sweep (A-003);
  - the roofline of `Channel::rhs` (A-005);
  - [anisotropic-les-length-scale](../../kb/techniques/anisotropic-les-length-scale.md), which might let the stock mesh pass $w'$ and
    halve our cells.
