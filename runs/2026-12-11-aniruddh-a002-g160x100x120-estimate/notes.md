# Run: a002-g160x100x120-estimate

**Question:** A-002 (T-013/T-014): time per step, poisson and halo timers on 160x100x120 at 1/2/4 P-core ranks, FFTW estimate (powersave governor)
**Setup:**
- PR #20 build (`d0c9731`, Release, `-O3 -march=native`). OpenMPI 5.0.11, ranks bound to P-cores 0–3 (`--map-by pe-list=0,1,2,3:ordered --bind-to core`; checked with `--report-bindings`: pe-list ids are core ids). 1 OpenMP thread per rank.
- Governor `powersave` (no sudo to change it). The machine was otherwise idle: load 0.4 at the start.
- Laminar start with fixed $\Delta t = 0.05$. The cost per step does not depend on the flow (direct Poisson solver). No output.
- 5 warm-up steps excluded. Phase times are the `max` over ranks of the solver timers, divided by the measured steps.
- `measure` reads a wisdom file per (mesh, np), written beforehand by an untimed 6-step run (`results/a002/wisdom/`).

**Result (all 8 records; table in `results/a002/tables.md`, script `results/a002/analyse.py`):**
- **FFTW measure vs estimate:** the step is 0–6 % faster (median about 2 %) and the Poisson phase 0–15 % faster. Planning without wisdom
  costs 0.1–0.7 s. The benchmark recipe therefore uses measure + wisdom (`poisson.fftw_plan=measure`, `poisson.fftw_wisdom`).
- **Halo cost (T-013):** 1–3.5 % of a step at 1, 2 and 4 ranks on every mesh. There are 10 exchanges and 40–50 messages per step.
  With 1 rank the periodic copies still go through the exchange.
- **Poisson time vs N (T-014), measure plans, per cell per step:**
  - 74, 90, 103 and 104 ns at 0.06M, 0.24M, 0.96M and 1.92M cells on 1 rank;
  - 24, 42, 57 and 60 ns on 4 ranks.
  - Above 0.24M cells the working set leaves the cache. 4 ranks then give only 1.7–1.8x on the Poisson phase, because memory
    bandwidth saturates at about 2 cores (`bench/machines/aniruddh-laptop.md`).

**Caveats:**
- 80x100x120 at np 1 has a spread above the 5 % gate (7.6 % estimate, 12.8 % measure). The cause is one slow repeat (308 ms vs
  272–280 ms), so that point's estimate/measure ratio is within noise.
- Laptop numbers only: rule 10 says to judge by the target, where the transposes, not the halo, dominate the communication.
