# Run: t008-noise-ours-x4-lab-12900k-5 (T-008)

**Question:** how much does our solver's time per step vary from run to run on lab desktop `aniruddh-lab-12900k-5`, and does it match
`aniruddh-lab-12900k` (d1)? Same test as `t008-noise-ours-x4-lab-12900k`.

**Setup:**
- 10 repeats of the T-018 ours x4 np 1 command: 80×50×120, the T-017 40×50×60 recipe at x4, FFTW measure with wisdom, 125 steps,
  5 warm-up steps excluded. Pinned to P-core 0.
- Build: branch `aniruddh/O-014-lab-machines-2-5` at 2e221aa (main 647a824 plus the machine files; the only
  solver difference from main 434e608, which built d1's records, is a comment in `core/procgrid.hpp`), built on aniruddh-lab-12900k-5 itself, Release,
  `-march=native`. MPI, FFTW and OpenFOAM v2606 are copied from `aniruddh-lab-12900k` (same paths, same CPU; see the machine file).
- Governor `powersave` (EPP `balance_performance`), thermald active, whole machine idle (queue slot X). Peak package 65 °C, peak
  board sensor (`gigabyte_wmi` temp5) 70 °C, package-throttle counter +0 (`clocks.txt`, one line a minute).
- The record's hostname is replaced by the machine id (`results/redact_host.py`).
- **Disclosure:** the 1-minute load was 5.37 at the start, left over from this job's own previous series (the T-008 job runs triad,
  then ours, then pimpleFoam back to back, as on d1). No other process ran.

**Result:** time per step in ms, repeats 0–9 in order:
110.5, 110.1, 111.2, 110.5, 110.1, 109.6, 111.1, 110.5, 111.8, 111.9.

| median | spread (max − min)/median of run wall times | stdev / mean of time per step | d1 median |
|---|---|---|---|
| 110.5 ms | 1.8 % | 0.69 % | 109.6 ms |

**Conclusion:** stable to 1.8 % (gate 5 %), and the median is +0.8 % from d1's. Timings from this machine
and d1 can be pooled as replicates on identical hardware for short or low-rank runs only: under one sustained 8-rank run its board sensor passed 105 °C (FAILED log line 14:46 UTC, machine file), so it is excluded from long loaded runs. Confidence: high.
