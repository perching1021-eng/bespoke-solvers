# Run: o017-layout-projection-v8c (v8b with ours' strong range calibrated on the block shapes a sized run has; A-027)

**Why:** v8b's strong dip at $10^4$–$10^5$ (0.96–1.01) is calibrated on 4x1x1 blocks with short $x$ rows (stock 15x76x90, x4
30x76x180). A-027 (`a027-blockshape-lab-12900k-4`) measured blocks of the shape a sized run would have; those cost 10–25 % less per
cell at the same size.

**Ranks and sizes:** the strong problem holds $6.84\times10^9$ of our cells. Per rank that is:

| ranks | $10^3$ | $3\cdot10^3$ | $10^4$ | $3\cdot10^4$ | $10^5$ | $3\cdot10^5$ | $10^6$ |
|---|---|---|---|---|---|---|---|
| cells per rank | 6.84 M | 2.28 M | 684k | 228k | 68k | 23k | 6.8k |
| box-resolution block ($y$ whole) | ≈300x76x300 | ≈173x76x173 | ≈95x76x95 | ≈55x76x55 | ≈30x76x30 | ≈17x76x17 | ≈9.5x76x9.5 |

**Inputs:** v8b exactly, except for ours' mixed calibration points.
- **Unchanged from v8b:** ours' latency exposure 1.137, pimpleFoam's calibration, the network (ASSUMED) and the model.
- **Calibration points**, all box spacing on 2x1x2, from `a027-blockshape-lab-12900k-4`: b8 (4.9k per rank), b12, b16, b32, b36, b48,
  b64, b96 (700k), and x4 on 2x1x2 (60x76x90 blocks, 410k).
- **x16 point:** v8's own (2x1x2, 120x76x180, 1.64 M), which already has long rows.
- **Picking:** each point's long run is the median of its 3 interleaved rounds. The model picks the nearest point in $\log n$, which
  gives:

  | ranks | $10^3$ | $3\cdot10^3$ | $10^4$ | $3\cdot10^4$ | $10^5$ | $3\cdot10^5$ | $10^6$ |
  |---|---|---|---|---|---|---|---|
  | strong point | x16 | x16 | b96 | b48 | b32 | b16 | b8 |
  | weak point | x16 | x16 | x16 | x16 | x16 | x16 | x16 |

- `proj.py` reproduces v8b exactly with v8b's points (the last rows of `proj.md`).

**Result** (`proj.md`, pimpleFoam / ours, PROJECTED, network ASSUMED; mixed precision):

| row | $10^3$ | $3\cdot10^3$ | $10^4$ | $3\cdot10^4$ | $10^5$ | $3\cdot10^5$ | $10^6$ |
|---|---|---|---|---|---|---|---|
| **v8c strong (sized blocks)** | 1.41 | 1.37 | **1.06** | 1.20 | 1.14 | 1.43 | 1.84 |
| v8b strong (4x1x1 blocks) | 1.41 | 1.37 | 0.96 | 1.00 | 1.01 | 1.33 | 1.80 |
| v8c weak = v8b weak | 1.36 | 1.36 | 1.36 | 1.36 | 1.37 | 1.37 | 1.37 |

**Reading:**
- **With blocks of the shape a sized run has, ours is above pimpleFoam at every projected rank count,** strong and weak. The
  smallest margin is 1.06 at $10^4$.
- The dip in v4–v8b came from the 4x1x1 short-row calibration, as suspected.
- Weak scaling does not change: its point (x16, 120x76x180) already had long rows.
- This is Aniruddh's target (≥ 1 at large $p$, not decaying) for the shipped configuration (mixed precision), as a projection.

**Caveats:**
- PROJECTED; network ASSUMED. One desktop at np 4.
- FP64 was not re-measured on these shapes; its v8b rows stand.
- pimpleFoam keeps its own calibration (its tutorial decomposition at np 4). Its block shapes were not re-examined.
- The small blocks at $10^5$–$10^6$ ($\le$ 30x76x30) are measured with 4 ranks on one node. At scale their halos cross the network;
  the model charges that (latency and bandwidth terms), but the per-cell compute comes from these runs.
