# Run: o016-mpicount-last (O-016)

**Question:** how many MPI calls and bytes does one step make with `time.pressure_stages=last`? O-016 requires the all-to-alls per step
to drop from 12 to 4 exactly with `last`.

**Setup:**
- 60×76×90 (scorecard mesh), from `results/o009/s1/restart.bin`, `time.cfl` 1.0, 40 steps (5 warm-up), np 4, `--mpicount`
  (`bench/mpicount/libmpicount.so`: counts every MPI call of the whole run, setup included).
- Build: branch `aniruddh/O-016-pressure-once` (uncommitted working tree on top of main e441de9, the change under test), Release,
  `-march=native`, on `aniruddh-laptop`.
- **Timing is not valid in this record:** the O-016 accuracy runs (4 ranks) were running on the same machine, and the ranks were
  not pinned (`--oversubscribe`). Only the counts matter here; they do not depend on load.

**Result** (per rank, whole run of 40 steps; the solver's own counters in `run.json` agree):

| | `all` | `last` |
|---|---|---|
| all-to-alls | 480 (12 per step) | **160 (4 per step)** |
| all-to-all bytes per step | 3 720 960 | 1 240 320 (÷ 3) |
| Poisson solves per step (`projections_per_step`) | 3 | 1 |
| halo exchanges per step | 10.06 | 6.06 |
| Allreduce-class collectives, whole run | 183 | 183 |

**Conclusion:** `last` removes exactly 8 of the 12 all-to-alls and two thirds of their bytes, plus 4 of the 10 halo exchanges per
step (`project`'s exchange of $ and of $\phi$, twice). The global reductions are unchanged (flow-rate forcing once per stage, CFL).
These are the counts the `bench/model` projection uses. Confidence: high (exact counts).
