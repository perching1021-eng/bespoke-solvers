# Module: case (channel395 only)

**Status:** implemented (salvaged 2026-12-11, previous attempt) · **Tasks:** T-012, T-015 (done), T-016 (blocked on O-006), A-001, O-006, A-006, A-007 · **ADR:** ADR-0006 (open, T-011)

## Purpose
Everything specific to the channel395 case: the graded grid, the staggered discrete operators, low-storage RK3 + projection,
the constant-flow-rate forcing, the WALE eddy viscosity, running statistics, and the `channel395` main program.

## Interface
| File | What |
|---|---|
| `grid.hpp/.cpp` | the mesh from `tools/make_grid.py` (blockMesh's grading, full precision); weights and delta coefficients |
| `pressure.hpp/.cpp` | the $y$ coefficients $a_j, b_j, c_j$ of $L = DG$; `applyPressureLaplacian` (an independent stencil version the tests check the FFT solver against) |
| `channel.hpp/.cpp`, `channel_rhs.cpp`, `channel_sgs.cpp` | `chan::Channel`: storage (which face each array holds), `fillGhosts` (wall conditions), `rhs` (convection + full viscous stress; in `channel_rhs.cpp` so that GCC can build it with `-fno-tree-pre`, A-005), `step` (RK3 substeps; `Params::pressureStages` `All` projects after every stage, `Last` only after the third, O-016), `project`, `updateNut` (WALE; by default `updateNutRows` in `channel_sgs.cpp`, A-034), `cfl` (one global max), `setDt` (between steps only: RK3 stage 1 uses no history) |
| `stats.hpp/.cpp` | per-row sums over $x$, $z$, time, kept separately for the two halves of the averaging window (`begin`, `split`); `sample(c, wt)` and `addForce(f, t, wt)` take a weight (1 with fixed $\Delta t$; the time the sample stands for with adaptive $\Delta t$, so a varying step does not bias the means); one `MPI_Reduce` per write. `write` produces `profiles.dat` (raw, both walls) and the profile CSV contract: `profile.csv` (full window) and, at the end of a run, `profile_h1.csv`/`profile_h2.csv`. Also (O-019) `profile_face.csv` and its halves `profile_face_h1/h2.csv`, the same contract with $\langle u'u'\rangle$, $\langle v'v'\rangle$ and $\langle w'w'\rangle$ taken from each component at its own faces instead of the two-point centre averages, which filter the variance: $u$ and $w$ at the same $y$ as the centre; $v$ at the $y$-faces, where its variance is formed; its rms is then interpolated linearly in $y$ to the centres and squared ($v = 0$ on the walls; A-063 C3: the variance itself, interpolated linearly from the wall's 0, gave about 5× the DNS value at the first centre, where $\langle v'v'\rangle \propto y^4$). $U$, $\langle u'v'\rangle$ (needs both at one point: each is averaged once, as in `profile.csv`) and $\nu_t$ are as in `profile.csv`. `profiles.dat` carries the raw face moments (`uuf wwf vf vvf`) and the face position `yf`. The gate still uses `profile.csv`; the face files are a diagnostic until a pre-registered change says otherwise. CSV moments are centred per row, then folded onto the lower wall ($U$, $\langle u'u'\rangle$, $\langle v'v'\rangle$, $\langle w'w'\rangle$, $\nu_t$ symmetric; $\langle u'v'\rangle$ antisymmetric, lower-wall sign); `u_tau` $=\sqrt{\bar f\,\delta}$ from the mean driving force |
| `main.cpp` | runs on `ch395::core::Env`: config keys (aliases `-dt`, `-steps`, ...; table at the top of the file), grid geometry recorded into the config, initial field (laminar + noise, OpenFOAM's field, restart), log (a line every `run.log_every` steps: step, time, CFL, bulk velocity, mean forcing, $u_\tau$ from the forcing and from the wall shear, the max and the volume-weighted rms of $|\nabla\cdot U|$ at the end of the step, ms/step), timers, restart files (`restart.txt`: time, step count, $\Delta t$), the CFL-adaptive step (`time.cfl`, `time.cfl_every`, `time.dt_max`; A-007), the pressure stages (`time.pressure_stages` = `all` (default) | `last`, `time.pressure_guess` = `previous` | `extrapolated` | `zero`; O-016; `run.json` `metrics.projections_per_step`), the pressure solver (`poisson.solver` = `fft` (default) | `mg`, the A-012 multigrid prototype of `core/poisson_mg.hpp`, with `poisson.mg_tol`, `poisson.mg_max_cycles`, `poisson.mg_pre`, `poisson.mg_post`, `poisson.mg_guess` = `zero` (default) | `previous` | `scaled` (the previous increment × the stage-length ratio), `poisson.mg_cycle` = `v` | `w`, `poisson.mg_aniso`, `poisson.mg_max_factor`, `poisson.mg_agg_group` (A-043, default 2: the smallest merge group per direction when a multigrid level is agglomerated onto fewer ranks; 4: $4\times4$ groups, about half the gather/scatter steps per cycle, same hierarchy and arithmetic; `info.poisson_mg_agg_group`), `poisson.mg_precision` = `mixed` (default since ADR-0009 amendment 2, A-024) | `double` (A-016: FP32 cycles on the correction, FP64 residual and update; `results.poisson_mg_precision` in `run.json`), `poisson.mg_timers` (A-020, default off: the per-kernel wall-time split of `PoissonMG::kernelSeconds` into `metrics.mg_k_<kernel>_s` on rank 0 and `metrics.mg_k_<kernel>_max_s` over ranks, with `metrics.mg_solve_s` and `metrics.mg_solve_max_s`; A-023: the ghost exchange per level $l$ (0 = finest), `metrics.mg_g<l>_cells`, `_ranks`, `_calls`, `_s`, `_mpi_s` on rank 0 and `_max_s`, `_mpi_max_s` over ranks; for diagnosis, not timed runs); `mg` runs on $p_x \times 1 \times p_z$ grids (A-013): `run.px` ranks across $x$ with `run.dims=1,PZ`, or with `run.dims=auto` and `run.px` 0 the cheapest valid split by the $\alpha$/$\beta$ model among those whose multigrid span (`PoissonMG::spanRatio`: work on agglomerated, fewer-rank levels) is within 5 % of the best ($N_x \bmod p_x = N_z \bmod p_z = 0$; `core::rankMgGrids`, below); on every `mg` grid, auto or explicit, `metrics.mg_span_ratio` holds the grid's span and the start-up log warns when it exceeds 1.10 (A-022; sizing rule under Performance notes); the FFT solver refuses $p_x > 1$; `run.json` `info.poisson_solver`, `info.poisson_mg_levels`, `metrics.mg_cycles_per_solve`, `metrics.mg_capped_solves`, `metrics.mg_last_residual`, `metrics.mg_comm_s`; timer `poisson_solve` = the solver alone, inside `poisson`; `poisson.projection_fused` (A-032, default true, `info.poisson_projection_fused`): the projection in fewer passes over memory with bitwise the same results: with `mg` the divergence is computed row by row into the solver (`PoissonMG::RowFn`; no `div_` array, so it then counts in `poisson_solve`), $p \mathrel{+}= \phi$ is done in the velocity-correction loop (ghost cells in a thin loop after it), and with flow-rate forcing the bulk is summed there too, row by row in `bulk()`'s order, so the shift needs no extra pass over $u$; `false` restores the separate passes), `poisson.reductions_fused` (A-042, default false, `info.poisson_reductions_fused`; `mg` with flow-rate forcing): each stage's bulk is summed from $u$ *before* the projection's correction, in the divergence rows, and rides on the multigrid solve's last all-reduce (`PoissonMG::solve`'s `sumAlso`), so the flow-rate shift needs no all-reduce of its own: 3 fewer per step (7 → 4). The correction's $x$ gradient sums to zero over periodic $x$, so the two bulks differ only by rounding, and $\phi$ and the correction are bitwise unchanged. Judged by the accuracy gates, not bitwise. The process grid (`run.dims` = `auto` (default): the cheapest valid grid by `core/procgrid.hpp`'s model, with `run.grid_alpha_s` and `run.grid_beta_s_per_byte`; `mpi`: `MPI_Dims_create`; `PY,PZ`: explicit; any grid the Poisson solver cannot run is refused with a message; A-003. With `poisson.solver=mg` the grid is $p_x \times 1 \times p_z$ (`run.px`, `run.dims=1,PZ`); `auto` takes the cheapest by `core::rankMgGrids` on the same $\alpha$/$\beta$ model, with the multigrid's exchanges per step and levels from the `poisson.mg_*` keys (A-015; log line `process grid (multigrid) auto:`). The log line `process grid auto:` gives the model cost of the choice and of MPI's default; `run.json` has `info.process_grid_mode`, `metrics.grid_model_s`, `metrics.grid_model_mpi_default_s`); node placement (A-038, `core/decomp.hpp`): `run.node_blocks` (default true: bitwise neutral, and the identity on one node) puts a compact block of the process grid on each node, bitwise the same results; `run.node_size` N > 0 makes virtual nodes of N consecutive ranks; with either key the log line `node placement:` and `metrics.node_offnode_msgs_per_exchange`, `node_offnode_msgs_default`, `node_nbr_msgs_per_exchange`, `info.node_blocks` give the block and the off-node neighbour messages per exchange, `run.json` results |

## Algorithm
[`docs/design/channel395-v0.md`](../../../../docs/design/channel395-v0.md): §2 staggering and walls, §3 operators, §4 RK3 + projection, §7 WALE.

`time.pressure_stages=last` (O-016; card [`pressure-once-per-rk-step`](../../../../kb/techniques/pressure-once-per-rk-step.md), Le & Moin 1991):
stages 1–2 skip the projection and every stage applies the guess's gradient $-a_s\Delta t\,\nabla p_g$ explicitly ($a_s = \gamma_s + \zeta_s$,
$\sum_s a_s = 1$). After stage 3 one projection with $\Delta t$ (not $a_3\Delta t$) removes the whole step's divergence, and
$p^{n+1} = p_g + \phi$ is the pressure over the step. A projection's velocity does not depend on the $\Delta t$ it is given, but $\phi$
scales as $1/\Delta t$, so $a_3\Delta t$ would make the pressure 3× too large. Guesses: `previous` $p_g = p^n$; `extrapolated`
$p_g = p^n + r(p^n - p^{n-1})$, $r = (\Delta t^n + \Delta t)/(\Delta t^{n-1} + \Delta t^n)$ (the first step of a run uses $p^n$, so a restart is
not bitwise a continued run; A-061: so does the second step of a fresh start, whose $p^{n-1}$ would be the initial pressure, 0, not a step's); `zero` $p_g = 0$ (non-incremental). One Poisson solve per step instead of three: 4 all-to-alls instead
of 12. **`extrapolated` is only conditionally stable:** on the stock mesh it blows up at $\Delta t$ 0.3 (CFL ≈ 0.85) and is stable at 0.15
(CFL ≈ 0.45) (`results/o016/stab-*`). `previous` and `zero` are stable at 0.3.

## Performance notes
Per step (3 RK stages): ~10 halo exchanges, 12 all-to-alls (pressure solves; 4 with `time.pressure_stages=last`), **3 global reductions** (flow rate, once per stage),
plus one global max per `time.cfl_every` steps with adaptive $\Delta t$. The CFL sweep and its reduction cost 87 µs, ~1 % of a step on
the laptop (run record `a007-cfl-every-cost`); the sweep could fuse into `rhs`, which reads the same velocities.
A-063 (C1, external re-audit): `cfl()` is pimpleFoam's Courant number, per cell $\frac{\Delta t}{2}\sum_\text{faces}|u_f|/\Delta$ per
direction ($v = 0$ on the walls), and returns the larger of it and the explicit-diffusion number
$\Delta t\,\max\nu_\text{eff}(4/\Delta x^2 + 4/\Delta y_j^2 + 4/\Delta z^2)/2.51$ (RK3's real-axis limit; ~0.1 at the scorecard point, so
not binding there), in one reduction (`gMaxN`). Before, each face was divided by the cell above it, so $y$'s lower half was
under-counted and its upper half over-counted by the grading (1.104 per cell). It reads both faces of every cell, so it needs fresh
ghosts: with adaptive $\Delta t$, main calls `refreshGhosts()` first and `step()`'s first stage skips its own identical fill (no extra
exchange per step).
On the laptop the convection/stress kernel (`rhs`) takes 40–50% of the step and the pressure solve 25–45%. Measurements: `docs/reports/salvaged-2026-12-11.md`.
`rhs` runs one $(j, k)$ row at a time through raw row pointers, with $u$, $v$ and $w$ in three separate `#pragma omp simd` $i$ loops (A-005;
`chan_solver` compiles with `-fopenmp-simd`, which honours them without the OpenMP runtime). The expressions are the original ones term for term, so results are bitwise
unchanged. GCC's PRE pass keeps one of the three loops scalar; `channel_rhs.cpp` alone is compiled with `-fno-tree-pre` (GCC only), and
then all three vectorise. `momentum` (rhs + RK update) costs ~22 ns per cell per stage at np 1 on a desktop, down from ~43 (run record
`a005-rhs-split-lab-12900k-4`; 2 of 3 loops without the flag: ~29 ns). Before and after it is the same at the
stock and x4 sizes: the kernel is compute-bound, not bytes-bound, so fusing it with the update (card `fused-rk-stage-kernel`) is not
the lever (run record `a005-rhs-simd-lab-12900k-2`).

**Reciprocals (A-049; default on since 2026-12-14).** The kernel divides by row-invariant lengths 48 times per cell per stage (`/dx`, `/dz`, `/dy(j)`,
`/dy(j-1)`, `/h(j)`, `/h(j+1)`; 16 per component), and without `-ffast-math` the compiler keeps them as vector divisions, about
2 cycles per element on current x86 cores. That alone is close to the measured ~22 ns. With `momentum.reciprocal=true` (the default since 2026-12-14: the
v8 headline card ran with it; `info.momentum_reciprocal` true or false, log line `Momentum: reciprocals instead of divisions`), `rhsT<true>` multiplies by reciprocals computed once
per call or row instead. That is a rounding-level change (≤ 1 ulp per operation; `test_m3 decomp ... recip` compares it with the
default 1-rank run on 1 and 4 ranks, with and without LES, to $10^{-10}$ of $\max|U|$). `momentum.reciprocal=false` instantiates
`rhsT<false>`, the original expressions term for term.

`projection.reciprocal` (A-050; **default true since 2026-12-16**, A-071; `info.projection_reciprocal`) does the same for the other
per-cell divisions of a stage: the divergence ($/\Delta x$, $/\Delta y_j$, $/\Delta z$, $/(a\Delta t)$), the correction
($a\Delta t/\Delta x$, $/h_j$, $/\Delta z$) and the RK update's pressure gradient. These are 10 per cell per stage, in loops that the
compiler may leave scalar. Each loop keeps main's form in the `else` branch, chosen per row, so `=false` gives the divisions as before.
Tests: `test_m3 decomp ... precip` (FFT) and `... precip recip mg` (multigrid, the fused divergence rows), against the reference 1-rank
run (every lever off).

**FP32 tendencies (A-046; default since 2026-12-16, A-071).** With `momentum.tendency_fp32=true` (the default; `false` keeps them in FP64;
`info.momentum_tendency_fp32`, log line
`Momentum: RK tendencies stored in FP32`), the RK tendencies $R^{new}$, $R^{old}$ are `core::VecFieldT<float>` (`RnewF_`, `RoldF_`; the FP64
pair is then left empty). `rhsT<Recip, float>` computes in FP64 and rounds once at the store, and the RK update promotes the values back
(`gam[s] * R` is FP64), so each increment $\Delta t\,R$ carries a relative error of about $6\times10^{-8}$. The point is bytes: with
A-049's key the kernel is DRAM-bound out of cache on 4 cores (run record `a046-momentum-roofline`), and the tendencies are 48 of its
~184 B per cell-stage. Tests: `test_m3 decomp ... tf32` (FFT, LES with both reciprocal keys, and multigrid) against the reference
1-rank run: the difference must lie below $10^{-6}$ and above $10^{-12}$ of $\max|U|$ (the key must change something). `=false`
instantiates `rhsT<Recip, double>`, where the store's `RT(x)` is `x`, and the update is the same expression on the FP64 pair.

**Fused stage (A-051; default since 2026-12-16, A-071).** `rhsT<Recip, Sink>` writes each row through a sink (`rowAt(c, j, k)`, then
`planeDone(k)` after each plane); the default sink is the tendency array itself. With `momentum.fused_stage=true` (the default; `false`
runs rhs and the update as two sweeps; `info.momentum_fused_stage`, log line `Momentum: rhs and RK update fused by k planes`),
`fusedStage()` gives it a 2-plane FP64 buffer (`fbuf_`) and, once plane $k$ is complete, runs the RK update of plane $k-1$. Nothing reads
plane $k-1$'s old velocity any more (the stencil reaches $k \pm 1$ only, and the $z$ ghosts are copies made before the stage). The update
reads $R^{old}$ and writes $R^{new}$ into the same array, so there is no $R^{new}$ array and no swap. Compulsory traffic is about 112
instead of 184 B per cell-stage (88 instead of 136 with FP32 tendencies). The update's expressions are `step()`'s term for term, so FP64
tendencies give the unfused result. With FP32 tendencies the current stage's $R$ enters unrounded and only the stored $R^{old}$ is
rounded. Tests: `test_m3 decomp ... fused` on 1 rank, on 4 ranks with LES and both reciprocal keys, with the multigrid (2×1×2), and with
FP32 tendencies on a 1×1×4 grid (4 ranks along $z$), against the reference 1-rank run.

**Default since 2026-12-16 (A-071, Aniruddh's decision).** `projection.reciprocal`, `momentum.tendency_fp32` and `momentum.fused_stage`
are on by default: the v9 headline's setting, validated by `scorecard-v9-d1-levers-ofhyg-a2` and `a063-regate-v9keys-lab-12900k-4`.
Each key stays; `=false` restores the path before. A run with the new defaults is bit-for-bit main's old defaults plus the three keys
true (restart.bin, 60×50×48, np 1 and 4; PR #213). run.json records the three `info` fields either way. The restart check
compares the precision keys with `true`/`false` as `1`/`0` (a default prints as `1`), so a run on the new defaults continues a
restart written with the keys set true without the "not a bitwise continuation" warning. Tests that pin FP64 properties
set `momentum.tendency_fp32` false: `test_m3 inviscid` (x-momentum to round-off: 5e-12 to 6e-11 with FP32 tendencies; the energy check
passes either way), `restart_test.sh`'s
wale-simd and reductions-fused checks (1e-12 rounding-level bounds), and the golden test's `fp64` case (all three keys false; called
`default` before). FP32 tendencies round a $10^{-16}$ change up to whole FP32 ulps of the increments, so those bounds would test the
rounding of FP32, not the lever.

WALE (`updateNut`) is compute-bound the same way: 19 ns per cell per step at every size and rank count on a desktop
(`a031-residual-restrict-lab-12900k-4`). Its scalar loop stays as the reference. With `sgs.wale_simd` (A-034, default true;
`info.sgs_wale_simd`; log line `WALE: rows, omp simd`), `updateNutRows` runs the same expressions term for term by $(j, k)$ rows
through raw row pointers, with the $i$ loop under `#pragma omp simd`. It is in `channel_sgs.cpp`, compiled with `-fno-math-errno`
(GCC, Clang, IntelLLVM). With errno semantics `std::sqrt` keeps a library-call path and the loop stays scalar. The flag changes no
value, since the square root is correctly rounded either way. Results are **not** bitwise those of the scalar loop: under GCC's
default `-ffp-contract=fast` the vector loop fuses different multiply-adds than the scalar one (identical with `off`), a rounding-level
difference (about $4\times10^{-16}$ after 12 steps). It was therefore checked against the accuracy gate, which it passes, consistent with
v4's acc run (A-035, `a035-wale-simd-acc-60x76x90-lab-12900k-2`). Step effect: `a034-wale-simd-lab-12900k-4`.
The $+10^{-15}$ in WALE's denominator is OpenFOAM's own `small` (`WALE.C`; `kb/solvers/openfoam.md` §4 step 5), kept on purpose so that
both codes run the same LES model. The external re-audit (A-063 C2) proposed the direct form without it; orch ruled on 14 Dec that it
is not a bug. It is not negligible in these units (desk check in the A-063 pre-registration, on the v9 D1-395b spin-up field): the square of the denominator has median $7.4\times10^{-8}$
and minimum $1.6\times10^{-19}$, and the direct form would raise $\nu_t$'s row mean by about 6 % at the centreline and 0.4 % over the domain.

**Sizing a multigrid run (A-022).** With `poisson.solver=mg`, choose the mesh and the rank count together. Each rank's $x$-$z$ block should
coarsen at least 3 times before the hierarchy agglomerates onto fewer ranks: blocks of $2^a$ cells per side, e.g. 32×32 or 64×64. Then the
span (`PoissonMG::spanRatio`: the hierarchy's critical-path work over a perfect spread) stays near 1. Check `mg_span_ratio` in the start-up
log or `run.json`; the log warns above 1.10.
- Evidence on the desktops: spans 1.38–1.58 made the solve stop scaling (`a019-v3oldgrids-lab-12900k`).
- Projected: naive rank counts such as $2^k \cdot 3$ give spans of 2.0–3.2 at $\ge 10^5$ ranks and lose 10–20 % of the step there.
  Sized runs stay at span ≤ 1.03 from $3\times10^3$ to $10^6$ ranks (`o017-layout-projection-v5`).
- `run.dims auto` (A-028) weighs the span against row length and halo: the span stretches the multigrid's share of the step, short $x$ rows cost per row (4x1x1 at stock is 15-cell rows), and the halo is on the target network. It picks 2x1x2 at stock and x4 np 4, measured 3 % and 10 % faster than 4x1x1 (`a027-blockshape-lab-12900k-4`). The constants are `run.grid_mg_cell_s`, `run.grid_mg_fraction` and `run.grid_mg_row_cells` (fitted on 7 same-mesh grid pairs, `a028-gridpairs-lab-12900k-4`). They depend on the code and the machine, so refit them on the target. On one node the halo is shared memory: set `run.grid_beta_s_per_byte` to the node's value (the tests' one-node case takes 1/20 of the default; not measured), or the chooser trades compute for halo bytes the node never pays (x16 np 4: it would take 1x1x4, measured 3.5 % slower than 2x1x2). The start-up log prints the modelled compute, halo and span of the chosen grid.

## Tests
`tests/test_m3.cpp` (projection, laminar steady state and convergence order, inviscid conservation on a uniform **and** a graded grid
with the case's grading 10.7, layout independence; `test_m3 inviscid <grid> <dims> <mg_tol>` is a measurement, not in ctest: the same run with
`poisson.solver=mg` at that tolerance, momentum still checked, the energy error and the end-of-run $\max|\nabla\cdot U|$ reported) and
`test_m3 last` (O-016): `time.pressure_stages=last` with each guess, 20 steps on 1 and 4 ranks: one projection per step,
$\max|\nabla\cdot U| < 10^{-12}$ and the bulk velocity held after **every** step, CFL below 1.2 (stable; `extrapolated` runs at
$\Delta t$ 0.15, see Algorithm), and the same velocity on 4 ranks as on 1. The golden and restart tests stay on the default `all`.
`test_m3 decomp ... mg` (A-013): the same 20 steps with `poisson.solver=mg` solved to $10^{-12}$ on $p_x \times 1 \times p_z$ grids
(1x1x1, 2x1x1, 2x1x3, 4x1x2, with and without WALE; ctest m3-dxz-*, m4-dlxz-*). Each is compared with the 1-rank FFT run to $10^{-10}$ of
$\max|U|$, as the FFT layouts are (measured $5\times10^{-15}$ at $\max|U|$ 0.22; with A-015 the multigrid is the same on every layout).
This checks the explicit terms with $x$ split.
`tests/test_m4.cpp` (WALE vs the textbook formula on a linear field; $\nu_t = 0$ in plane shear; LES layout independence).
`tests/outputs_test.py` (ctest `solver_outputs`, O-006): `run.json` keys and timers; `profile.csv` equals an independent centre-and-fold of
`profiles.dat`; the half windows partition the full window (counts, times, weighted means); 1 and 4 ranks give the same profiles; and
`bench/run_scaling.py --parser runjson` and `compare.py --halves` run on the output. Check 7 (A-022): an `mg` run on 1 x 1 x 2 (span
1.24 on 40x50x30) has `mg_span_ratio` > 1.10 and the WARN line; one on 2 x 1 x 1 (span 1.02) has neither. Check 8 (O-019): `profile_face.csv`'s $uu$, $vv$, $ww$ equal a re-derivation from `profiles.dat`'s face columns, its $U$, $uv$, $\nu_t$ equal `profile.csv`'s, and the face halves exist.
`tests/restart_test.sh` (ctest `solver_restart`): 20 steps equal 10 + restart + 10 **bitwise** on 1 and 4 ranks, with fixed and with
adaptive $\Delta t$ (A-007; the adaptive case also checks that $\Delta t$ moved), each also with `time.pressure_stages=last` and the
`previous` guess (O-016; and `last` must give a different field than `all`). The `extrapolated` guess is not covered: a restart starts it
from $p^n$ by design; A-061: its first two steps of a fresh run equal `previous` bitwise, and 3 steps differ. The same script checks A-041: `poisson.mg_ca_smooth` (2-deep multigrid ghosts, one exchange per smoothing sweep; `run.json` `results.poisson_mg_ca_smooth`) true and false give the same `restart.bin` bitwise after 12 steps on 1 and 4 ranks, and with `last` on 4; on 4 ranks the halo exchanges per step must drop. It also checks A-032: `poisson.projection_fused` true and false give the same `restart.bin` bitwise after 12
steps, with FFT, with multigrid, and with multigrid and `last`, on 1 and 4 ranks. It checks A-038 too: `run.node_blocks` true and false give the same `restart.bin` bitwise (multigrid, virtual nodes of 2 ranks on 2×1×2 and 2×1×3). It also checks A-034 (`sgs.wale_simd`), which is *not*
bitwise: the vector loop contracts different multiply-adds than the scalar loop under GCC's default `-ffp-contract=fast` (identical with
`off`, lab-2 job 345). The test requires the key to take effect and the two `restart.bin` to agree to $10^{-12}$ (absolute, all of $u, v, w, p$)
after 12 steps on 1 and 4 ranks; the measured difference is about $4\times10^{-16}$. Its accuracy was checked against the gate instead
(`a035-wale-simd-acc-60x76x90-lab-12900k-2`). A-042 (`poisson.reductions_fused`) is checked the same way, with an FP64 multigrid (`mg_precision double`) on 1 and 4 ranks and with `last` on 4: the key takes effect, the two `restart.bin` agree to $10^{-12}$ after 12 steps (lab-2 job 376c measured $2\cdot10^{-15}$; with the mixed default the 1e-16 bulk change flips FP32 roundings in the cycles and the runs part by about $10^{-11}$, so the mixed path is judged by the accuracy gates), and `allreduces_per_step` drops by exactly one per projection (3, or 1 with `last`). A restart with the scorecard's multigrid keys (v7: guess `zero`, 2 fixed V-cycles, mixed precision, adaptive $\Delta t$) is exact with the key on and off, on 1 and 4 ranks: 20 steps == 10 + restart + 10, bitwise (the fused bulk is summed and used within one stage, so no reduction result crosses a step). `outputs_test.py` check 6: with adaptive $\Delta t$ the
full window is the *time*-weighted mean of the halves (a sample-weighted combination misses by 4e-5). That needs `p`'s ghosts
exchanged after reading a restart file, and deterministic FFTW plans (`FFTW_ESTIMATE`). Both were added in A-001.
`tests/robustness_test.sh` (ctest `solver_robustness`, A-056): `poisson.mg_agg_group` 0 and 2.5 stop every rank at start-up with the key in the message (2 ranks, `run.dims=auto`, where the process-grid model used to divide by a group of 0). An output directory that rank 0 cannot create stops every rank with the message, instead of leaving the others in a barrier. Any exception that reaches `main` aborts every rank with its message. Checkpoints: `restart.bin` is unchanged (raw FP64, no header, still readable by `numpy.fromfile`). `restart.txt` keeps line 1 (time, steps, $\Delta t$) and adds a header: `format ch395-restart 2`, `fields`, `mesh` ($N_x N_y N_z L_x L_y L_z$), `grid` (a hash of the grid file's node coordinates), `decomp`, `precision` (the run's `*fp32*`, `*fp64*` and `*precision*` keys), `commit`, `checksum` (`core::fieldsChecksum`: the same on any decomposition) and `bytes`. Both files are written to `.tmp` and renamed. With `io.restart_sync` (default true) they are flushed to storage first (`MPI_File_sync`, `fsync`). A restart refuses a different mesh or grid file, and a `restart.bin` whose checksum is not its `restart.txt`'s (not a pair, e.g. an interrupted save, or damaged). It warns on different precision keys or commit, and reads a one-line `restart.txt` (before A-056) unchecked, with a warning. The test checks the header keys, that no `.tmp` is left, a restart written on 4 ranks and read on 1, the two refusals, and the legacy file. The final save is inside the timed step loop (as before): the checksum pass and the flush add a little to `time_per_step_s` (measured in A-056's record). A-061 (external re-audit): `restart.bin.tmp` and `restart.txt.tmp` are both written whole (every write, flush, sync and close checked) before rank 0 renames them, so the pair is replaced as a pair; if `restart.txt.tmp` cannot be written, neither is renamed and the previous pair stays (a warning). A missing or unreadable `restart.txt` is refused (it was a warning with the clock at 0). The `precision` line also lists `momentum.fused_stage`, `momentum.reciprocal` and `projection.reciprocal`, which change the rounding.
`tests/fftw_plan_test.sh` (ctest `solver_fftw_plan`, A-002), on 4 ranks: `poisson.fftw_plan=measure` with a new
`poisson.fftw_wisdom` file writes it; two runs that read it are bitwise identical; an unknown plan name stops the run.
Layout tests can't catch a formula that is wrong identically on every layout: only reference values can (M4 found a real bug that way).
`tests/golden_test.py` (ctest `solver_golden`, O-003): the fast "did the answer change?" check for optimisation PRs. 60 steps from the
deterministic noisy laminar start (stock grid, $\Delta t$ 0.3, WALE) on 1 and 4 ranks; every `profile.csv` column and $u_\tau$ must match
`tests/golden/profile-40x50x30.csv` to $10^{-8}$ of the column maximum. Not bitwise, because `-march=native`, FFTW codelets and the reduction
order change the last bits across machines. If an optimisation legitimately changes results, re-validate against the DNS (slow loop, a
run record that passes ADR-0003), then `python3 tests/golden_test.py --bless --because <slug>` and commit the new snapshot in the same PR.

## Open questions
- Half windows are split by sample count over the *planned* window (`stats.start`, `time.steps`] and written only at the end of a run.
  With adaptive $\Delta t$ the two halves then differ in simulated time by ~1–2 % (`a007-cfl1-0`: 988 vs 1001 units); a split by time
  would need the end time in advance, and runs are defined in steps.
  A run stopped early (instability) writes `profile.csv` but no halves. Statistics are not part of the restart file, so each run is its own window.
- The phase timers come from `chan::Timers` inside `Channel::step` (`momentum` = convection/stress + RK update, `poisson` = the whole projection
  incl. transposes, `halo`, `sgs`), and `transpose` (A-003): the part of `poisson` spent in its 4 all-to-all transposes, from `PoissonFFT::transposeSeconds()`.
- $\nu_t = 0$ at walls (OpenFOAM: zero gradient). A small difference, kept on purpose.
- Explicit diffusion may limit $\Delta t$ on refined meshes: implicit wall-normal diffusion if needed (design §9).
