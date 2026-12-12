# Run: a003-sweep-lab-12900k (A-003, the one-node sanity sweep of the process grid)

**Question:** on one node, how much does the process grid $1 \times p_y \times p_z$ matter, and how close do `run.dims=auto` (the A-003
model's choice) and `MPI_Dims_create` get to the best layout? This is a **sanity check, not the adoption case.**
- The adoption case for `auto` is the PROJECTED communication at $10^3$–$10^5$ ranks and validity: MPI's grid is invalid from $10^4$
  ranks (PR #40, `tools/procgrid_projection.py`).
- One node's "network" is shared memory, which is not the target (CLAUDE.md rule 10).

**Setup:**
- Mesh: 60×76×90 per box (the scorecard mesh), at stock (60×76×90) and x4 (120×76×180).
- Ranks: np 4 and 8 on the P-cores, np 16 on P+E (`--map-by core --bind-to core`, one thread per rank).
- Layouts: every factorisation, plus `auto` and `mpi`.
- 5 repeats each: 200 steps at stock, 60 at x4, 5 warm-up steps excluded. FFTW estimate (the same plan rule for every layout),
  `time.cfl` 1.0, laminar start.
- Machine state: whole machine idle (queue slot X). The power limit is managed by thermald, and the package ran at 95–98 °C with
  4–8 busy P-cores (`records/*.clocks.txt`, machine file).
- Build: main 434e608 (contains #40), Release. Each configuration is a sub-record in `records/<tag>.json`, and `table.txt` is the full
  table. The hostname is replaced by the machine id.

**Result** (ms per step, median of 5; "vs best" is against the best explicit factorisation; shares are medians of timer/step):

| size | np | best grid | auto: grid, vs best | mpi: grid, vs best | worst grid, vs best | transposes / step |
|---|---|---|---|---|---|---|
| stock | 4 | 1×1×4, 31.6 | 1×4×1, +5.3 % | 1×2×2, +4.3 % | 1×4×1, +5.0 % | 11–13 % |
| stock | 8 | 1×4×2, 21.7 | 1×1×8, +8.3 % | 1×4×2, +5.6 % | 1×8×1, +11.4 % | 14–16 % |
| stock | 16 | 1×8×2, 25.5 | 1×4×4, +0.5 % | 1×4×4, +1.1 % | 1×16×1, +16.3 % | 21–27 % |
| x4 | 4 | 1×1×4, 153.3 | 1×1×4, +0.3 % | 1×2×2, +0.2 % | 1×4×1, +3.1 % | 15–17 % |
| x4 | 8 | 1×2×4, 112.3 | 1×1×8, +2.9 % | 1×4×2, +5.1 % | 1×8×1, +12.7 % | 16–19 % |
| x4 | 16 | 1×8×2, 123.6 | 1×1×16, +1.1 % | 1×4×4, +0.2 % | 1×16×1, +15.0 % | 19–28 % |

- **Noise floor.** The same grid in two series can differ by about 5 %. `mpi` at stock np 8 *is* 1×4×2, the best grid, yet it ran
  5.6 % slower. Differences below about 5 % are therefore not resolved on this machine. One point (stock np 8 1×1×8) has a 5.1 %
  spread, just over the gate's 5 %.
- **What is resolved:**
  - Many $y$ splits are worst: $p_y = 8$ or 16 costs 11–16 %.
  - Both `auto` and `mpi` stay within about 8 % of the best everywhere. `auto` is never the worst layout.
- **Transposes** take 11–17 % of a step at 4 ranks, 14–19 % at 8 and 19–28 % at 16 (P+E), on shared memory. The halo takes 1.5–11 %.
- 16 ranks on P+E are slower than 8 P-ranks at both sizes: the even split waits for the E-cores, as in T-008.

**Conclusion:**
- On one node the grid matters little (≤ 5 % between sensible grids, within the noise), and the model's `auto` choice is safe: within
  about 8 % of the best, never the worst. That is all a one-node check can show.
- Its α and β describe the ASSUMED cluster network, not shared memory, so it is not expected to pick the one-node optimum.
- Adoption still rests on the projection and on validity at $\ge 10^4$ ranks.
- The scorecard series uses `mpi` (its rule: `auto` only if within 2 % of `mpi` at every np 4/8 point; stock np 8 is 2.6 % slower),
  so no scorecard number depends on the model.
- Confidence: medium, because the noise floor (thermald, ~95 °C) is about 5 %.
