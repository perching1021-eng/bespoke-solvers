# Run: t008-noise-of-x4-lab-12900k-2 (T-008)

**Question:** how much does pimpleFoam's time per step vary from run to run on lab desktop `aniruddh-lab-12900k-2`, and does it match
`aniruddh-lab-12900k` (d1)? Same test as `t008-noise-of-x4-lab-12900k`.

**Setup:**
- 10 repeats of `SIZE=x4 cases/channel395/openfoam/run_baseline.sh 1 45`: stock numerics, dt 0.2, tiled turbulent start, 5 warm-up
  steps excluded. Pinned to P-core 0.
- Build: branch `aniruddh/O-014-lab-machines-2-5` at 2e221aa (main 647a824 plus the machine files; the only
  solver difference from main 434e608, which built d1's records, is a comment in `core/procgrid.hpp`), built on aniruddh-lab-12900k-2 itself, Release,
  `-march=native`. MPI, FFTW and OpenFOAM v2606 are copied from `aniruddh-lab-12900k` (same paths, same CPU; see the machine file).
- Governor `powersave` (EPP `balance_performance`), thermald active, whole machine idle (queue slot X). Peak package 59 °C, peak
  board sensor (`gigabyte_wmi` temp5) 54 °C, package-throttle counter +0 (`clocks.txt`, one line a minute).
- The record's hostname is replaced by the machine id (`results/redact_host.py`).
- **Disclosure:** the 1-minute load was 2.18 at the start, left over from this job's own previous series (the T-008 job runs triad,
  then ours, then pimpleFoam back to back, as on d1). No other process ran.

**Result:** time per step in ms, repeats 0–9 in order:
333.1, 329.5, 330.0, 329.5, 329.7, 328.5, 327.7, 330.0, 329.0, 331.3.

| median | spread (max − min)/median of run wall times | stdev / mean of time per step | d1 median |
|---|---|---|---|
| 329.6 ms | 1.5 % | 0.45 % | 332.4 ms |

**Conclusion:** stable to 1.5 % (gate 5 %), and the median is -0.8 % from d1's. Timings from this machine
and d1 can be pooled as replicates on identical hardware. Confidence: high.
