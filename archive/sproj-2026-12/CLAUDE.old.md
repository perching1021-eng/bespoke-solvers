# CLAUDE.md: project context for Claude Code

## Who and what
- **Aniruddh Sharma**: BTech Math & Computing, IISc (3rd semester done, Dec 2026). Summer/long-term project with **Prof. Konduri Aditya (CDS, IISc)**, who works on asynchronous computing for PDEs at extreme scale.
- **Scope (Aniruddh, 2026-12-11):** the project is about **problem-specific solvers on demand**: each handles only the problem given. **"Fast" means fast to run**, judged by **strong and weak scaling** (Aniruddh, 2026-12-11; Q12). channel395 is the first. **Source of truth: the UT Austin DNS velocity profile**; OpenFOAM is at best a reference (and the baseline to beat). **No asynchrony for now**, and the older questions for the prof (Q4–Q10, Q8) are parked. So: reusable plumbing in `channel395/src/core/`, case numerics in `src/case/`, and **log the development time of every milestone** (`channel395/README.md`).
- **Correctness check (prof, 2026-12-11):** the mean velocity profile $u^+$ vs $y^+$ against the UT Austin DNS (Moser, Kim & Mansour 1999, $Re_\tau = 395$); see `notes/07` §8. First the new solver must match pimpleFoam.
- **Objective (set in the meeting, 2026-12-11):** write a **solver from scratch for the `channel395` case only**, using OpenFOAM's solver as the reference. It need not be general in any way. Code: `channel395/`. Design (the contract for the code): `notes/08-channel395-solver-design.md`. What OpenFOAM computes (baseline only): `notes/07-channel395-reference-spec.md`.
  - Design decisions (Aniruddh, 2026-12-11): **C++17**; **MPI from day one**; numerics: **channel-optimised method** (decided 2026-12-11, replacing the earlier "copy pimpleFoam exactly"): staggered grid, RK3 + projection, direct FFT/tridiagonal pressure solve, x-pencil decomposition with transposes; design in `notes/08-channel395-solver-design.md`. `notes/07` stays as the description of what OpenFOAM does (the baseline); **Claude writes the code, Aniruddh reviews it**, so every piece needs a short explanation he can review against the spec.
  - Background motivation (earlier conversations): OpenFOAM stops scaling at around **10k cores** (poor data structures, bloat); the long-term aim is running well on **100k+ cores**. Not yet stated how the new solver will be judged (Q9, Q10 in `00-assumptions-and-open-questions.md`).
