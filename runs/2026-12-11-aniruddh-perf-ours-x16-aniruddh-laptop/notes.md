# Run: perf-ours-x16

**Question:** T-018: our solver's time per step at x16 (40x50x60 per box, time.cfl 1.0, FFTW measure+wisdom), aniruddh-laptop
**Setup:** `bench/perf_channel395.sh aniruddh-laptop` (PR #23). Tree: main + PR #18 + PR #20 + PR #23 (scratch merge in
`results/wt-t018`; the merge's only conflict was the comment table in `main.cpp`).
- Machine: i5-12450H; ranks on P-cores 0–3 (`--bind-to core --map-by core`; core ids 0–3 are the P-cores); 1 thread per rank.
  Governor `powersave` (no sudo). Night run on an idle machine: the 1-min load was below 1.0 at the start; later load is our own ranks.
- Sizes replicate the stock box in $x$ and $z$ (spec `performance.sizes`): stock 1x1, x4 2x2, x16 4x4.
- **Ours:**
  - 40x50x60 cells per box (the T-017 scorecard mesh), `time.cfl 1.0`;
  - FFTW `measure` with a wisdom file per (size, np);
  - laminar start; 5 warm-up steps excluded; wall time per step from `run.json`.
  - Its cost per step does not depend on the flow (direct Poisson solver). The manifest takes dt from the accuracy run
    `t017-z2-cfl10` (mean 0.2725).
- **pimpleFoam (v2606):**
  - stock numerics and $\Delta t = 0.2$ (A-009);
  - starts from the stock turbulent field, tiled for x4/x16 (`tile_case.py`; verified periodic);
  - `simple` decomposition 1 x py x pz, the same pencils as ours;
  - time per step from `ExecutionTime`, 5 warm-up steps excluded; np 1 also launched by `mpirun`, so it is pinned.
- 5 repeats per point; median and spread $(\max-\min)/\text{median}$.

**Use:** the scorecard's perf evidence (ADR-0007 gates 5–7) on machine 1 of 2. No speedup may be quoted until `bench/score.py`
says CLAIMABLE, which needs the second machine.

**Attempts (all kept in `results/wt-t018/results/bench/perf-aniruddh-laptop/`; none discarded silently):**
- x16:
  - try1 (30 steps): np 1 spread 8.6 % (one repeat 600 ms vs 552–571).
  - This record (60 steps): spreads 3.7 / 0.6 / 2.5 %, all within the gate.
- x4:
  - try1 (65 steps): np 1 spread 5.1 %.
  - try2 (125 steps): np 1 0.2 %, np 2 5.8 %.
  - This record (125 steps, idle machine): np 1 spread **5.1 % (fails the 5 % gate)**, np 2 2.4 %, np 4 1.4 %.
- The medians agree across attempts to < 1 %: x4 np 1 132.6–132.8 ms; x16 np 1 548–556 ms.
- The slow repeats are sustained ~5 % slowdowns of a whole 16 s run, not short blips. Likely causes: frequency or hyper-thread
  sibling contention (`powersave` governor; a desktop session is active on this machine).
- Interrupts are spread evenly over the CPUs, so pinning away from core 0 is not the fix.
- Before the final scorecard: repeat on a quiet machine with the `performance` governor (needs a human), and use the same method for
  both codes.
