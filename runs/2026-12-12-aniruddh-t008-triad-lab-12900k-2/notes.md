# Run: t008-triad-lab-12900k-2 (T-008)

**Question:** does lab desktop `aniruddh-lab-12900k-2` give the same memory bandwidth as `aniruddh-lab-12900k` (d1) to 1–8 pinned
P-core ranks and to 16 ranks on P+E cores? It is the same model, and its DIMM layout is not readable without root, so this record is
the check. Same test as `t008-triad-lab-12900k`.

**Setup:**
- `channel395 --mode triad`: STREAM triad, 128 MiB per array per rank, best of 20 inside each run, 5 repeats per point. Bytes are
  counted the STREAM way ($3 \times 8$ B per element), as in `core/triad.cpp`.
- `mpirun --bind-to core --map-by core`; np 1–8 on distinct P-cores, np 16 adds the 8 E-cores (`bindings.txt`).
- Build: branch `aniruddh/O-014-lab-machines-2-5` at 2e221aa (main 647a824 plus the machine files; the only
  solver difference from main 434e608, which built d1's records, is a comment in `core/procgrid.hpp`), built on aniruddh-lab-12900k-2 itself, Release,
  `-march=native`. MPI, FFTW and OpenFOAM v2606 are copied from `aniruddh-lab-12900k` (same paths, same CPU; see the machine file).
- Governor `powersave` (EPP `balance_performance`), thermald active, whole machine idle (queue slot X). Peak package 56 °C, peak
  board sensor (`gigabyte_wmi` temp5) 57 °C, package-throttle counter +0 (`clocks.txt`, one line a minute).
- The record's hostname is replaced by the machine id (`results/redact_host.py`).

**Result:** total triad bandwidth in GB/s from the median triad time (spread: see the first bullet below the table):

| ranks | GB/s | spread | d1 (`t008-triad-lab-12900k`) |
|---|---|---|---|
| 1 P-core | 23.7 | 0.9 % | 23.1 |
| 2 | 25.7 | 1.2 % | 25.4 |
| 4 | 32.9 | 0.5 % | 32.9 |
| 8 P-cores | 33.7 | 1.0 % | 33.8 |
| 16 (P+E) | 28.1 | 1.3 % | 28.2 |

- The spread column is the harness's `spread_pct`: (max − min)/median of the run **wall** times, which include start-up and page faults. The largest is 1.3 % at np 16.
- The triad kernel time itself (what the GB/s column uses) at np 1 runs 16.95, 16.93, 16.96, 17.25, 17.32 ms over the 5 repeats (2 % from first to slowest), against a flat 17.39–17.50 ms on d1. The series began with a cooler package than d1's, so the single-core clock (and so the np 1 figure) sits slightly above d1's and falls as the package warms. From np 2 up the two machines agree to about 1 %.

**Conclusion:** the memory system matches d1's: every point within 2.7 % of d1, with the
same shape (8 P-cores 33.7 GB/s, about +2 % over 4; P+E slower than P alone). For memory-bound work this machine is
interchangeable with d1. Confidence: high.