- **Reference:** any OpenFOAM distribution is fine (prof, 2026-12-11). We use **ESI v2606**, built from source in `~/OpenFOAM/OpenFOAM-v2606` (Claude's choice: pimpleFoam there is a short, readable solver). In v2606 the tutorial is named **`periodicPlaneChannel`** (`tutorials/incompressible/pimpleFoam/LES/`): same mesh and settings as the classic channel395.
- A **teammate** exists (confirmed 2026-12-10), but **treat the project as solo work for now** (Aniruddh, 2026-12-11): plan and report as if he is the only person on it.
- **Hardware:** only the Arch Linux laptop for now: i5-12450H, **hybrid: 4 P-cores (HT) + 4 E-cores**, 16 GB RAM, OpenMPI 5.0.11, login shell **zsh**. IISc cluster access is likely later.

## Background: explain accordingly
- Numerical methods: **UMC-202 only** (intro numerical methods).
- Parallel programming: **none**. Roofline: **none**. ML: none yet.
- Explain new concepts from scratch, briefly, and link to `notes/00-background-primer.md`. Understanding is part of the deliverable. For the new solver he chose (2026-12-11) that **Claude writes and he reviews**: deliver it in small milestones, each with a review guide (what to check, which spec section it implements, how it was tested).

## How to work with him (his explicit rules)
1. **Ask clarifying questions before acting when something is ambiguous.** Always offer an **"I don't know"** option.
2. **Never silently assume.** If you must assume, say so, and add it to `00-assumptions-and-open-questions.md`.
3. Math: in **vault files**, write **LaTeX** (`$...$`, `$$...$$`); he reads them in Obsidian, which renders it. In **chat replies** (the terminal does not render LaTeX), write math in **plain Unicode** (Δx², r_α = αΔt/Δx², k₁, u_t), never LaTeX (decided 2026-12-11). Never put math in code blocks. No PDFs unless asked.
4. He does not want drill-style "practice problems". Use questions that **probe understanding**.
5. **Claude Code runs on the laptop itself** (bare metal, checked 2026-12-08). Run checks yourself, **headless**: non-interactive, output to files, read only summaries. **Don't wait for him at any step (2026-12-11): proceed with computations, runs and tests as fast as possible**, and report results and open items when a chunk is done. Still needs him: `sudo`, and anything outside this project (dotfiles, accounts).

## Token / compute budget (the prof's joke: "the bottleneck will be Claude tokens and compute")
- He is on Enterprise limits, but OpenFOAM is enormous. **Never explore `$WM_PROJECT_DIR` broadly.** Open only the files listed in `reading-guide/openfoam-source-map.md` or files he names. Use `grep -n` with narrow paths.
- **Measure before reading:** let `mpicount` and profiling say which code matters, then open only that. If measurements point outside the source map, add the file there first, with the reason. **Read functions, not files:** `grep -n` for the symbol, then read about 50–100 lines around the hit.
- **Change code in small, separate pieces:** prefer a runtime-selectable library (e.g. a new linear solver loaded with `libs (...)` in `controlDict`) over edits spread through `src/`. There is less to read, and a rebuild takes minutes instead of the 1–2 h full build.
- **Long jobs** (the OpenFOAM build, benchmark series) run in the background, with output to log files; read only the tail or the errors. Compute costs no tokens; only what is read into context does.
- Prefer reading `results/*/summary.md` over raw logs. Never paste whole logs into context.
- Record findings in `journal.md` so later sessions don't re-derive them.

## Map of this folder
- `README.md`: vault home. `00-assumptions-and-open-questions.md`: assumptions and questions for the prof. `journal.md`: dated log.
- `notes/00-06`: primer, solver, parallel, roofline, scaling method, 10k-core model, levers.
- `papers/`: the paper (`2014-jcp-async 2.pdf`, Donzis & Aditya 2014), its supporting PDF and the LaTeX zip.
- `channel395/`: the from-scratch solver (C++17 + MPI). Its `README.md` lists the milestones and how to build and test.
- `bench/`: `build_openfoam.sh` (headless background build; waits for mains power), `after_build.sh`, `foam_channel_baseline.sh` (pimpleFoam baseline for A16), `env_check.sh`, `sysinfo.sh`, `setup_case.sh`, `run_strong.sh`, `parse_logs.py`, `mpicount/` (PMPI call counter), `bw_triad.c`, `async-paper/` (reproduction). Scripts load OpenFOAM themselves via `bench/foam_env.sh`. **They have never run against a real OpenFOAM install** (not installed yet); on 2026-12-08 they were dry-run on the laptop with stand-in OpenFOAM commands and `mpicount/selftest.sh` passes. Expect small fixes on first real run; fix them in place and note them in `journal.md`.

## Status (2026-12-11)
- Done: paper read and reproduced; benchmark kit written and fixed; meeting held (objective above); OpenFOAM v2606 source downloaded, **build running in the background** (`cat ~/OpenFOAM/build.status`); reference read and written up (`notes/07`).
- Next:
  0. Solver milestones M1–M4 are done (`make test`: 38 runs PASS); Aniruddh reviews them with the guide in `channel395/README.md`. **First turbulent run matches the DNS:** $Re_\tau = 390.9$ vs 392.2, $u^+$ within 0.22 up to the log layer, 0.5 low in the outer layer (`results/channel395-m4-r1/summary.md`). DNS files: `channel395/data/mkm395/` (Q13 settled). **pimpleFoam on the same mesh** (same initial field, window, ranks): $Re_\tau = 344.9$, rms $\Delta u^+ = 2.07$ vs **0.39** for channel395, so **A16's first half is met** (`channel395/README.md`, Results). **M5 done** (`results/m5-2026-12-11/summary.md`): channel395 is 5–11× faster per step than pimpleFoam on the same mesh and subdomains, scales better on the laptop (4 P-cores: efficiency 0.86 vs 0.58 at 60k), and needs 3 global reductions per step vs pimpleFoam's 395. Next: a refined-mesh run (A16 second half); then FP32 (3b); cluster access for real scaling.
  1. When the build finishes, two background scripts run by themselves: `bench/after_build.sh` (env_check, coverage, bandwidth → `results/post-install-*/summary.txt`), then `bench/foam_channel_baseline.sh` (pimpleFoam on the tutorial for $t = 0$–$4000$, averages from 1000, 4 ranks, same as channel395's run → `results/foam-baseline-*/summary.txt`, and `results/channel395-m4-r1/summary.md` redone with pimpleFoam vs DNS). Then: scaling of both codes (M5).
  2. All five milestones of `channel395/README.md` are done (2026-12-11). Optimisation targets from M5: the pressure solve (FFT + transposes, memory-bound, scales 1.8× on 4 cores) and the convection/stress kernel (40–50% of the time).
  3. Later: profile and count communication in both codes (`mpicount`), then the one-change-at-a-time improvements.
  3b. Later (Aniruddh's idea, 2026-12-11; changed from FP16 to **FP32** the same day): **run in FP32 instead of FP64**, with scaling and tricks that keep FP64-level accuracy where it matters (mixed-precision iterative refinement around the FFT pressure solve, FP64 or compensated accumulation for global sums and statistics). This CPU computes FP32 natively: AVX2 holds 8 floats vs 4 doubles, and every field moves half the bytes, so up to ~2× for this memory-bound code. Do it after M5, against the FP64 baseline.
  4. Done 2026-12-11: bandwidth on mains (triad 33.3 GB/s on 4 P-cores), `env_check.sh` (only perf and likwid missing: need sudo), `mpicount/coverage.sh` (exit 0).
- Suggested learning exercise: MPI 1D heat equation, then the asynchronous version (`notes/00` Exercise B).
