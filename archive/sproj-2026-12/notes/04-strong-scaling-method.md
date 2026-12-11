---
tags: [method, scaling, notes]
---
# 04 · Strong scaling, done carefully on a laptop

**Definitions.** Fixed problem, $N$ ranks:
$$S(N)=\frac{T(1)}{T(N)},\qquad E(N)=\frac{S(N)}{N},\qquad \text{Amdahl: } S(N)\le\frac{1}{f_s+(1-f_s)/N}.$$
$T$ = wall time **per time step**, after warm-up and averaged over the measured steps, never total runtime (that includes mesh reading and decomposition).

## Laptop pitfalls (each can fake or hide a speedup)
1. **Turbo boost.** One busy core clocks higher than eight busy cores. $T(1)$ looks good and the efficiency looks bad. Record the clocks, or pin the frequency if you can (`cpupower frequency-set`, needs root).
2. **Hybrid P/E cores** (Intel 12th gen+). One rank on a slow E-core makes every other rank wait every step (bulk-synchronous). `env_check.sh` flags differing max clocks. Run P-cores only first, and treat E-cores as a separate experiment. *That waiting is exactly what asynchronous methods target, a nice demo for the prof.* **Your laptop is one** (4 P + 4 E). `run_strong.sh` therefore uses P-cores only by default (`CORES=p`: ranks 1, 2, 4); `CORES=all` adds the E-cores, which take ranks 5–8 (checked with `--report-bindings`, 2026-12-08).
3. **Thermal throttling.** Interleave repeats (the runner does), add cooldowns, keep the laptop plugged in with good airflow.
4. **Hyperthreads.** Count physical cores only. Two ranks on one core share execution units.
5. **Pinning.** `--bind-to core --map-by core` (default in `run_strong.sh`). Without it, ranks migrate between cores and the timings get noisy.
6. **Iteration counts change with $N$** (processor-local preconditioners, see [[02-parallel-openfoam]]). Report pressure iterations per step next to the timing, otherwise a "communication improvement" may really be an iteration-count change.
7. **CPU vs wall time.** `ExecutionTime` is CPU time. With MPI busy-polling it tracks wall time; if the two diverge, something is sleeping or waiting.

## What a good result table has
Ranks · time/step · speedup · efficiency · pressure iterations/step · repeat spread · cells/rank. `parse_logs.py` writes all of these except cells/rank, which is `nCells` from `benchcase.info` divided by the ranks.
