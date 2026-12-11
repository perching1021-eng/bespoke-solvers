---
tags: [bench, howto]
---
# Benchmark kit

Everything here runs on **your laptop**, from any shell (zsh included): the scripts load OpenFOAM themselves through `foam_env.sh`, which looks under `~/OpenFOAM/`, `/opt/OpenFOAM/` and `/usr/lib/openfoam/` (set `FOAM_BASHRC=<install>/etc/bashrc` to choose). None of it has been run against a real OpenFOAM install yet, so expect to fix small things on first use. Each script stops with a message naming the failing step, and none of them prompts for input.

**What is tested** (on the laptop, 2026-12-08, unless noted): `run_strong.sh` → `parse_logs.py` end to end with stand-in OpenFOAM commands (rank placement, P-core pinning, logs, summary). `mpicount` built against OpenMPI 5.0.11 and checked by `mpicount/selftest.sh`. `bw_triad.c` built and run. `plot_async.py` on the shipped CSV. Earlier, in a sandbox: `parse_logs.py` on synthetic ESI (`Time = 0.08`) and Foundation (`Time = 0.08s`) logs, and the mesh-refinement regex in `setup_case.sh`.

## 0. Install
See [[install-openfoam-arch]]. Then:
```bash
bash bench/env_check.sh        # everything should say [ok]
bash bench/sysinfo.sh          # machine snapshot -> results/
```

## 1. Memory bandwidth (the roofline's slanted roof)
```bash
gcc -O3 -march=native -fopenmp bench/bw_triad.c -o bench/bw_triad
export OMP_PLACES=cores OMP_PROC_BIND=close     # one thread per core, P-cores first
OMP_NUM_THREADS=1 bench/bw_triad                 # one P-core
OMP_NUM_THREADS=4 bench/bw_triad                 # the 4 P-cores
OMP_NUM_THREADS=8 bench/bw_triad                 # P + E cores
OMP_NUM_THREADS=1 OMP_PLACES='{8}' bench/bw_triad   # one E-core (CPU 8)
```
For the roofline use the "incl. write-allocate" figure: it is the traffic DRAM really carries (the compiler does not use streaming stores here).
Write both numbers in [[journal]]. If all cores together give only about 1.5–3× the single-core bandwidth, your laptop's memory saturates early, and OpenFOAM's on-laptop strong scaling will flatten at that point no matter what (see [[03-roofline]]).

## 2. Prepare the case
```bash
bash bench/setup_case.sh 2.5 60     # ~0.93M cells, 60 steps per run
bash bench/setup_case.sh 1 60       # the original 60k-cell tutorial mesh
bash bench/setup_case.sh 0.87 60    # ~40k cells: 10k cells per rank on the 4 P-cores
```
The ~40k mesh on 4 P-cores has **≈10k cells per rank**, the same per-rank regime as a large production run at 10k cores (the 60k mesh would need 6 ranks, which mixes in E-cores). See [[05-scaling-wall-10k-cores]].

**Spin-up caveat.** If `setup_case.sh` warns that `0/U` is uniform, the flow starts laminar and the pressure-solver iteration counts will be too low. Fix: run the case once for a few thousand steps on all cores, then copy the last time directory to `0/` before benchmarking. Ask in Claude Code if you hit this.

## 3. Strong scaling
```bash
bash bench/run_strong.sh cases/channel-f2.5            # P-cores: ranks 1, 2, 4; 2 repeats
python3 bench/parse_logs.py results/strong-channel-f2.5-<stamp>
```
This gives `summary.md` (time per step, mean and median, speedup, efficiency, pressure iterations per step) and `scaling.png`. The last step is left out because it writes the fields (`--drop-last 0` to keep it). Knobs: `REPEATS`, `DECOMP=slab|scotch`, `CORES=p|all` (default `p` on a hybrid CPU; `all` puts ranks 5–8 on the E-cores), `BIND=core|none`, `COOLDOWN`, `RESULTS_DIR`.

## 4. Count MPI calls per time step (laptop-measurable, 10k-core-relevant)
```bash
bash bench/mpicount/build.sh
bash bench/mpicount/selftest.sh     # PASS = counts match a program with known MPI calls
bash bench/mpicount/coverage.sh     # once OpenFOAM is installed: MPI calls it makes that are NOT counted
# two runs that differ only in length, same rank count
bash bench/setup_case.sh 1 20 && mv cases/channel-f1 cases/mc-short
bash bench/setup_case.sh 1 60 && mv cases/channel-f1 cases/mc-long
PRELOAD=$PWD/bench/mpicount/libmpicount.so REPEATS=1 bash bench/run_strong.sh cases/mc-short "4"
PRELOAD=$PWD/bench/mpicount/libmpicount.so REPEATS=1 bash bench/run_strong.sh cases/mc-long  "4"
python3 bench/mpicount/mpicount_diff.py results/strong-mc-short-*/mpicount.n4.r1 results/strong-mc-long-*/mpicount.n4.r1 20 60
```
Output: Allreduce calls per step, halo messages per step, bytes, and blocked time. These counts feed the latency model in [[05-scaling-wall-10k-cores]].

## 5. The 2014 paper reproduction
`async-paper/async_sim.py` re-runs the experiments behind the supporting PDF (about 1 minute). `plot_async.py` redraws the figures.
```bash
python3 bench/async-paper/plot_async.py bench/async-paper            # figures from the shipped CSV
python3 bench/async-paper/async_sim.py bench/async-paper/out && python3 bench/async-paper/plot_async.py bench/async-paper/out   # full re-run
```

## Rules for numbers you report
- Laptop on mains power (`sysinfo.txt` records it), nothing heavy running (it records the load and the busiest processes too). Battery numbers are preliminary at best.
- Always keep `sysinfo.txt` with the results (the runner does this).
- Report the **spread** across repeats; a 3% "improvement" inside a 5% spread is not one.
- Fix the number of steps and skip warm-up steps (the parser does).
