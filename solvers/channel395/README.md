# channel395: the bespoke solver (v0, salvaged)

C++17 + MPI. The solver is not threaded: one MPI rank per core, `#pragma omp simd` hints only (compiled with `-fopenmp-simd`, no
OpenMP runtime), and `OMP_NUM_THREADS` is ignored (the log says so). OpenMP threads only the `ch395 --mode triad` bandwidth benchmark
(A-066). An incompressible LES solver that handles **only** the channel395 case.
Its method was chosen for this case, to run fast and scale: a **staggered grid**, **low-storage RK3 + projection**, and a **direct
FFT/tridiagonal pressure solve** with no iterations and no global reductions, on **$x$-pencils** with transposes.
Design: [`docs/design/channel395-v0.md`](../../docs/design/channel395-v0.md). ADR-0006 decides whether this is *the* design (task T-011).

**Provenance.** This code was written on 2026-12-11 in the previous attempt (index: `git show c0d11ea:archive/sproj-2026-12/README.md`) and salvaged into this
repo the same day. It was re-verified on an independent machine (GCC 13 + OpenMPI 4.1 instead of GCC 16 + OpenMPI 5): all
38 milestone test runs pass, and a fresh 20 000-step turbulent run reproduces the DNS agreement (see Status). It has **not**
been through this repo's review or ADR-0007 gates yet: tasks T-012…T-016 are in `review` for that.

## Build, test, run
```bash
cmake -S solvers/channel395 -B build && cmake --build build -j      # needs MPI, FFTW3 (libfftw3), python3
ctest --test-dir build --output-on-failure                          # infra tests + 40 solver runs on 1-8 ranks + bitwise restart + output contracts + golden snapshot (~1.5 min)
# OpenFOAM's initial field (needs the tutorial; v2606 name periodicPlaneChannel):
python3 solvers/channel395/tools/foam_to_raw.py <tutorial>/0.orig/U.gz -o results/case/U_foam.bin
mpirun -n 4 build/channel395 -grid build/case/grid.dat -init foam:results/case/U_foam.bin -steps 20000 -stats 5000 -out results/runs/r1
R=results/runs/r1; python3 cases/channel395/validate/compare.py --sim $R/profile.csv --label ours \
    --halves ours $R/profile_h1.csv $R/profile_h2.csv --out $R/val     # errors + sigma vs the MKM DNS (ADR-0007)
python3 solvers/channel395/tools/profiles.py results/runs/r1        # summary.md + uplus.png vs the MKM DNS
# timing series through the harness (run.json parser)
python3 bench/run_scaling.py --machine aniruddh-laptop --slug ours-stock --np 1,2,4 --repeats 5 \
    --cmd "mpirun -np {np} --bind-to core build/channel395 -grid build/case/grid.dat -steps 500 -out {out}"
```
Settings are config keys (`-c FILE`, `--set key=value`); the short options (`-dt`, `-steps`, `-init`, ...) are aliases for them. The
table of keys and defaults is at the top of `src/case/main.cpp`. Every value used, defaults included, lands in `run.json` `config`, together
with the grid file's geometry (`grid.nx/ny/nz`, `case.Lx/Ly/Lz`, `grid.y_ratio`), so `bench/score.py` can check that a hold-out run retuned nothing.
**Time step.** Either fixed (`time.dt`, default 0.3, which is accurate on the stock 40x50x30 mesh only, A-006) or CFL-adaptive with
`--set time.cfl=C`: $\Delta t = C/\max\sum_i|u_i|/\Delta x_i$ every `time.cfl_every` (1) steps, capped at `time.dt_max`. The
statistics are then weighted by the time each sample stands for. **Scorecard and hold-out runs use `time.cfl=1.0`.** On the stock
mesh it reproduces the $\Delta t = 0.3$ statistics within $2\sigma$ at the same mean step (run record `a007-cfl1-0`), and unlike a
fixed step it transfers to other meshes and $\mathrm{Re}_\tau$: it is also converged on 40x50x60, within $2\sigma$ of
$\Delta t = 0.15$ from the same start (`t017-z2-dt015`). Target 1.2 is outside $2\sigma$ (`a007-cfl1-2`).

