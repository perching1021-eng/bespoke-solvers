_Updated: 2026-12-12 07:10 UTC (aniruddh)_

## Now
- **Main machine = the lab desktop `aniruddh-lab-12900k`** (i9-12900K 8P+8E, 64 GB, DDR4; orch agreed 05:46, Aniruddh: full capacity,
  no `nice`, never idle). ssh details are local only: `results/remote.txt` on the laptop. The VPN to it is spotty: if ssh times out,
  ask the human to reconnect; jobs on the desktop keep running regardless.
- Desktop checkout `~/bespoke-solvers` (from git bundles, no GitHub credentials there): branch `aniruddh/T-008-lab-12900k`
  (= main 0e80583 + machine file). `. results/deps/env.sh` (OpenMPI 5.0.11, FFTW 3.3.11, venv cmake/numpy, all user-space in results/).
  `results/build` = solver, ctest 10/10 PASS. OpenFOAM v2606 building on the E-cores (`results/OpenFOAM/build-of.log`;
  `. results/deps/env-of.sh` loads it once built).
- **Job queue on the desktop:** `results/queue/runner.sh` (daemon, `runner.log`; header documents slots P/E/A/X, `#QUEUE after=`,
  STOP file, `ext-*.pid` for jobs started outside it). Pinning: P = `--map-by pe-list=0..7:ordered` (core indices!), E = `8..15`;
  mpirun ignores taskset. State: P held by `ext-o014s2` (o014ref2 stage 2, ETA ~06:47), E by `ext-ofbuild`. Pending:
  `100-X-t008-desktop` (triad/bindings/noise, after the OF build, exclusive), `110-P-holdout590-g60` (speculative 590 hold-out
  for the 60x76x90 mesh: grid 90x114x135 by the O-001 policy with base 60x76).
- **o014ref2 DONE** (record `o014-ours-90x114x135`): 60x76x90 passes B.3b vs 90x114x135 (score.py scratch check
  `results/eval/o014-ref2-check/`). Sent to orch with the recommendation 60x76x90 = scorecard mesh; waiting for its decision.
  T-020 draft updated (c55a432). Queue: `110-P-holdout590-g60` running on P since 06:50 (590 hold-out for 60x76x90, ETA ~08:45 UTC;
  output `results/o014h590/` on the desktop; when done: copy back, compare.py --re-target 590 --halves, record
  `o014-ours-590-g60`, then a scorecard v2 manifest with accuracy o009-v1, holdout this, refinement o014-ours-90x114x135).
- PR #39 (MESH knob for perf_channel395.sh, branch `aniruddh/O-014-perf-mesh`, worktree `results/wt-mesh`): waiting for orch.
- **A-003 in review: PR #40** (branch `aniruddh/A-003-process-grid`, laptop worktree `results/wt-a003`, desktop worktree
  `~/bespoke-solvers/results/wt-a003`). run.dims=auto default, transpose timer, test_procgrid, tools/procgrid_projection.py
  (PROJECTED: MPI grid invalid >= 1e4 ranks; ~3x comm at 1e3). Sanity sweep queued on the desktop: `120-X-a003-sweep` (after T-008).
  When it lands: add the table to PR #40 + kb/shortlist.md transposes row (transpose share).
- T-020: section 5.1 "Scaling ideas implemented this week" added (b532441).
- **Timing series job drafted** (`/tmp/.../scratchpad/105-X-perf-desktop.sh`, copy below): queue it as `105-X-perf-desktop.sh`
  once orch picks the mesh AND #39 is merged and brought to the desktop checkout (bundle main, merge into the T-008 branch there).
  Body: `. results/deps/env-of.sh; MESH=60x76x90 bench/perf_channel395.sh aniruddh-lab-12900k`, `#QUEUE after=t008-desktop`.
  dt.ours for the manifest = 0.173892049 (o009 s2-v1 results.dt).
- O-015 NOT started: its task says only after O-014's evidence items (mesh decision, hold-out, perf series, replication).
- Laptop watcher: `/tmp/claude-1001/s/905782694083/scratchpad/watch.sh` (wakes on queue job end / >=95 C / throttling / 15 min
  unreachable). Desktop: `results/queue/thermal.log` per minute. RAPL cap 60 W; one board sensor ~103 C (watch).
- Open PRs: #32 T-020 draft (humans review, don't merge). #37 #38 merged by orch; O-008 done.

## Next (in order)
1. o014ref2 result -> orch's mesh decision. If 60x76x90: mesh knob in `perf_channel395.sh` (PR), hold-out already running.
2. T-008 desktop records (queued X job) -> register from the laptop (`collab.py run add <dir>/record --slug ...`), fill the
   machine file rows, PR from branch `aniruddh/T-008-lab-12900k` (worktree `results/wt-t008b` on the laptop).
3. Perf series on the desktop as an X job (`OURS_ONLY`... both codes), then replication on the laptop at night (load < 1).
4. Then A-003 (process grid, rule-10 framing in its notes), then O-015 (FP32 transposes). Drop O-015 first if late.

## Things to know
- Never `pgrep -f` (matches the launching shell): use `ps -eo pid,args` with an anchored pattern or the queue's pid files.
- GCC 15 defaults to C23: old autotools packages (m4 1.4.19) need `CFLAGS=-std=gnu17`.
- `run_scaling --record` needs coord; on the desktop run without it and register the copied `record/` from the laptop.
- ESCALATE open: performance governor (desktop and laptop are `powersave`).


