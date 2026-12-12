# Run: t008-noise-ours-x4-lab-12900k-2 (T-008)

**Question:** how much does our solver's time per step vary from run to run on lab desktop `aniruddh-lab-12900k-2`, and does it match
`aniruddh-lab-12900k` (d1)? Same test as `t008-noise-ours-x4-lab-12900k`.

**Setup:**
- 10 repeats of the T-018 ours x4 np 1 command: 80×50×120, the T-017 40×50×60 recipe at x4, FFTW measure with wisdom, 125 steps,
  5 warm-up steps excluded. Pinned to P-core 0.
- Build: branch `aniruddh/O-014-lab-machines-2-5` at 2e221aa (main 647a824 plus the machine files; the only
  solver difference from main 434e608, which built d1's records, is a comment in `core/procgrid.hpp`), built on aniruddh-lab-12900k-2 itself, Release,
  `-march=native`. MPI, FFTW and OpenFOAM v2606 are copied from `aniruddh-lab-12900k` (same paths, same CPU; see the machine file).
- Governor `powersave` (EPP `balance_performance`), thermald active, whole machine idle (queue slot X). Peak package 59 °C, peak
  board sensor (`gigabyte_wmi` temp5) 57 °C, package-throttle counter +0 (`clocks.txt`, one line a minute).
- The record's hostname is replaced by the machine id (`results/redact_host.py`).
- **Disclosure:** the 1-minute load was 2.95 at the start, left over from this job's own previous series (the T-008 job runs triad,
  then ours, then pimpleFoam back to back, as on d1). No other process ran.

**Result:** time per step in ms, repeats 0–9 in order:
110.9, 110.2, 110.2, 110.2, 109.7, 110.4, 110.8, 111.2, 111.5, 109.5.

| median | spread (max − min)/median of run wall times | stdev / mean of time per step | d1 median |
|---|---|---|---|
| 110.3 ms | 1.8 % | 0.58 % | 109.6 ms |

**Conclusion:** stable to 1.8 % (gate 5 %), and the median is +0.6 % from d1's. Timings from this machine
and d1 can be pooled as replicates on identical hardware. Confidence: high.
