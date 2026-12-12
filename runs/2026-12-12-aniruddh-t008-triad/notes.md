# Run: t008-triad (T-008)

**Question:** what memory bandwidth does this laptop give to 1–4 pinned P-core ranks, and to 8 ranks on P+E cores? This sets the
roofline ceiling and explains why laptop strong scaling of memory-bound codes flattens.

**Setup:**
- `build/ch395 --mode triad` (STREAM triad $a = b + s\,c$, 128 MB per array per rank, 20 repeats inside each run, best-of convention
  of `core/triad.cpp`).
- Bytes counted the STREAM way: $3 \times 8$ B per element, so write-allocate traffic is excluded.
- `mpirun --bind-to core --map-by core`, np 1, 2, 3, 4 (P-cores 0–3), and 8 (4 P + 4 E).
- 5 repeats per point. Governor `powersave` (the agent cannot change it), idle machine (load 0.3 at the start), on mains.
- Build: tree `results/wt-t018` (main + #18 + #20 + #23), Release.

**Result:** total triad bandwidth in GB/s, median of 5 (spread):

| ranks | GB/s | spread | per rank |
|---|---|---|---|
| 1 P-core | 23.4 | 2.7 % | 23.4 |
| 2 | 24.9 | 1.2 % | 12.5 |
| 3 | 29.6 | 1.7 % | 9.9 |
| 4 | **31.5** | 1.4 % | 7.9 |
| 8 (P+E) | 24.6 | 3.3 % | 3.1 |

- These agree with the previous attempt's unrecorded numbers (23.6 / 33.3 / 25.5 GB/s at 1 / 4 / 8) to within 5 %.
- **One P-core already draws 74 % of the 4-core bandwidth.** Two cores add only 6 %.
  - A memory-bound code on 4 ranks therefore gets at most $31.5/23.4 = 1.35\times$ the bandwidth of one rank.
  - That caps strong scaling from 1 to 4 ranks at an efficiency of about 0.34 for purely bandwidth-bound work.
  - The T-018 efficiencies at x16 (ours 0.57, pimpleFoam 0.39) sit between that cap and 1, as expected for codes that are partly
    cache- or compute-bound.
- **8 ranks on P+E are slower than 4 P-cores.** The equal split waits for the E-cores, so P+E runs are reported separately, as
  methodology §3 says.
- The values per rank are what the T-019 model's $c_\text{cell}$ inherits from 4-rank runs (7.9 GB/s per rank). A server node with 8–12
  channels for 48–128 cores gives a similar or smaller share per core, so $c_\text{cell}$ at the target needs a full-node measurement
  (T-019 §9).
