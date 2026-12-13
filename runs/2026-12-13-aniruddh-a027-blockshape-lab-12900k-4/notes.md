# Run: a027-blockshape-lab-12900k-4 (A-027: the multigrid's cost per cell by block shape and size at np 4)

**Question** (orch 2026-12-13 01:26 UTC item 4; task A-027):
- v8 and v8b calibrate ours' strong range on 4x1x1 blocks with short $x$ rows: stock 15x76x90, x4 30x76x180. At $10^4$–$10^5$ ranks
  they show a dip (0.96–1.01).
- Scorecard v4's stock np 4 point is 0.72×.
- **Layout or size?** And what does a block of the shape a sized run would have cost?

**Setup:** lab-4 (`aniruddh-lab-12900k-4`), queue jobs 172–175 (`172-X-blockshape-m4.sh` … `175-X-blockshape4-m4.sh`,
`job-17x.log`).
- **Binary:** v8's (a43b709 perf build, solvers tree = main 665ced3). Multigrid mixed, 2 fixed V(2,1) cycles, from a laminar start.
- **Grid:** np 4, pinned, 1 thread. The grid is forced with `run.px` and `run.dims=1,PZ`.
- **Runs:** long runs interleaved over 3 rounds (the order reversed in even rounds), plus one short run each. All with mpicount and no
  injection, so `geometry.calibrate` can take them.
- **Meshes:**
  - `bN`: box spacing ($\Delta x$ 4/60, $\Delta z$ 2/90, the scorecard box's; `grids/`), on 2x1x2 → N×76×N blocks.
  - `c32` / `c48`: the same sizes with $\Delta x/\Delta z$ 2 instead of 3. Their hierarchy coarsens $x$ and $z$ together from the top.
- `summary.json` has every config. **ns/cell/step** is the raw time per step per cell per rank. **$c_\text{cell}$** is the compute part
  (step − measured MPI time, long−short), as the model uses it.

**Result:**

| config | mesh | grid | block per rank | cells/rank | ms/step (spread %) | ns/cell/step | $c_\text{cell}$ ns |
|---|---|---|---|---|---|---|---|
| s41 | 60x76x90 | 4x1x1 (auto) | 15x76x90 | 102,600 | 33.79 (0.3) | 329 | 298 (v8b) |
| s22 | 60x76x90 | 2x1x2 | 30x76x45 | 102,600 | 32.79 (0.9) | 320 | |
| x41 | 120x76x180 | 4x1x1 (auto) | 30x76x180 | 410,400 | 144.20 (0.2) | 351 | 339 (v8b) |
| x22 | 120x76x180 | 2x1x2 | 60x76x90 | 410,400 | 130.13 (0.1) | 317 | 292 |
| b8 | 16x76x16 | 2x1x2 | 8x76x8 | 4,864 | 1.61 (1.9) | 330 | 237 |
| b12 | 24x76x24 | 2x1x2 | 12x76x12 | 10,944 | 3.10 (2.1) | 283 | 224 |
| b16 | 32x76x32 | 2x1x2 | 16x76x16 | 19,456 | 4.95 (0.5) | 254 | 211 |
| b32 | 64x76x64 | 2x1x2 | 32x76x32 | 77,824 | 18.28 (1.2) | 235 | 213 |
| b36 | 72x76x72 | 2x1x2 | 36x76x36 | 98,496 | 24.33 (0.1) | 247 | 226 |
| b48 | 96x76x96 | 2x1x2 | 48x76x48 | 175,104 | 44.92 (0.3) | 257 | 244 |
| b64 | 128x76x128 | 2x1x2 | 64x76x64 | 311,296 | 83.99 (0.1) | 270 | 261 |
| b96 | 192x76x192 | 2x1x2 | 96x76x96 | 700,416 | 211.20 (0.3) | 302 | 295 |
| c32 | 64x76x64, $\Delta x/\Delta z$ 2 | 2x1x2 | 32x76x32 | 77,824 | 17.15 (0.8) | 220 | |
| c48 | 96x76x96, $\Delta x/\Delta z$ 2 | 2x1x2 | 48x76x48 | 175,104 | 43.09 (0.2) | 246 | |

- **Reproducibility:** b36 was run in jobs 173 and 174 (24.33 and 24.40 ms), and b48 in 173 and 175 (44.92 and 44.87 ms).

**Conclusion:**
1. **Block shape, not size, sets most of the difference at equal cells per rank.**
   - At about 100k cells per rank, 36x76x36 costs 247 ns/cell/step, against 329 for stock's 15x76x90 (−25 %).
   - At 410k–700k, 60x76x90 (x4 on 2x1x2) costs 317 and 96x76x96 302, against 351 for x4's 30x76x180 (−10 to −14 %).
   - So the multigrid's cost is higher on blocks with short $x$ rows and on hierarchies that coarsen $z$ alone first.
2. **The auto grid picks the slower layout at np 4.** For stock and x4 it picks 4x1x1, while 2x1x2 is 3 % (stock) and 10 % (x4)
   faster. The reason is the span filter (`main.cpp`, within 5 % of the best span): 2x1x2 has span 1.40 (stock) and 1.10 (x4),
   against 1.09 and 1.02. A cost model with a row-length term would rank them correctly: about 14 cells of overhead per row fits both
   pairs.
   - Scorecard v4's stock and x4 np 4 points ran on 4x1x1. A later card can re-time them on the better grid. That would be a
     code change to the chooser, in a new task.
3. **Per-cell compute vs size on sized blocks** ($c_\text{cell}$): about 211–226 ns from 11k to 100k cells per rank, then rising out
   of cache (244 at 175k, 261 at 311k, 295 at 700k). It is up again at 8-cell rows (237 at 4.9k).
4. **Projection v8c** (`o017-layout-projection-v8c`) recalibrates ours' strong range on these blocks.

**Caveats:**
- One desktop (lab-4) and np 4.
- The meshes are cost probes from a laminar start: the cost per step is independent of the flow at fixed cycles. The accuracy of 2
  cycles on other block shapes rests on A-012's flat cycle count across sizes, not on these runs.
- FP64 is not measured here.
