# Run: a055-mg-levels-audit-desk (A-055 read-only audit: the model's multigrid level count vs the solver's hierarchy rule)

**Question.** `bench/model/geometry.py` `step()` charges ours' multigrid halo latency per cycle as
`halo_msgs × neighbours × levels × α`, with `levels = ceil(log2(n)/3) + ceil(log2(p)/3)` (n = cells per rank, y included). That is 3-D
coarsening by 2. The solver coarsens **x and z only** (y lines are solved exactly and never coarsened), by 2 or 3, from the GLOBAL counts
(`PoissonMG::levelCount`). How far apart are the two counts at the projection's points, and what does that do to v10?

**This is not v11.** It is a read-only desk audit done before the review's three items reached me (asked orch for them at 00:10 UTC).
Nothing in `bench/model` changes, and nothing is run on the solver. Desk computation on the laptop.

**Method.**
- `levels_audit.py` replicates the solver's rule (`smallestFactor` / `nextFactors` / `levelCount`: maxFactor 3, up to 7 while > 64 x-z cells,
  aniso 2) for 40×50×48 box tilings with box lengths 4 × 2.
  - Check: 240×50×192 gives 8 levels, as the recorded hierarchy in `a053-mg-e1-fp32`'s run.json; the model formula also gives 8 there.
- `v10_levels_sens.py` is `results/v10/v10proj.py` copied, with one change: a wrapper adds the latency of the missing levels,
  `x_lat · cycles · halo_msgs · neighbours · (L_solver − L_model) · α_p2p`, where `L_solver = round(1 + log2(Nz/1.5))`. That is exact for
  these tilings (6 + log2 s for an s × s tiling).
  - Everything else is v10's.
  - v10's assertion that v9 reproduces is disabled in the copy: by construction it cannot hold.
  - Output goes to `out-levels/` (`results/v10/out` is untouched).

**Result.**
- Level counts (`levels_audit.txt`):
  - Weak, 4 boxes per rank: the model is 1 level short at p = 256 and 1024, 2 short at 4096–65536, 3 short at 262144. The gap grows
    with p, because the model adds log2(p)/3 levels for p while the solver adds about log2(p)/2 (x-z coarsening by 2 per level halves both directions: a factor 4 in cells).
  - Strong, 1e9 cells: the solver has 13 levels at every p (the hierarchy is layout-independent). The model has 11 at every p, because
    its two terms sum to log2(N)/3.
- v10 Decision B rows with the solver's level count (`v10_levels_sens.log`), against v10 as published:
  - Strong: 1e5 **4.53** (v10 4.72, −4 %), 1e6 **4.79** (5.17, −7 %); R(1e6)/R(1e5) 1.06 (1.09).
  - Weak: 1e5 10.94 (11.00), 1e6 **10.90** (10.99, −1 %).
  - Decision B still PASSES on every row.

**Also noted for A-055 (not quantified here).**
- The halo-byte series uses 4/3 (faces shrink 4× per level). With x-z coarsening a face keeps its y extent, so the series is 2 (factor 2)
  or 1.5 (factor 3). At a fixed box this is a constant that v10's `halo_planes` calibration absorbs. It differs only where coarse levels
  are agglomerated.
- Self-messages: the old mpicount counted momentum-halo self-sends as network messages on 1×1×N grids (`a056-check-m4`). Check whether
  any calibration count included them.
- The OpenFOAM side: `k0` is held at the np-4 count (kb/solvers/openfoam.md §6.1).

**Verdict.** The model under-counts ours' multigrid levels at scale. That flatters ours' projected strong ratio by 4–7 % at 1e5–1e6 and
weak by about 1 %. It is a real bug, but small, and it does not change Decision B. Whether it is one of the review's three items is to be
checked when orch forwards them.
