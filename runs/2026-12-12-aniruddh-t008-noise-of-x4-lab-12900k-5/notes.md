# Run: t008-noise-of-x4-lab-12900k-5 (T-008)

**Question:** how much does pimpleFoam's time per step vary from run to run on lab desktop `aniruddh-lab-12900k-5`, and does it match
`aniruddh-lab-12900k` (d1)? Same test as `t008-noise-of-x4-lab-12900k`.

**Setup:**
- 10 repeats of `SIZE=x4 cases/channel395/openfoam/run_baseline.sh 1 45`: stock numerics, dt 0.2, tiled turbulent start, 5 warm-up
  steps excluded. Pinned to P-core 0.
- Build: branch `aniruddh/O-014-lab-machines-2-5` at 2e221aa (main 647a824 plus the machine files; the only
  solver difference from main 434e608, which built d1's records, is a comment in `core/procgrid.hpp`), built on aniruddh-lab-12900k-5 itself, Release,
  `-march=native`. MPI, FFTW and OpenFOAM v2606 are copied from `aniruddh-lab-12900k` (same paths, same CPU; see the machine file).
- Governor `powersave` (EPP `balance_performance`), thermald active, whole machine idle (queue slot X). Peak package 69 °C, peak
  board sensor (`gigabyte_wmi` temp5) 64 °C, package-throttle counter +0 (`clocks.txt`, one line a minute).
- The record's hostname is replaced by the machine id (`results/redact_host.py`).
- **Disclosure:** the 1-minute load was 1.77 at the start, left over from this job's own previous series (the T-008 job runs triad,
  then ours, then pimpleFoam back to back, as on d1). No other process ran.

**Result:** time per step in ms, repeats 0–9 in order:
332.1, 334.4, 331.3, 329.7, 329.0, 328.7, 328.2, 328.5, 327.7, 329.2.

| median | spread (max − min)/median of run wall times | stdev / mean of time per step | d1 median |
|---|---|---|---|
| 329.1 ms | 1.8 % | 0.63 % | 332.4 ms |

**Conclusion:** stable to 1.8 % (gate 5 %), and the median is -1.0 % from d1's. Timings from this machine
and d1 can be pooled as replicates on identical hardware for short or low-rank runs only: under one sustained 8-rank run its board sensor passed 105 °C (FAILED log line 14:46 UTC, machine file), so it is excluded from long loaded runs. Confidence: high.