A run writes to its `--out` folder:
| File | What |
|---|---|
| `run.json` | provenance, config, timers (`step`, `momentum`, `sgs`, `poisson`, `halo`, `stats`, `io`, `reduction`: min/mean/max over ranks, warm-up excluded), results (`steps`, `time_per_step_s`, `dt`, `cells`, `re_tau_force`, messages/bytes/all-to-alls/reductions per step; with `time.cfl` > 0, `dt` is the mean step and `dt_min`/`dt_max` are added) |
| `log.txt` | the log (rank 0) |
| `profile.csv` | statistics in the profile CSV contract (`docs/validation-protocol.md` §3); `u_tau` from the mean driving force |
| `profile_h1.csv`, `profile_h2.csv` | the two halves of the averaging window (end of run only), for `compare.py --halves` |
| `profiles.dat` | raw per-row means over both walls (`tools/profiles.py`) |
| `restart.bin` + `restart.txt` | restart with `-init restart:<dir>/restart.bin` (bitwise continuation on the same ranks); `restart.txt` holds time, step count and $\Delta t$, so an adaptive run continues with the same steps |

`time_per_step_s` is the whole timed loop divided by the steps: it includes the logging reductions (every `run.log_every` steps),
statistics sampling and any restart/profile writes inside the loop, so it is conservative. Likewise the per-step reduction count
includes the logging reductions. When comparing with pimpleFoam (whose `ExecutionTime` also includes its writes), state the log and
write settings of both runs.

`build/ch395 --mode triad` is the memory-bandwidth tool.

## Status (2026-12-11)
| | previous attempt (laptop, 4 ranks) | re-run here (cloud VM, 2 ranks) | DNS (MKM) |
|---|---|---|---|
| $\mathrm{Re}_\tau$ | 390.9 | 387.7 | 392.24 |
| rms $\Delta u^+$ (all cells) | 0.39 | 0.26 | |
| max $\lvert\Delta u^+\rvert$ | 0.73 | 0.45 | |
| time per step, 60k cells | 5.3 ms (quiet laptop) | 14.7 ms (2 vCPUs) | |

The two runs differ only in rank count, which changes round-off; turbulence amplifies it into a different (equally valid)
trajectory. So the spread between them, about 1% in $\mathrm{Re}_\tau$, is a direct look at the **statistical uncertainty** that
ADR-0007's half-window margin exists for. All measured claims (including "5–11× faster per step than pimpleFoam" and "3 vs 395
global reductions per step") are in [`docs/reports/salvaged-2026-12-11.md`](../../docs/reports/salvaged-2026-12-11.md), with
what is still needed to make them CLAIMABLE.

## Layout and module map
```
src/main.cpp           ch395: infrastructure tool (--mode info | triad)          namespace ch395::core
src/core/              infra: env, config, log, timer, report (run.json), triad  namespace ch395::core
                       plumbing (salvaged): decomp, field, comm, fieldio,        namespace core
                       transpose, poisson_fft -> any box periodic in x, z with walls in y
src/case/              channel395 only (salvaged): grid, pressure, channel        namespace chan
                       (operators, RK3, projection, WALE, forcing), stats, main
tests/                 test_config, test_core_mpi (infra); test_m1..m4 + run_tests.sh (solver milestones)
tools/                 make_grid.py (blockMesh's grading), foam_to_raw.py, profiles.py (vs DNS)
```
| Module | Job | Task (review) | Tests |
|---|---|---|---|
| [core](src/core/README.md) infra | env, config, log, timers, run.json, triad | bootstrap | `test_config`, `test_core_mpi` |
| [core](src/core/README.md) plumbing | decomposition, ghosted fields, halo exchange, MPI-IO, transposes, FFT Poisson | T-012, T-013, T-014 | `test_m1`, `test_m2` (17 runs) |
| [case](src/case/README.md) | grid, staggered operators, RK3 + projection, flow-rate forcing, WALE, statistics, main | T-012, T-015, T-016 | `test_m3`, `test_m4` (21 runs), `solver_restart`, `solver_outputs`, `solver_golden` |

**Integration with the evaluation tools (O-006):** `channel395` runs on the infrastructure layer (`ch395::core::Env`: config, log, timers,
`run.json`), so `bench/run_scaling.py --parser runjson` and `compare.py --halves` read its output directly (ctest `solver_outputs` runs both),
and `bench/score.py` can take its `run.json` (configs) and the resulting `record.json`/`errors.json`. It no longer writes `timing.txt`; the same numbers are in `run.json` and at the end of `log.txt`.
There are still two `core` namespaces (`ch395::core` infrastructure, `core` plumbing); unifying them is cosmetic and left for later.

