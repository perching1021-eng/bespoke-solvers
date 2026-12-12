# Run: o016-timers-last-stock-m60x76x90-lab-12900k-2 (O-016)

**Question:** time per step and phase timers of our solver with `time.pressure_stages=last` at stock (60×76×90 per box), on an idle
lab desktop. The `all` and `last` records of the same size are a pair; this note is the same in both.

**Setup:**
- The `bench/perf_channel395.sh` settings: laminar start, `time.cfl` 1.0, FFTW measure + wisdom, `run.dims` mpi, the same step counts
  (stock 410, x4 125, x16 60; 5 warm-up). np 1, 2, 4 × 5 repeats, pinned to P-cores (`bindings.txt`).
- Build b243259 (#56), Release, `-march=native`, on `aniruddh-lab-12900k-2`, queue job 230-X (slot X: whole machine idle,
  load < 1.0 at start). Clocks and temperatures are in `clocks.txt`. The hostname is replaced by the machine id.
- `last` uses guess `previous`. The cost per step does not depend on the guess; accuracy is in `o016-ab-m60x76x90` and `o016-cfl05-m60x76x90`.

**Result** (ms per step, median of 5, spread = (max − min)/median of wall times; phase times = median timer share × time per step):

| np | `all` | `last` | last/all | `poisson` all → last | `transpose` all → last |
|---|---|---|---|---|---|
| 1 | 93.8 (0.4 %) | 73.4 (0.2 %) | 0.782 | 30.2 → 10.2 | 6.7 → 2.3 |
| 2 | 51.2 (0.2 %) | 38.6 (0.3 %) | 0.753 | 18.4 → 6.2 | 5.1 → 1.8 |
| 4 | 30.1 (0.4 %) | 21.4 (0.3 %) | 0.711 | 12.1 → 4.1 | 3.9 → 1.3 |

**Conclusion:**
- `last` cuts `poisson` by exactly 3× (one solve instead of three), and with it `transpose`.
- The step falls by 22–33 %, more at higher np, where the transposes weigh more.
- This is the compute part the step-1 projection assumed for O-016+ (2/3 of the Poisson work removed); it is now measured.
- Per unit of simulated time, `last` pays off only if it runs at nearly the same CFL as `all`. At CFL 1 its accuracy fails
  (`o016-cfl05-m60x76x90`); the largest accurate CFL is being measured.
- Desktop timing is reported, not the adoption criterion (rule 10). Confidence: high (spreads ≤ 1.2 %).
