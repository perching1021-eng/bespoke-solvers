# Run: t008-triad-lab-12900k (T-008)

**Question:** what memory bandwidth does the lab desktop give to 1–8 pinned P-core ranks, and to 16 ranks on P+E cores? This is the
same test as `t008-triad` on `aniruddh-laptop`.

**Setup:**
- `ch395 --mode triad`: STREAM triad, 128 MiB per array per rank, best of 20 inside each run. Bytes are counted the STREAM way
  ($3 \times 8$ B per element), as in `core/triad.cpp`.
- `mpirun --bind-to core --map-by core`. np 1, 2, 4 and 8 sit on distinct P-cores; np 16 adds the 8 E-cores (`bindings.txt` in
  `results/t008d`).
- 5 repeats per point.
- Machine state: governor `powersave` (EPP `balance_performance`), whole machine idle (queue slot X), thermald-managed power limit (cooling-limited, see the machine file). The
  clocks are in `clocks.txt`.
- Build: main 434e608 (desktop worktree `results/wt-main`), Release, `-march=native`.
- The record's hostname is replaced by the machine id (`results/redact_host.py`).

**Result:** total triad bandwidth in GB/s from the median time (spread = (max − min)/median of the times):

| ranks | GB/s | per rank | spread | laptop (`t008-triad`) |
|---|---|---|---|---|
| 1 P-core | 23.1 | 23.1 | 2.8 % | 23.4 |
| 2 | 25.4 | 12.7 | 1.4 % | 24.9 |
| 4 | 32.9 | 8.2 | 1.1 % | 31.5 |
| 8 P-cores | **33.8** | 4.2 | 1.0 % | (no 8 P-cores) |
| 16 (P+E) | 28.2 | 1.8 | 1.4 % | 24.6 (8 ranks, P+E) |

- **The desktop has about the laptop's memory bandwidth:** the same single-core figure, and +7 % at 4 cores. Both are dual-channel
  DDR4-class.
  - From 4 to 8 P-cores the total rises only 3 %: a bandwidth-bound code gains almost nothing from ranks 5–8.
  - P+E (16 ranks) is slower than the 8 P-cores alone, as on the laptop: the even split waits for the E-cores.
- The package-throttle counter rose by 36 during the 16-rank points (`clocks.txt`). That is the power limit at work (thermald moves it, 56–80 W, to hold about 95 °C; corrected 08:50 UTC), and it is reported,
  not corrected for.

**Conclusion:** for bandwidth-bound work the desktop is a laptop with twice the P-cores. Its gains over the laptop come from compute
and cache (8 P-cores, 30 MiB L3), not memory. Strong scaling of memory-bound kernels from 1 to 8 ranks is capped at an efficiency
of about $33.8 / (8 \times 23.1) = 0.18$. Confidence: high (spreads ≤ 2.8 %).