**Fixed after the salvage (A-001, from the T-015/T-016 review):** (1) convection now uses the symmetry-preserving interpolation
([design](../../docs/design/channel395-v0.md) §3). The old distance weights conserved energy only on uniform grids, and M3's ratio-8 test ran
only on a uniform grid; it now also runs on the case's grading. (2) Restarts are bitwise reproducible: `p`'s ghosts are exchanged after reading,
and FFTW plans with `FFTW_ESTIMATE` (the default of `poisson.fftw_plan`; `measure` or `patient` with a `poisson.fftw_wisdom` file
stays bitwise, A-002). The Status table and milestone rows below come from the old scheme.

## Milestones (previous attempt, all 2026-12-11; development time logged per milestone)
| # | what | validated by | time |
|---|---|---|---|
| M1 | grid, 3D decomposition, fields with ghosts, halo exchange, reductions with counters, MPI-IO | `test_m1`, 8 layouts | ~20 min |
| M2 | pencil transposes; direct pressure solver (FFT in $x$, $z$ + tridiagonal in $y$) | `test_m2`, 9 layouts: random field recovered to $\sim 2\times10^{-14}$ | ~25 min |
| M3 | staggered operators (convection, full viscous stress), RK3 + projection, constant flow rate | `test_m3`, 13 runs: $\max\lvert Du\rvert \approx 3\times10^{-13}$; laminar channel exact discrete steady state, order 1.99 on the graded mesh; inviscid energy error ratio 8.00 under $\Delta t/2$; layouts agree to $2\times10^{-15}$ | ~20 min |
| M4 | WALE $\nu_t$ (OpenFOAM's $k$-form), statistics, main program, OpenFOAM initial field | `test_m4` (WALE = textbook formula to $10^{-13}$; $\nu_t = 0$ in plane shear), LES layouts agree to $10^{-15}$; $u^+$ vs DNS | ~15 min + 5 min run |
| M5 | performance vs pimpleFoam: time per step, strong/weak scaling, communication counts | archived scripts + `docs/reports/salvaged-2026-12-11.md` | ~40 min |

## Review guide
### M1 (read in this order; each file is short)
1. `src/core/decomp.hpp/.cpp`: how cells are split over a grid of ranks (`blockSplit`), and why `MPI_PROC_NULL` appears only in $y$.
2. `src/core/field.hpp`: one ghost layer, $x$ fastest. (M3 changed one thing: the full stress tensor and WALE need **edge** ghosts, e.g. $u(i, j{+}1, k)$ beside $\nu$ at an $x$–$y$ edge, so `exchangeAll` exchanges $x$, then $y$, then $z$, each over the already-filled ghost ranges; that fills edges and corners with three messages per direction, no diagonal neighbours.)
3. `src/core/comm.hpp/.cpp`: halo exchange. The tag rule: a rank's low plane fills the receiver's **high** ghost layer. Why it still works when a rank is its own neighbour.
4. `src/core/fieldio.hpp/.cpp`: MPI-IO with two subarray types (`MPI_ORDER_C`: last index fastest, so sizes are listed $z, y, x$).
5. `src/case/grid.hpp/.cpp`, `tools/make_grid.py`: blockMesh's grading formula; weights and delta coefficients.

### M2
6. `src/core/transpose.hpp/.cpp`: one general rule: send rank $q$ the part of my source box that lies in $q$'s destination box. Both sides compute the same intersections, so counts and order match without extra messages.
7. `src/core/poisson_fft.hpp/.cpp`: the three layouts (header comment), the eigenvalues $\lambda(m)$, the Thomas algorithm, and the singular mode $(0,0)$.
8. `src/case/pressure.cpp`: the $y$ coefficients $a_j, b_j, c_j$, and `applyPressureLaplacian`, an independent stencil version of $L$ that the test checks the solver against.
9. `tests/test_m2.cpp`: transposes put every value at its global position; solve recovers a random field; timing.

**Probing questions** (answer them for yourself, or ask me):
- Why must $x$ and $z$ be **uniform** for the FFT trick, while $y$ may be graded? (That is also why the grid file is now written in full precision.)
- Mode $(0,0)$ has a zero last pivot. Why is it safe to set $\hat\phi_{N_y-1} = 0$ there, and what does that do to the pressure?
- The solve needs 4 all-to-alls and no global reductions. pimpleFoam's GAMG needs a reduction every iteration. Which one gets worse faster as ranks grow, in strong scaling and in weak scaling?
- `test_m2` with 2 ranks ran more than twice as fast as with 1 (1.1 ms vs 2.6 ms). How can that happen?

### M3
10. `src/case/channel.hpp`: the storage comment (which face each array holds; the wall faces of $v$).
11. `src/case/channel.cpp`, in this order: the constructor (local $y$ geometry with mirror ghosts), `fillGhosts` (wall conditions), `rhs` (convection and viscous stress, [design](../../docs/design/channel395-v0.md) §3), `step` (RK3 coefficients and the pressure term $\alpha\,\Delta t\,Gp$, §4), `project` (§4 steps 3–4).
12. `tests/test_m3.cpp`: what each test can and cannot catch. The laminar test compares with the **discrete** steady state (an independent tridiagonal solve in the test), so it isolates the time stepping from the spatial error; the convergence order then measures the spatial error separately.

**Probing questions:**
- The inviscid test halves $\Delta t$ and the energy error drops by exactly 8. Which two facts does that show at once? (Hint: what would the ratio be if the convection term itself created or destroyed energy?)
- Why is $u$ mirrored ($u_{-1} = -u_0$) at the wall but $v$ set to 0 on the wall face? What would go wrong with $v_{-1} = -v_1$?
- The flow-rate forcing adds the same shift to every $u$. Why does that keep $Du = 0$, and why is the force then exactly $\sum \text{shift}/\Delta t$?

### M4
13. `Channel::updateNut` ([design](../../docs/design/channel395-v0.md) §7): the gradient tensor $g_{ab} = \partial u_b/\partial x_a$ at the cell centre. Diagonal from the cell's own faces; off-diagonal from centre values (central differences in $x$, $z$; the $y$ faces interpolated with the grid weights). The $k$-form is OpenFOAM's, including its $10^{-15}$.
14. `tests/test_m4.cpp`: a linear velocity has an exact discrete gradient, so $\nu_t$ must equal the **textbook** formula everywhere. This test caught a real bug: the denominator had $(S_d{:}S_d)^{3/4}$ instead of $(S_d{:}S_d)^{5/4}$ (2% error in $\nu_t$); the decomposition tests could not, since a wrong formula is wrong identically on every layout.
15. `src/case/stats.cpp`: per-row sums, one `MPI_Reduce` when writing. `src/case/main.cpp`: options, initial field, log, restart, timing.
16. `tools/foam_to_raw.py` (OpenFOAM's cell order: blockMesh blocks one after the other), `tools/profiles.py` ($u_\tau$ from the driving force, folding, DNS comparison).

**Probing questions:**
- Why is $u_\tau$ taken from the mean driving force ($u_\tau^2 = f h$) rather than from the velocity gradient at the wall? When would the two disagree?
- WALE gives $\nu_t = 0$ in pure shear. Why is that the property you want near a wall, compared with the Smagorinsky model?
- The resolved rms velocities are compared with the DNS. Should an LES match them, exceed them or fall below them? (See the results: which way does ours go?)

### M5
17. `git show c0d11ea:archive/sproj-2026-12/bench/run_c395.sh`: the same mesh rounding as `bench/setup_case.sh`, $\Delta t = 0.2/f$, the core pinning of `run_strong.sh`. `git show c0d11ea:archive/sproj-2026-12/bench/run_strong.sh`: the new `pencil` decomposition (scotch is not built here).
18. `git show c0d11ea:archive/sproj-2026-12/bench/m5_series.sh` (the whole series), `git show c0d11ea:archive/sproj-2026-12/bench/m5_report.py` (tables, plot, MPI counts as a difference of two run lengths so start-up cancels).
19. A19 in `git show c0d11ea:archive/sproj-2026-12/00-assumptions-and-open-questions.md`: every measurement choice.

**Probing questions:**
- channel395's pressure solve speeds up only 1.8× on 4 ranks while its convection part speeds up 3.3×. What does each do per byte of memory it touches, and why does that decide the speed-up on this laptop?
- Weak-scaling efficiency drops to 0.65 at 4 ranks on one laptop, with almost no time in communication. Would the same drop appear on 4 separate cluster nodes? What would appear instead?
- pimpleFoam does 395 global reductions per step. Estimate the time they would take per step on 10 000 ranks if one reduction costs ~$5\,\mu$s $\times \log_2 P$. Compare with its 41 ms per step here.

