# A-028 grid pairs (lab-4, aniruddh-lab-12900k-4)

**Question.** Which px x 1 x pz multigrid grid is faster at the same mesh and rank count? The answer fits the compute model of `core::pickMgGrid`.

**Setup.**
- Jobs 176 (np 2) and 177 (np 4). Binary a43b709 perf build (= main 665ced3 kernels).
- mg mixed, 2 fixed V(2,1). 1 thread per rank, pinned. mpicount on, no injection.
- 3 interleaved rounds, config order reversed in even rounds. Long runs from laminar, 5 warm-up steps.
- Explicit grids: `--set run.px=PX --set run.dims=1,PZ`.

**Pairs** (step-time ratio, median of 3 rounds; `fit.json` has the solve and rest ratios):

| pair | mesh | np | grids | step ratio (2nd / 1st) | spans | x rows |
|---|---|---|---|---|---|---|
| s21 / s12 | 60x76x90 | 2 | 2x1x1 / 1x1x2 | 1.010 | 1.012 / 1.376 | 30 / 60 |
| x21 / x12 | 120x76x180 | 2 | 2x1x1 / 1x1x2 | 1.017 | 1.003 / 1.091 | 60 / 120 |
| y21 / y12 | 240x76x360 | 2 | 2x1x1 / 1x1x2 | 0.991 | 1.001 / 1.023 | 120 / 240 |
| x22 / x14 | 120x76x180 | 4 | 2x1x2 / 1x1x4 | 1.168 | 1.097 / 1.576 | 60 / 120 |
| y22 / y14 | 240x76x360 | 4 | 2x1x2 / 1x1x4 | 1.036 | 1.024 / 1.143 | 120 / 240 |

Together with A-027's np 4 pairs (`a027-blockshape-lab-12900k-4`: s41 / s22 0.971, x41 / x22 0.902):

**Fit** (`fitpairs.py`; spans from `span.py`, a port of `PoissonMG::spanRatio`).
- Model: $T \propto ((1-f) + f\,s)(1 + r_0/n_x)$.
- Result: $f = 0.49$, $r_0 = 8$. Step ratios fit within 2.6 % rms, and 6 of 7 winners are right (x21 / x12 is missed by 1.7 %).
- The single-term model $s\,(1 + 14/n_x)$ of 33ddd0c fit A-027's np 4 pairs, but predicted s21 / s12 at 1.14 against 1.01 measured.

**Readings.**
- At np 4 the span matters: x4 1x1x4 (span 1.58) is 17 % slower than 2x1x2, and its solve is 42 % slower.
- At np 2 every pair is within 2 %. Long rows (momentum 8 % faster at stock 1x1x2) offset the solve's span penalty (+17.5 %).
- Every 4x1x1 and 2x1x1 run pays an $x$-face halo that 1x1xN does not: halo timer 1.65 vs 0.84 ms at stock np 2, and 9.3 vs 3.1 ms at x4 4x1x1 vs 2x1x2.

**Target table** (`target_table.py`, the default model on the target network). On the sized strong mesh 7680x76x11520 and the weak meshes of
`o017-layout-projection-v5`, from $10^3$ to $10^6$ ranks, the pick has span ≤ 1.10 and near-square or longer-in-$x$ blocks. This
is the table test in `test_procgrid`.

**Caveats.**
- One desktop and one code version (mixed). Shared-memory MPI, so the halo is cheap here.
- The default halo model is the target network, under which x16 np 4 picks 1x1x4 by 2.6 %. On this machine 1x1x4 is 3.5 % slower.
- For one-node runs, set `run.grid_beta_s_per_byte` to the node's value.
